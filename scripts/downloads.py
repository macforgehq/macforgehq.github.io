#!/usr/bin/env python3
"""Count MacForge installs from GitHub release downloads.

GitHub keeps a download count on every release asset, so there is nothing to
embed in the apps or the website: no cookies, no tracker, no telemetry.
Run by .github/workflows/downloads.yml once a day, or by hand:

    python3 scripts/downloads.py

Writes installs/downloads.json (current numbers), installs/history.json (one
snapshot per day, so growth shows up) and prints a Markdown table.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "installs"

# Same apps as the website: the eight in the grid plus the "Also in the forge" tools.
APPS = [
    ("top-frame/top-frame", "Top Frame"),
    ("Sollama123/autoframe", "AutoFrame"),
    ("Sollama123/passdrill", "Passdrill"),
    ("Sollama123/ClearMic", "ClearMic"),
    ("Sollama123/FocusLockAI", "Focus Lock AI"),
    ("Sollama123/Keyflux", "Keyflux"),
    ("Sollama123/zelquen", "Zelquen"),
    ("Sollama123/banish", "Banish"),
    ("top-frame/topframe-detect", "topframe-detect"),
    ("Sollama123/leakcheck", "leakcheck"),
    ("Sollama123/devreport", "devreport"),
    ("Sollama123/ai-humanizer", "ai-humanizer"),
]

# Installable files only. Checksums, symbols, docs and videos are not installs.
INSTALLABLE = re.compile(r"\.(dmg|pkg|zip|exe|msi|deb|rpm|appimage|crx|apk|tar\.gz|tgz|tar\.xz)$", re.I)
NOT_AN_INSTALL = re.compile(r"(sha\d*|checksum|sums|symbols?|dsym|source|licen[cs]e|\.pdf$|\.txt$|\.md$|\.mp4$)", re.I)


def api_get(url: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "macforge-download-stats"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def releases(repo: str) -> list[dict]:
    out: list[dict] = []
    page = 1
    while True:
        chunk = api_get(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
        out.extend(r for r in chunk if not r.get("draft"))
        if len(chunk) < 100:
            return out
        page += 1


def counts_as_install(name: str) -> bool:
    return bool(INSTALLABLE.search(name)) and not NOT_AN_INSTALL.search(name)


def snapshot() -> dict:
    apps = []
    for repo, name in APPS:
        rels = releases(repo)
        downloads = sum(a.get("download_count", 0) for r in rels for a in r.get("assets", []) if counts_as_install(a["name"]))
        latest = rels[0] if rels else None
        apps.append({
            "repo": repo,
            "name": name,
            "downloads": downloads,
            "releases": len(rels),
            "latest": latest["tag_name"] if latest else None,
            "latest_at": latest.get("published_at") if latest else None,
        })
    return {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": "GitHub release-asset downloads (installable files only). A download is not a unique person.",
        "apps": apps,
        "total": sum(a["downloads"] for a in apps),
    }


def delta_vs_yesterday(hist: dict, day: str, repo: str, current: int) -> str:
    earlier = [d for d in hist if d < day]
    if not earlier:
        return "—"
    before = hist[max(earlier)].get(repo)
    if before is None:
        return "—"
    diff = current - before
    return f"+{diff:,}" if diff > 0 else f"{diff:,}"


def main() -> int:
    data = snapshot()
    day = data["updated"][:10]
    OUT.mkdir(exist_ok=True)

    hist_path = OUT / "history.json"
    hist = json.loads(hist_path.read_text()) if hist_path.exists() else {}
    hist[day] = {a["repo"]: a["downloads"] for a in data["apps"]}
    hist = dict(sorted(hist.items()))

    (OUT / "downloads.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    hist_path.write_text(json.dumps(hist, indent=2, ensure_ascii=False) + "\n")

    lines = [
        f"### MacForge installs — {day} (GitHub release downloads)",
        "",
        "| App | Downloads | vs. previous day | Releases | Latest |",
        "|---|---:|---:|---:|---|",
    ]
    for a in data["apps"]:
        lines.append(
            f"| [{a['name']}](https://github.com/{a['repo']}) | {a['downloads']:,} "
            f"| {delta_vs_yesterday(hist, day, a['repo'], a['downloads'])} "
            f"| {a['releases']} | {a['latest'] or '—'} |"
        )
    lines += ["", f"**Total: {data['total']:,} downloads.** Installable files only (no checksums, symbols or docs).", ""]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
