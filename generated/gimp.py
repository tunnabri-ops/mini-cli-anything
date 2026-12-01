#!/usr/bin/env python3
"""Generated CLI for gimp — made by mini CLI-Anything.

Drives the real gimp binary. Run `<cmd> --help` for usage.
Do not edit by hand: regenerate with `cli-anything generate gimp`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cli_anything.runner import run_command
from cli_anything.spec import load_spec

SPEC = load_spec(Path(__file__).resolve().parent.parent / "cli_anything" / "apps" / "gimp.json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="gimp", description=SPEC.description)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the exact command instead of running it")
    sub = parser.add_subparsers(dest="command", required=True)
    p_resize = sub.add_parser("resize", help='Resize an image to a width, keeping aspect ratio, and save it.')
    p_resize.add_argument("input")
    p_resize.add_argument("output")
    p_resize.add_argument("--width", default='800')
    p_convert_format = sub.add_parser("convert-format", help='Open an image and save it in another format (by output extension).')
    p_convert_format.add_argument("input")
    p_convert_format.add_argument("output")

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
