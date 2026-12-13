#!/usr/bin/env python3
"""Read-only check of the public Mac feed and its exact anonymous DMG download."""

from datetime import datetime
import hashlib
from http.client import HTTPException
import json
from pathlib import Path
import re
import sys
from urllib.request import HTTPRedirectHandler, Request, build_opener


CHANNEL = Path(__file__).resolve().parents[1] / "updates/macos/arm64/stable.json"
MAX_JSON = 128 * 1024
RELEASES = "https://update.claudeuse.com/omarchybox/releases"


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return result


def parse_manifest(raw):
    if len(raw) > MAX_JSON:
        raise ValueError("Manifest exceeds the client size limit")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
    identity = {"schema": 1, "bundleID": "com.jingming.omarchybox", "architecture": "arm64",
                "channel": "stable", "platform": "macos"}
    metadata = {"version", "build", "minimumSystemVersion", "publishedAt", "notes", "url", "size", "sha256"}
    if (not isinstance(data, dict) or set(data) != set(identity) | metadata
            or type(data["schema"]) is not int or any(data[k] != v for k, v in identity.items())):
        raise ValueError("Expected the stable macOS arm64 channel")
    version = data["version"]
    if (not isinstance(version, str) or len(version) > 32
            or not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version)
            or any(int(n) >= 2**63 for n in version.split("."))
            or type(data["build"]) is not int or not 0 < data["build"] < 2**63
            or not isinstance(data["minimumSystemVersion"], str)
            or not re.fullmatch(r"[1-9][0-9]?(?:\.(?:0|[1-9][0-9]?)){0,2}", data["minimumSystemVersion"])):
        raise ValueError("Invalid version, build or minimum system version")
    expected = f"{RELEASES}/{version}/omarchyBox-{version}-arm64.dmg"
    if (data["url"] != expected or type(data["size"]) is not int or not 0 < data["size"] <= 1 << 30
            or not isinstance(data["sha256"], str) or not re.fullmatch("[a-f0-9]{64}", data["sha256"])):
        raise ValueError("Expected a pinned versioned DMG with a valid size and digest")
    notes = data["notes"]
    if (not isinstance(notes, dict) or set(notes) != {"en", "zh-Hans"}
            or any(not isinstance(v, str) or not v.strip() or len(v.encode()) > 16384 for v in notes.values())):
        raise ValueError("Expected English and Simplified Chinese release notes")
    stamp = data["publishedAt"]
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    if not isinstance(stamp, str) or datetime.strptime(stamp, fmt).strftime(fmt) != stamp:
        raise ValueError("Expected a UTC publication timestamp")
    return data


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("The published DMG must download without redirects")


def verify(raw):
    record = parse_manifest(raw)
    request = Request(record["url"], headers={"Accept-Encoding": "identity", "User-Agent": "omarchyBox-dist-check"})
    digest = hashlib.sha256()
    total = 0
    with build_opener(RejectRedirects()).open(request, timeout=60) as response:
        if response.status != 200 or response.url != record["url"]:
            raise ValueError("Expected a direct successful download from update.claudeuse.com")
        length = response.headers.get("Content-Length")
        if length is not None and length != str(record["size"]):
            raise ValueError("DMG Content-Length mismatch")
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > record["size"]:
                raise ValueError("Download exceeds the declared size")
            digest.update(chunk)
    if total != record["size"] or digest.hexdigest() != record["sha256"]:
        raise ValueError("Download size or SHA-256 mismatch")
    return record


def main():
    if not CHANNEL.is_file() or CHANNEL.is_symlink() or CHANNEL.resolve() != CHANNEL:
        sys.exit("Missing or invalid updates/macos/arm64/stable.json")
    try:
        with CHANNEL.open("rb") as stream:
            record = verify(stream.read(MAX_JSON + 1))
    except (ValueError, OSError, HTTPException, RecursionError) as exc:
        # Avoid echoing untrusted URLs or content to Actions.
        sys.exit(f"Could not verify stable.json and its public DMG ({type(exc).__name__})")
    print(f"Verified macOS {record['version']} build {record['build']}, "
          f"{record['size']} bytes, SHA-256 {record['sha256']}")


if __name__ == "__main__":
    main()
