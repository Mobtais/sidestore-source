#!/usr/bin/env python3
"""Generate SideStore/AltStore compatible apps.json from GitHub Releases."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "sources.json"
OUTPUT_FILE = ROOT / "apps.json"


def fetch_latest_release(repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "sidestore-source-updater/1.0",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_ipa_asset(release: dict, preferred_name: str | None) -> dict | None:
    assets = release.get("assets") or []
    if preferred_name:
        for asset in assets:
            if asset.get("name") == preferred_name:
                return asset
    for asset in assets:
        if str(asset.get("name", "")).lower().endswith(".ipa"):
            return asset
    return None


def clean_version(tag: str) -> str:
    return tag.lstrip("vV").strip()


def build_feed() -> dict:
    config = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    apps_out = []

    for entry in config.get("apps", []):
        repo = entry["repo"]
        try:
            release = fetch_latest_release(repo)
        except urllib.error.URLError as exc:
            print(f"[WARN] Could not fetch {repo}: {exc}", file=sys.stderr)
            continue

        asset = find_ipa_asset(release, entry.get("assetName"))
        if not asset:
            print(f"[WARN] No .ipa asset found for {repo} ({release.get('tag_name')})", file=sys.stderr)
            continue

        version = clean_version(release.get("tag_name") or "0.0.0")
        pub_date = (release.get("published_at") or "")[:10]
        notes = (release.get("body") or "").strip()[:1500]
        download_url = asset["browser_download_url"]
        size = int(asset.get("size") or 0)

        app_item = {
            "name": entry["name"],
            "bundleIdentifier": entry["bundleIdentifier"],
            "developerName": entry.get("developerName", repo.split("/")[0]),
            "subtitle": entry.get("subtitle", ""),
            "localizedDescription": entry.get("localizedDescription", ""),
            "iconURL": entry.get("iconURL", ""),
            "tintColor": entry.get("tintColor", config.get("tintColor", "#0A84FF")),
            "category": entry.get("category", "utilities"),
            "version": version,
            "versionDate": pub_date,
            "versionDescription": notes,
            "downloadURL": download_url,
            "size": size,
            "versions": [
                {
                    "version": version,
                    "date": pub_date,
                    "localizedDescription": notes,
                    "downloadURL": download_url,
                    "size": size,
                }
            ],
        }
        apps_out.append(app_item)
        print(f"[OK] {entry['name']}: {version} ({asset['name']}, {size} bytes)")

    return {
        "name": config.get("name", "Personal SideStore Source"),
        "subtitle": config.get("subtitle", ""),
        "description": config.get("description", ""),
        "identifier": config.get("identifier", "dk.local.sidestore.source"),
        "tintColor": config.get("tintColor", "#0A84FF"),
        "apps": apps_out,
        "news": [],
    }


def main() -> int:
    feed = build_feed()
    if not feed["apps"]:
        print("[ERROR] No apps generated; aborting write.", file=sys.stderr)
        return 1

    OUTPUT_FILE.write_text(
        json.dumps(feed, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"[DONE] Wrote {OUTPUT_FILE} with {len(feed['apps'])} apps.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
