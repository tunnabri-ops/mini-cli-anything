#!/usr/bin/env python3
"""Generated CLI for audacity — made by mini CLI-Anything.

Drives the real audacity binary. Run `<cmd> --help` for usage.
Do not edit by hand: regenerate with `cli-anything generate audacity`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cli_anything.runner import run_command
from cli_anything.spec import load_spec

SPEC = load_spec(Path(__file__).resolve().parent.parent / "cli_anything" / "apps" / "audacity.json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="audacity", description=SPEC.description)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the exact command instead of running it")
    sub = parser.add_subparsers(dest="command", required=True)
    p_normalize = sub.add_parser("normalize", help='Normalize the open project to -1 dB peak and export it as MP3.')
    p_normalize.add_argument("output")
    p_export_mp3 = sub.add_parser("export-mp3", help='Export the open project as MP3.')
    p_export_mp3.add_argument("output")
    p_trim_silence = sub.add_parser("trim-silence", help='Trim leading/trailing silence in the open project, then export as MP3.')
    p_trim_silence.add_argument("output")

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
