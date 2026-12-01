"""mini CLI-Anything — make any desktop app agent-native.

``cli-anything list``                — show the bundled apps
``cli-anything generate <app>``      — write generated/<app>.py + <app>.SKILL.md
``cli-anything generate --all``      — generate all bundled apps
``cli-anything run <app> <cmd> ...`` — run one command (--dry-run to preview)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .generator import generate_all, generate_cli, generate_skill
from .runner import run_command
from .spec import load_all_specs

__version__ = "0.1.0"


def _specs():
    return load_all_specs()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="cli-anything", description="Make any desktop app agent-native."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="action", required=True)

    sub.add_parser("list", help="list the bundled apps and their commands")

    gen = sub.add_parser("generate", help="generate a CLI + SKILL.md for an app")
    gen.add_argument("app", nargs="?", help="app name, or omit with --all")
    gen.add_argument("--all", action="store_true")
    gen.add_argument("--out", default="generated")

    run = sub.add_parser("run", help="run one app command for real")
    run.add_argument("app")
    run.add_argument("command")
    run.add_argument("--dry-run", action="store_true")
    run.add_argument("args", nargs="*",
                     help="values for the command's arguments, in order, "
                          "plus --name value for optional ones")

    # parse_known_args so `run` accepts any --name value option a command
    # declares (e.g. --format pdf), without pre-declaring every option.
    args, extras = parser.parse_known_args(argv)
    specs = {s.name: s for s in _specs()}

    if args.action == "list":
        for spec in _specs():
            print(f"{spec.name} ({spec.binary}): {spec.description}")
            for cmd in spec.commands:
                print(f"  {cmd.name} {' '.join('<'+a+'>' for a in cmd.args)}"
                      f" — {cmd.description}")
        return 0

    if args.action == "generate":
        chosen = list(specs.values()) if args.all else [specs[args.app]]
        out = Path(args.out)
        for spec in chosen:
            (out / f"{spec.name}.py").write_text(generate_cli(spec), encoding="utf-8")
            (out / f"{spec.name}.py").chmod(0o755)
            (out / f"{spec.name}.SKILL.md").write_text(
                generate_skill(spec), encoding="utf-8")
            print(f"generated {out / (spec.name + '.py')} and "
                  f"{out / (spec.name + '.SKILL.md')}")
        return 0

    # run
    spec = specs[args.app]
    cmd = spec.command(args.command)
    values: dict[str, str] = {}
    positional = list(args.args) + list(extras)
    for name in cmd.args:
        if not positional:
            print(f"missing argument <{name}> for {args.app} {args.command}",
                  file=sys.stderr)
            return 2
        values[name] = positional.pop(0)
    while positional:
        item = positional.pop(0)
        if item.startswith("--") and positional:
            values[item[2:]] = positional.pop(0)
        else:
            print(f"unexpected argument {item!r}", file=sys.stderr)
            return 2
    result = run_command(spec, args.command, values, dry_run=args.dry_run)
    if result.stdout:
        sys.stdout.write(result.stdout)
    if result.stderr:
        sys.stderr.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
