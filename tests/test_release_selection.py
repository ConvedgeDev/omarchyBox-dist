"""Offline fixtures for separate Linux and macOS release channels."""

import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
release = runpy.run_path(str(ROOT / "scripts/release_files.py"))
MANIFEST = {"architecture": "Linux ARM64", "schema_version": 1, "release": "v0.1.22"}
TAGS = ["mac-v3.5.9", "v0.1.22", "v0.1.99-rc1", "v0.1.9", "v0.1.18"]


class LinuxVersionTests(unittest.TestCase):
    def select(self, manifest=MANIFEST, tags=TAGS, requested="", replace=False, publishing=True):
        return release["linux_release"](manifest, tags, requested, replace, publishing)

    def test_latest_mac_release_and_prerelease_are_ignored(self):
        self.assertEqual(self.select(), "v0.1.23")
        self.assertEqual(self.select(tags=list(reversed(TAGS))), "v0.1.23")
        self.assertEqual(self.select(requested="v1.0.0"), "v1.0.0")

    def test_malformed_manifest_and_non_linux_tag_refused(self):
        for tag in ("", "mac-v3.5.9", "v0.1.22-rc", "v0.01.1", None, 23):
            with self.subTest(tag=tag), self.assertRaises(SystemExit):
                self.select(manifest=dict(MANIFEST, release=tag))
        for item in (None, [], {}, dict(MANIFEST, architecture="macOS"), dict(MANIFEST, schema_version=2)):
            with self.assertRaises(SystemExit):
                self.select(manifest=item)

    def test_stale_or_missing_remote_state_is_never_a_fresh_channel(self):
        for tags in ([], ["mac-v1.0.0"], ["v0.1.21"], TAGS + ["v0.1.100"]):
            with self.subTest(tags=tags), self.assertRaises(SystemExit):
                self.select(tags=tags)
        self.assertEqual(self.select(tags=[], publishing=False), "v0.1.23")

    def test_replacement_must_explicitly_target_current_linux_tag(self):
        self.assertEqual(self.select(requested="v0.1.22", replace=True), "v0.1.22")
        for tag in ["", "v0.1.21", "v0.1.23", "mac-v0.1.22"]:
            with self.subTest(tag=tag), self.assertRaises(SystemExit):
                self.select(requested=tag, replace=True)
        for tag in ("v0.1.22", "v0.1.2", "mac-v0.1.30", "v0.2.0-rc1"):
            with self.subTest(tag=tag), self.assertRaises(SystemExit):
                self.select(requested=tag)

    def test_selection_guard_runs_before_vendor_fetch(self):
        # Exercise the real shell entry point without touching any repo, network or tags.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "README.md.in").touch()
            (root / "desktop-arm64.json").write_text(json.dumps(MANIFEST))
            for name in ("build-release.sh", "release_files.py"):
                shutil.copy2(ROOT / "scripts" / name, root / "scripts" / name)
            def stub(name, text):
                path = root / name
                path.write_text("#!/bin/sh\n" + text + "\n")
                path.chmod(0o700)
            stub("git", """case "$1" in
                status) exit 0 ;;
                symbolic-ref) echo main ;;
                ls-remote) test "$REMOTE" != error || exit 1
                    printf 'aaa\\trefs/tags/mac-v9.9.9\\nbbb\\trefs/tags/v0.1.22\\n' ;;
                rev-parse) test "$2" != '-q' || exit 1; echo "$REMOTE" ;;
                *) echo unexpected; exit 1 ;;
            esac""")
            stub("gh", "exit 1")
            stub("gpg", "exit 1")
            stub("curl", "echo reached-vendors >&2; exit 23")
            for value, flags, ok in [
                ("bbb", [], True), ("error", [], False),
                ("bbb", ["--replace-existing", "--release", "v0.1.22"], True),
                ("changed", ["--replace-existing", "--release", "v0.1.22"], False),
                ("bbb", ["--replace-existing", "--release", "mac-v9.9.9"], False),
            ]:
                with self.subTest(remote=value, flags=flags):
                    result = subprocess.run(
                        ["bash", "scripts/build-release.sh", "--repo", "fixture/test", *flags],
                        cwd=root, text=True, capture_output=True,
                        env=dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"], REMOTE=value),
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual("reached-vendors" in result.stderr, ok, result.stderr)
                    if ok:
                        self.assertIn("v0.1.22" if flags else "v0.1.23", result.stderr)
