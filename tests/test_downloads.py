#!/usr/bin/env python3
"""Self-check for the download-only filter in scripts/downloads.py.

    python3 tests/test_downloads.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import downloads  # noqa: E402

if __name__ == "__main__":
    c = downloads.counts_as_install
    # installable files count
    assert c("Top-Frame-5.0.0-macOS.dmg")
    assert c("Top-Frame-5.0.0-macOS.zip")
    assert c("Top-Frame-5.0.0-Linux-x86_64.AppImage")
    assert c("Top-Frame-5.0.0-Windows-x64-setup.exe")
    assert c("Passdrill.zip")
    assert c("foo.deb")
    # checksums, symbols, docs and videos don't
    assert not c("SHA256SUMS.txt")
    assert not c("SHA256SUMS-linux.txt")
    assert not c("Top-Frame-5.0.0-macOS-dSYM.zip")
    assert not c("Top-Frame-5.0.0-Linux-x86_64-symbols.tar.gz")
    assert not c("passdrill-code.pdf")
    assert not c("latest.json")
    assert not c("top-frame-1.0-launch-film.mp4")
    print("ok")
