#!/usr/bin/env python3
"""Generated CLI for vlc — made by mini CLI-Anything.

Drives the real cvlc binary. Run `<cmd> --help` for usage.
Do not edit by hand: regenerate with `cli-anything generate vlc`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cli_anything.runner import run_command
from cli_anything.spec import load_spec

SPEC = load_spec(Path(__file__).resolve().parent.parent / "cli_anything" / "apps" / "vlc.json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="vlc", description=SPEC.description)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the exact command instead of running it")
    sub = parser.add_subparsers(dest="command", required=True)
    p_play = sub.add_parser("play", help='Play a file headlessly and exit when it ends.')
    p_play.add_argument("input")
    p_to_mp4 = sub.add_parser("to-mp4", help='Transcode a video to MP4 (H.264 + AAC).')
    p_to_mp4.add_argument("input")
    p_to_mp4.add_argument("output")
    p_extract_audio = sub.add_parser("extract-audio", help='Extract the audio track of a video as MP3.')
    p_extract_audio.add_argument("input")
    p_extract_audio.add_argument("output")

    args = parser.parse_args(argv)
    cmd = SPEC.command(args.command)
    values = {}
    for name in cmd.args:
        values[name] = getattr(args, name)
    for name in cmd.optional_args:
        value = getattr(args, name, None)
        if value is not None:
            values[name] = value
    result = run_command(SPEC, args.command, values, dry_run=args.dry_run)
    if result.stdout:
        sys.stdout.write(result.stdout)
    if result.stderr:
        sys.stderr.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
