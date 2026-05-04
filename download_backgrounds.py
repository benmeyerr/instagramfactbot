"""
Download free background videos from Pexels for fact video generation.

Usage:
    1. Get a free API key at https://www.pexels.com/api/
    2. Run: python download_backgrounds.py --api-key YOUR_KEY
    3. Or set environment variable: PEXELS_API_KEY=YOUR_KEY

Downloads vertical gameplay, satisfying, and ASMR-style videos automatically.
"""
import argparse
import os
import sys
import time
from pathlib import Path

import requests

BACKGROUND_DIR = Path(__file__).parent / "backgrounds"
BACKGROUND_DIR.mkdir(parents=True, exist_ok=True)

SEARCH_QUERIES = [
    ("subway surfers gameplay", "gaming"),
    ("minecraft gameplay", "gaming"),
    ("satisfying slime asmr", "asmr"),
    ("satisfying soap cutting", "asmr"),
    ("sand cutting satisfying", "asmr"),
    ("calligraphy satisfying", "satisfying"),
    ("paint mixing satisfying", "satisfying"),
    ("cake decorating satisfying", "satisfying"),
    ("oddly satisfying", "satisfying"),
    ("kinetic sand", "asmr"),
    ("water flowing nature", "nature"),
    ("lava lamp close up", "abstract"),
    ("neon lights abstract", "abstract"),
    ("racing game gameplay", "gaming"),
    ("parkour running", "action"),
]

PEXELS_BASE = "https://api.pexels.com"


def search_videos(api_key, query, per_page=5, orientation="portrait"):
    headers = {"Authorization": api_key}
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": orientation,
    }
    resp = requests.get(f"{PEXELS_BASE}/v1/videos/search", headers=headers, params=params)
    resp.raise_for_status()
    return resp.json()


def pick_best_file(video_files, min_height=720):
    mp4_files = [f for f in video_files if f.get("file_type") == "video/mp4"]
    hd = [f for f in mp4_files if f.get("height", 0) >= min_height]
    if hd:
        hd.sort(key=lambda f: f.get("height", 0))
        return hd[0]
    if mp4_files:
        mp4_files.sort(key=lambda f: f.get("height", 0), reverse=True)
        return mp4_files[0]
    return None


def download_file(url, dest_path):
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    total = int(resp.headers.get("content-length", 0))
    downloaded = 0
    with open(dest_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
            downloaded += len(chunk)
            if total > 0:
                pct = downloaded / total * 100
                print(f"\r    Downloading: {pct:.0f}%", end="", flush=True)
    print()


def main():
    parser = argparse.ArgumentParser(description="Download background videos from Pexels")
    parser.add_argument("--api-key", type=str, default=None, help="Pexels API key")
    parser.add_argument("--max-per-query", type=int, default=2, help="Max videos per search query")
    parser.add_argument("--max-total", type=int, default=15, help="Max total videos to download")
    parser.add_argument("--min-duration", type=int, default=15, help="Minimum video duration in seconds")
    parser.add_argument("--queries", type=str, nargs="*", default=None,
                        help="Custom search queries (overrides built-in list)")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("PEXELS_API_KEY")
    if not api_key:
        print("ERROR: No API key provided.")
        print()
        print("Get a free key at: https://www.pexels.com/api/")
        print()
        print("Then run:")
        print('  python download_backgrounds.py --api-key YOUR_KEY')
        print()
        print("Or set the environment variable:")
        print('  set PEXELS_API_KEY=YOUR_KEY')
        sys.exit(1)

    if args.queries:
        queries = [(q, "custom") for q in args.queries]
    else:
        queries = SEARCH_QUERIES

    downloaded_count = 0
    existing = set(f.stem for f in BACKGROUND_DIR.glob("*.mp4"))

    print(f"Downloading background videos to: {BACKGROUND_DIR}")
    print(f"Already have {len(existing)} videos")
    print()

    for query, category in queries:
        if downloaded_count >= args.max_total:
            break

        print(f"[{category.upper()}] Searching: '{query}'...")
        try:
            data = search_videos(api_key, query, per_page=args.max_per_query)
        except requests.HTTPError as e:
            print(f"  API error: {e}")
            continue

        videos = data.get("videos", [])
        if not videos:
            print("  No results found")
            continue

        for video in videos:
            if downloaded_count >= args.max_total:
                break

            vid_id = video.get("id")
            duration = video.get("duration", 0)

            if duration < args.min_duration:
                print(f"  Skipping video {vid_id} (too short: {duration}s)")
                continue

            slug = query.replace(" ", "_")[:30]
            filename = f"{category}_{slug}_{vid_id}"

            if filename in existing:
                print(f"  Already have: {filename}.mp4")
                continue

            best = pick_best_file(video.get("video_files", []))
            if not best:
                print(f"  No suitable file for video {vid_id}")
                continue

            dest = BACKGROUND_DIR / f"{filename}.mp4"
            res = f"{best.get('width', '?')}x{best.get('height', '?')}"
            print(f"  Downloading: {filename}.mp4 ({res}, {duration}s)")

            try:
                download_file(best["link"], dest)
                downloaded_count += 1
                print(f"  Saved! ({downloaded_count}/{args.max_total})")
            except Exception as e:
                print(f"  Download failed: {e}")
                if dest.exists():
                    dest.unlink()

            time.sleep(0.5)

        time.sleep(1.0)

    print()
    print(f"Done! Downloaded {downloaded_count} new videos.")
    total = len(list(BACKGROUND_DIR.glob("*.mp4")))
    print(f"Total videos in backgrounds/: {total}")


if __name__ == "__main__":
    main()
