"""Offline fixtures for authenticated Linux release metadata and package progression."""

import datetime as dt
from email.utils import format_datetime
import gzip
import hashlib
from pathlib import Path
import runpy
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
release = runpy.run_path(str(ROOT / "scripts/release_files.py"))
CHECKPOINT = {
    "release_date_utc": "2026-12-16T07:00:00+00:00",
    "release_sha256": "a" * 64,
}
NEW_SNAPSHOT = {
    "release_date_utc": "2026-12-17T07:00:00+00:00",
    "release_sha256": "b" * 64,
}
INDEX = "main/binary-arm64/Packages.gz"


def claude_package(version):
    return {
        "name": release["CLAUDE_NAME"],
        "version": version,
        "filename": f"claude-desktop_{version}_arm64.deb",
        "sha256": "c" * 64,
        "size_bytes": 123,
    }


def chatgpt_package(version):
    return {
        "name": release["CHATGPT_NAME"],
        "version": version,
        "filename": f"chatgpt-bin-{version}-aarch64.pkg.tar.zst",
        "sha256": "d" * 64,
        "size_bytes": 456,
    }


class ReleaseProgressTests(unittest.TestCase):
    def setUp(self):
        self.claude = claude_package("19.10.1")
        self.chatgpt = chatgpt_package("26.1212.42035-10")
        self.manifest = {
            "architecture": "Linux ARM64",
            "schema_version": 1,
            "release": "v0.1.25",
            "packages": [self.claude, self.chatgpt],
        }

    def progress(self, snapshot, *, claude=None, chatgpt=None, checkpoint=CHECKPOINT):
        signed = dict(self.claude if claude is None else claude, verification=snapshot)
        codex = self.chatgpt if chatgpt is None else chatgpt
        return release["release_progress"](self.manifest, signed, codex, checkpoint)

    def test_repeated_snapshot_and_new_snapshot_of_same_package(self):
        self.assertEqual(self.progress(CHECKPOINT), CHECKPOINT)
        self.assertEqual(self.progress(NEW_SNAPSHOT), NEW_SNAPSHOT)

    def test_new_packages_use_numeric_version_order(self):
        newer_claude = dict(claude_package("19.100.1"), sha256="e" * 64)
        newer_chatgpt = dict(chatgpt_package("26.1212.42035-11"), sha256="f" * 64)
        self.assertEqual(
            self.progress(NEW_SNAPSHOT, claude=newer_claude, chatgpt=newer_chatgpt),
            NEW_SNAPSHOT,
        )

    def test_older_signed_snapshot_and_same_date_changed_release_rejected(self):
        for snapshot in (
            dict(NEW_SNAPSHOT, release_date_utc="2026-12-15T07:00:00+00:00"),
            dict(CHECKPOINT, release_sha256="b" * 64),
        ):
            with self.subTest(snapshot=snapshot), self.assertRaises(SystemExit):
                self.progress(snapshot)

    def test_vendor_version_rollbacks_rejected_independently(self):
        with self.assertRaises(SystemExit):
            self.progress(NEW_SNAPSHOT, claude=claude_package("19.9.99"))
        with self.assertRaises(SystemExit):
            self.progress(NEW_SNAPSHOT, chatgpt=chatgpt_package("26.1212.42035-9"))

    def test_same_version_changed_package_identity_rejected(self):
        changes = {"sha256": "e" * 64, "size_bytes": 789, "filename": "other.pkg"}
        for vendor, package in (("claude", self.claude), ("chatgpt", self.chatgpt)):
            for field, value in changes.items():
                modified = {**package, field: value}
                with self.subTest(vendor=vendor, field=field), self.assertRaises(SystemExit):
                    self.progress(NEW_SNAPSHOT, **{vendor: modified})

    def test_missing_or_invalid_checkpoint_rejected(self):
        for checkpoint in (
            {},
            {"release_date_utc": CHECKPOINT["release_date_utc"]},
            {"release_sha256": CHECKPOINT["release_sha256"]},
            dict(CHECKPOINT, release_date_utc="2026-12-16T07:00:00"),
            dict(CHECKPOINT, release_sha256="invalid"),
        ):
            with self.subTest(checkpoint=checkpoint), self.assertRaises(SystemExit):
                self.progress(NEW_SNAPSHOT, checkpoint=checkpoint)


class ClaudeMetadataDateTests(unittest.TestCase):
    def select(self, date, valid_until):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            package = claude_package("19.10.1")
            index = gzip.compress((
                f"Package: claude-desktop\nVersion: {package['version']}\nArchitecture: arm64\n"
                f"Filename: pool/main/c/claude-desktop/{package['filename']}\n"
                f"Size: {package['size_bytes']}\nSHA256: {package['sha256']}\n"
            ).encode())
            (stage / "Packages.gz").write_bytes(index)
            date_field = f"Date: {date}\n" if date is not None else ""
            metadata = (
                f"Suite: stable\nArchitectures: arm64\n{date_field}Valid-Until: {valid_until}\n"
                f"SHA256:\n {hashlib.sha256(index).hexdigest()} {len(index)} {INDEX}\n"
            ).encode()
            (stage / "Release").write_bytes(metadata)
            # The shell verifies the signature before calling this parser.
            (stage / "Release.gpg").touch()
            parsed = release["claude_select"](stage, INDEX, "https://vendor.example/apt", "key.asc", "pin")
            return parsed["verification"], hashlib.sha256(metadata).hexdigest()

    def test_signed_release_date_and_digest_are_recorded(self):
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        signed_date = now - dt.timedelta(minutes=1)
        expires = now + dt.timedelta(days=1)
        verification, digest = self.select(format_datetime(signed_date), format_datetime(expires))
        self.assertEqual(dt.datetime.fromisoformat(verification["release_date_utc"]), signed_date)
        self.assertEqual(verification["release_sha256"], digest)

    def test_missing_invalid_future_or_non_increasing_signing_window_rejected(self):
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        expires_tomorrow = format_datetime(now + dt.timedelta(days=1))
        expires_soon = format_datetime(now + dt.timedelta(seconds=5))
        signed_yesterday = format_datetime(now - dt.timedelta(days=1))
        expires_in_the_past = format_datetime(now - dt.timedelta(hours=1))
        for date, expiry in (
            (None, expires_tomorrow),
            ("invalid", expires_tomorrow),
            (format_datetime(now + dt.timedelta(minutes=1)), expires_tomorrow),
            (expires_soon, expires_soon),
            (signed_yesterday, expires_in_the_past),
        ):
            with self.subTest(date=date, expiry=expiry), self.assertRaises(SystemExit):
                self.select(date, expiry)
