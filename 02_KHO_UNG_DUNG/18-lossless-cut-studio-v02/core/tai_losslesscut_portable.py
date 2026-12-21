#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tai ban LosslessCut Portable chinh hang tu GitHub Releases ve portable_bin/ (khong luu .7z trong Git)."""
import json, urllib.request
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
BIN_DIR = APP_DIR / "portable_bin"
BIN_DIR.mkdir(parents=True, exist_ok=True)
API = "https://api.github.com/repos/mifi/lossless-cut/releases/latest"

def main():
    req = urllib.request.Request(API, headers={"User-Agent": "KTCS-LosslessCut-Downloader/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    asset = next((a for a in data.get("assets", []) if "win-x64.7z" in a.get("name", "")), None)
    if not asset:
        print("[LOI] Khong tim thay goi win-x64.7z trong ban phat hanh moi nhat.")
        return 1
    out = BIN_DIR / asset["name"]
    print(f"[TAI VE] {asset['name']} ({asset['size']/1048576:.1f} MB) -> {out}")
    print(f"Link chinh hang: {asset['browser_download_url']}")
    urllib.request.urlretrieve(asset["browser_download_url"], out)
    print("[HOAN TAT] Hay giai nen bang 7-Zip / WinRAR vao cung thu muc portable_bin/ de co LosslessCut.exe (giu nguyen thu muc resources/app.asar).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
