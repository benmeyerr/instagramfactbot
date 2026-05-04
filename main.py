import argparse
import sys

from config import (
    FACTS_FILE, TEMP_DIR, VIDEO_DURATION,
    PADDING_BETWEEN_FACTS, ensure_dirs,
)
from fact_engine import load_facts, select_facts_for_duration
from tts_engine import TTSEngine
from video_composer import VideoComposer
from templates import get_template, list_templates, apply_template


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate fact videos for TikTok, Instagram Reels, and YouTube Shorts"
    )
    parser.add_argument("--facts", type=str, default=None, help="Path to custom facts JSON file")
    parser.add_argument("--background", type=str, default=None, help="Path to a specific background video")
    parser.add_argument("--music", type=str, default=None, help="Path to a specific music track")
    parser.add_argument("--no-music", action="store_true", help="Disable background music")
    parser.add_argument("--output", type=str, default=None, help="Output filename (e.g. my_video.mp4)")
    parser.add_argument("--count", type=int, default=None, help="Number of videos to generate")
    parser.add_argument("--template", type=str, default=None,
                        help="Video style template (gaming, asmr, nature, neon, dark, minimal)")
    parser.add_argument("--list-templates", action="store_true", help="Show available templates and exit")
    return parser.parse_args()


def generate_one_video(args, video_number=None):
    import config
    facts_file = args.facts or FACTS_FILE
    padding = config.PADDING_BETWEEN_FACTS
    duration = VIDEO_DURATION

    print(f"\n{'=' * 50}")
    if video_number is not None:
        print(f"  GENERATING VIDEO {video_number}")
    else:
        print(f"  GENERATING FACT VIDEO")
    if args.template:
        print(f"  Template: {args.template}")
    print(f"{'=' * 50}")

    print(f"\n[1/4] Loading facts from {facts_file}...")
    facts = load_facts(facts_file)
    print(f"  Found {len(facts)} facts")

    selected = select_facts_for_duration(facts, duration, padding)
    print(f"  Selected {len(selected)} facts for ~60s video")

    print(f"\n[2/4] Generating text-to-speech audio...")
    tts = TTSEngine(output_dir=TEMP_DIR)

    try:
        tts_results = tts.generate_all(selected)

        total = sum(r["duration"] for r in tts_results) + padding * (len(tts_results) + 1)
        while total > duration and len(tts_results) > 1:
            tts_results.pop()
            print(f"  Trimmed a fact to fit in {duration}s")
            total = sum(r["duration"] for r in tts_results) + padding * (len(tts_results) + 1)

        print(f"  Total narration time: {total:.1f}s")

        print(f"\n[3/4] Composing video...")
        composer = VideoComposer(
            background_path=args.background,
            music_path=args.music,
            no_music=args.no_music,
        )

        output_path = composer.render(tts_results, output_filename=args.output)

        print(f"\n[4/4] Done!")
        print(f"  Video saved to: {output_path}")
        return output_path

    finally:
        tts.cleanup()


def main():
    args = parse_args()

    if args.list_templates:
        list_templates()
        return

    ensure_dirs()

    if args.template:
        template = get_template(args.template)
        overrides = apply_template(template)
        print(f"Applied template: {args.template}")
        print(f"  Style: {template['description']}")

    count = args.count or 1

    try:
        for i in range(count):
            label = i + 1 if count > 1 else None
            output_arg = args.output
            if count > 1:
                args.output = None
            generate_one_video(args, video_number=label)
            args.output = output_arg

    except FileNotFoundError as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
