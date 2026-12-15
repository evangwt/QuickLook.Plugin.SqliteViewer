#!/usr/bin/env python3
"""Submit the documentation URLs to IndexNow (Bing, Yandex, Seznam, Naver)."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY_FILE = ROOT / "Scripts" / "indexnow-key.txt"
SITE = "https://evangwt.github.io/QuickLook.Plugin.SqliteViewer"
HOST = "evangwt.github.io"
ENDPOINT = "https://api.indexnow.org/indexnow"
URLS = [
    SITE + "/",
    SITE + "/zh/",
    SITE + "/en/",
    SITE + "/dev/",
]


def main() -> int:
    try:
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    except OSError as exc:
        print(f"Unable to read IndexNow key: {exc}", file=sys.stderr)
        return 1
    if not key:
        print("IndexNow key is empty", file=sys.stderr)
        return 1
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{SITE}/{key}.txt",
        "urlList": URLS,
    }
    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "QuickLook.Plugin.SqliteViewer/IndexNow",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            status = response.status
            body = response.read().decode("utf-8", "replace").strip()
            print(f"IndexNow: HTTP {status}" + (f" {body}" if body else ""))
            return 0 if status in (200, 202) else 1
    except urllib.error.HTTPError as exc:
        print(f"IndexNow: HTTP {exc.code} {exc.reason}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"IndexNow request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
