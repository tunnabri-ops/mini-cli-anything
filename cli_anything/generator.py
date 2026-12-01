"""Generate a working CLI script and a SKILL.md from an AppSpec.

The generated CLI is a real, standalone Python script (stdlib only): it
parses its command's arguments, fills the spec's argv template, and runs
the real binary through ``cli_anything.runner``. It is not a stub — the
same argv the dry-run prints is the argv that executes.
"""
from __future__ import annotations

from pathlib import Path

from .spec import AppSpec

CLI_TEMPLATE = '''#!/usr/bin/env python3
"""Generated CLI for {app_name} — made by mini CLI-Anything.

Drives the real {binary} binary. Run `<cmd> --help` for usage.
Do not edit by hand: regenerate with `cli-anything generate {app_name}`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cli_anything.runner import run_command
from cli_anything.spec import load_spec

SPEC = load_spec(Path(__file__).resolve().parent.parent / "cli_anything" / "apps" / "{app_name}.json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="{app_name}", description=SPEC.description)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the exact command instead of running it")
    sub = parser.add_subparsers(dest="command", required=True)
{parsers}
    args = parser.parse_args(argv)
    cmd = SPEC.command(args.command)
    values = {{}}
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
'''

_COMMAND_PARSER = '''    p_{varname} = sub.add_parser("{name}", help={description!r})
{arg_lines}
'''


def _var(name: str) -> str:
    return name.replace("-", "_")


def _arg_lines(cmd) -> str:
    var = _var(cmd.name)
    lines = []
    for name in cmd.args:
        lines.append(f'    p_{var}.add_argument("{name}")')
    for name, default in cmd.optional_args.items():
        lines.append(
            f'    p_{var}.add_argument("--{name}", default={default!r})'
        )
    return "\n".join(lines)


def generate_cli(spec: AppSpec) -> str:
    parsers = "".join(
        _COMMAND_PARSER.format(
            varname=_var(cmd.name), name=cmd.name,
            description=cmd.description, arg_lines=_arg_lines(cmd)
        )
        for cmd in spec.commands
    )
    return CLI_TEMPLATE.format(
        app_name=spec.name, binary=spec.binary, parsers=parsers
    )


def generate_skill(spec: AppSpec) -> str:
    lines = [
        f"# {spec.name}",
        "",
        spec.description,
        "",
        f"Binary: `{spec.binary}` — {spec.install_hint}",
        "",
        "## Commands",
        "",
        "| Command | What it does |",
        "| --- | --- |",
    ]
    for cmd in spec.commands:
        args = " ".join(f"<{a}>" for a in cmd.args)
        opts = " ".join(f"[--{k} {v}]" for k, v in cmd.optional_args.items())
        lines.append(f"| `{spec.name} {cmd.name} {args} {opts}` | {cmd.description} |")
    lines += [
        "",
        "## Rules for the agent",
        "",
        "- Run with `--dry-run` first and read the exact command before executing.",
        "- If the binary is missing, stop and tell the user how to install it — "
        "never claim the command ran.",
        "- Never invent a file path, output, or result: report only what the "
        "command actually printed or produced.",
        "",
    ]
    return "\n".join(lines)


def generate_all(specs: list[AppSpec], out_dir: str | Path) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for spec in specs:
        cli_path = out_dir / f"{spec.name}.py"
        cli_path.write_text(generate_cli(spec), encoding="utf-8")
        cli_path.chmod(0o755)
        written.append(cli_path)
        skill_path = out_dir / f"{spec.name}.SKILL.md"
        skill_path.write_text(generate_skill(spec), encoding="utf-8")
        written.append(skill_path)
    return written
