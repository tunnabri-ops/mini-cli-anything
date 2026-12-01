#!/usr/bin/env python3
"""Generated CLI for libreoffice — made by mini CLI-Anything.

Drives the real soffice binary. Run `<cmd> --help` for usage.
Do not edit by hand: regenerate with `cli-anything generate libreoffice`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cli_anything.runner import run_command
from cli_anything.spec import load_spec

SPEC = load_spec(Path(__file__).resolve().parent.parent / "cli_anything" / "apps" / "libreoffice.json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="libreoffice", description=SPEC.description)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the exact command instead of running it")
    sub = parser.add_subparsers(dest="command", required=True)
    p_convert = sub.add_parser("convert", help='Convert a document to another format (pdf, txt, html, docx).')
    p_convert.add_argument("input")
    p_convert.add_argument("--format", default='pdf')
    p_convert.add_argument("--outdir", default='.')
    p_to_pdf = sub.add_parser("to-pdf", help='Convert a document to PDF in the same folder.')
    p_to_pdf.add_argument("input")
    p_to_pdf.add_argument("--outdir", default='.')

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
