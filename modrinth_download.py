#!/usr/bin/env python3

import argparse
import json
import os
import sys
import urllib.request
import urllib.parse
from pathlib import Path


API = "https://api.modrinth.com/v2"
HEADERS = {"User-Agent": "modrinth-download-script/1.0"}


def api_get(path: str, params: dict = None) -> dict | list:
    url = f"{API}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(
            {k: json.dumps(v) if isinstance(v, list) else v for k, v in params.items()}
        )
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def get_latest_mc_version() -> str:
    data = api_get("/tag/game_version")
    releases = [v["version"] for v in data if v["version_type"] == "release"]
    return releases[0]  # Modrinth returns newest first


def resolve_versions(project_id: str, mc_version: str, loader: str) -> list:
    params = {"game_versions": [mc_version]}
    if loader:
        params["loaders"] = [loader]
    return api_get(f"/project/{project_id}/version", params)


def download_file(url: str, dest: Path, filename: str):
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / filename
    if out.exists():
        print(f"  [skip] {filename} already exists")
        return
    print(f"  -> {filename}")
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp, open(out, "wb") as f:
        while chunk := resp.read(65536):
            f.write(chunk)


def parse_slug(entry: str) -> str:
    entry = entry.strip()
    if entry.startswith("https://modrinth.com/"):
        return entry.rstrip("/").split("/")[-1]
    return entry


def load_mod_list(path: str) -> list[str]:
    mods = []
    with open(path) as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line:
                mods.append(parse_slug(line))
    return mods


def main():
    parser = argparse.ArgumentParser(description="Download Modrinth mods for a Minecraft version")
    parser.add_argument("mods", nargs="*", help="Mod slugs or project IDs")
    parser.add_argument("--mc-version", default="latest", help="Minecraft version (default: latest release)")
    parser.add_argument("--loader", default="fabric", choices=["fabric", "forge", "neoforge", "quilt", ""], help="Mod loader (default: fabric)")
    parser.add_argument("--file", "-f", help="Text file with one mod slug/ID per line")
    parser.add_argument("--out", "-o", default="mods", help="Output directory (default: ./mods)")
    args = parser.parse_args()

    mod_list = [parse_slug(m) for m in args.mods]
    if args.file:
        mod_list += load_mod_list(args.file)

    if not mod_list:
        parser.error("Provide mod slugs as arguments or via --file")

    mc_version = args.mc_version
    if mc_version == "latest":
        mc_version = get_latest_mc_version()
        print(f"Latest Minecraft release: {mc_version}")

    out_dir = Path(args.out)
    loader = args.loader or None

    print(f"\nDownloading {len(mod_list)} mod(s) for MC {mc_version}" + (f" [{loader}]" if loader else "") + "\n")

    ok, skipped, failed = [], [], []

    for slug in mod_list:
        print(f"[{slug}]")
        try:
            versions = resolve_versions(slug, mc_version, loader)
            if not versions:
                print(f"  [!] No version found for MC {mc_version}" + (f" + {loader}" if loader else ""))
                skipped.append(slug)
                continue

            best = versions[0]
            primary = next(
                (f for f in best["files"] if f.get("primary")),
                best["files"][0]
            )
            download_file(primary["url"], out_dir, primary["filename"])
            ok.append(slug)
        except urllib.error.HTTPError as e:
            print(f"  [!] HTTP {e.code}: {e.reason}")
            failed.append(slug)
        except Exception as e:
            print(f"  [!] {e}")
            failed.append(slug)

    print(f"\nDone: {len(ok)} downloaded, {len(skipped)} skipped, {len(failed)} failed")
    if skipped:
        print("  Skipped (no compatible version):", ", ".join(skipped))
    if failed:
        print("  Failed:", ", ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
