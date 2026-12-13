"""Offline macOS release channel fixtures. Never fetch or mount real assets."""

import hashlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.request import Request


script = Path(__file__).resolve().parents[1] / "scripts/verify_macos_update.py"
spec = importlib.util.spec_from_file_location("mac_update", script)
mac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mac)

IMAGE = b"example dmg"
GITHUB_URL = "https://github.com/ConvedgeDev/omarchyBox-dist/releases/download/mac-v0.1.13/omarchyBox-0.1.13-arm64.dmg"
URL = "https://update.claudeuse.com/omarchybox/releases/0.1.13/omarchyBox-0.1.13-arm64.dmg"
RECORD = dict(schema=1, bundleID="com.jingming.omarchybox", architecture="arm64", channel="stable",
              platform="macos", version="0.1.13", build=14, minimumSystemVersion="15.0",
              publishedAt="2026-12-13T00:00:00Z", notes={"en": "Update", "zh-Hans": "更新"},
              url=URL, size=len(IMAGE), sha256=hashlib.sha256(IMAGE).hexdigest())
RAW = json.dumps(RECORD).encode()


class Response(io.BytesIO):
    def __init__(self, data=IMAGE, url=URL, status=200, length=None):
        super().__init__(data)
        self.status = status
        self.url = url
        self.headers = {} if length is None else {"Content-Length": str(length)}


class MacUpdateTests(unittest.TestCase):
    def test_public_download_has_no_credentials(self):
        with patch.object(mac, "build_opener") as build:
            build.return_value.open.return_value = Response(length=len(IMAGE))
            self.assertEqual(mac.verify(RAW), RECORD)
            request = build.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, URL)
            self.assertFalse(request.has_header("Authorization"))
            self.assertFalse(request.has_header("Cookie"))

    def test_wrong_channel_fails_before_download(self):
        with patch.object(mac, "build_opener") as build:
            for key, value in (
                ("schema", True), ("bundleID", "other"), ("channel", "beta"), ("platform", "linux"),
                ("architecture", "x86_64"), ("build", False), ("version", "0.1.13-rc"),
                ("minimumSystemVersion", "bad"), ("notes", {"en": "no translation"}),
                ("publishedAt", "yesterday"), ("size", 2**30 + 1), ("size", True),
                ("sha256", "incorrect"), ("url", URL + "?a=1"), ("url", GITHUB_URL),
                ("url", URL.replace("0.1.13", "0.1.14")), ("url", URL.replace("update.claudeuse.com", "other.invalid")),
                ("url", URL.replace("https:", "http:")), ("url", URL.replace("releases/", "releases/mac-v")),
            ):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    mac.verify(json.dumps(RECORD | {key: value}).encode())
            for bad in (RAW[:-1] + b', "size": 11}', RAW + b" " * mac.MAX_JSON, b'{"release":"v0.1.22"}'):
                with self.assertRaises(ValueError):
                    mac.verify(bad)
            build.assert_not_called()

    def test_missing_manifest_fails_before_download(self):
        with patch.object(mac, "CHANNEL", script / "absent"), patch.object(mac, "build_opener") as build:
            with self.assertRaisesRegex(SystemExit, "Missing or invalid"):
                mac.main()
            build.assert_not_called()

    def test_all_redirects_are_rejected(self):
        redirect = mac.RejectRedirects()
        request = Request(URL)
        for url in (URL, URL + "?part=1", GITHUB_URL, "https://release-assets.githubusercontent.com/test"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                redirect.redirect_request(request, None, 302, "", {}, url)

    def test_corrupt_downloads_and_error_pages_fail(self):
        with patch.object(mac, "build_opener") as build:
            for response in (Response(status=404), Response(status=302), Response(url=GITHUB_URL),
                             Response(length=1), Response(data=IMAGE[:-1]), Response(data=IMAGE + b"e"),
                             Response(data=IMAGE.upper())):
                build.return_value.open.return_value = response
                with self.assertRaises(ValueError):
                    mac.verify(RAW)


if __name__ == "__main__":
    unittest.main()
