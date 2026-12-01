"""Declarative app specs for mini CLI-Anything.

An AppSpec describes one desktop application in plain data: which binary
drives it, and which commands map to which real invocations of that binary.
No command is invented: every argv template below is the real command line
that application documents (soffice --headless, gimp --batch, obs-cli,
Audacity mod-script-pipe, cvlc). The generator turns a spec into a working
CLI script plus a SKILL.md an AI agent can follow.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CommandSpec:
    """One agent-callable command for an app."""

    name: str
    description: str
    # argv template; {name} placeholders are filled from the call's args.
    argv: list[str]
    # required argument names, in order, for the generated CLI's positional args
    args: list[str] = field(default_factory=list)
    # optional argument names with their defaults
    optional_args: dict[str, str] = field(default_factory=dict)
    # how the command is delivered when argv is not a plain subprocess call
    transport: str = "subprocess"  # or "audacity-pipe"
    # text sent down the pipe, one line per list item (audacity-pipe only)
    pipe_lines: list[str] = field(default_factory=list)

    def render_argv(self, values: dict[str, str]) -> list[str]:
        # Only substitute placeholders we actually know; literal braces
        # (e.g. VLC's --sout '#transcode{vcodec=h264,...}') stay untouched.
        known = set(self.args) | set(self.optional_args)
        merged = {**self.optional_args, **values}
        missing = {a for a in self.args if a not in values}
        if missing:
            raise ValueError(
                f"command '{self.name}' is missing argument(s) {sorted(missing)}"
            )
        pattern = re.compile(r"\{(\w+)\}")

        def sub(part: str) -> str:
            return pattern.sub(
                lambda m: str(merged[m.group(1)]) if m.group(1) in known else m.group(0),
                part,
            )

        return [sub(part) for part in self.argv]

    def render_pipe(self, values: dict[str, str]) -> str:
        known = set(self.args) | set(self.optional_args)
        merged = {**self.optional_args, **values}
        missing = {a for a in self.args if a not in values}
        if missing:
            raise ValueError(
                f"command '{self.name}' is missing argument(s) {sorted(missing)}"
            )
        pattern = re.compile(r"\{(\w+)\}")

        def sub(part: str) -> str:
            return pattern.sub(
                lambda m: str(merged[m.group(1)]) if m.group(1) in known else m.group(0),
                part,
            )

        return "\n".join(sub(line) for line in self.pipe_lines) + "\n"


@dataclass
class AppSpec:
    """One desktop application."""

    name: str
    binary: str
    description: str
    install_hint: str
    commands: list[CommandSpec] = field(default_factory=list)

    def command(self, name: str) -> CommandSpec:
        for cmd in self.commands:
            if cmd.name == name:
                return cmd
        raise KeyError(f"app '{self.name}' has no command '{name}'")

    def validate(self) -> list[str]:
        errors = []
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", self.name):
            errors.append(f"bad app name: {self.name!r}")
        if not self.binary:
            errors.append(f"app {self.name}: no binary")
        if not self.commands:
            errors.append(f"app {self.name}: no commands")
        seen = set()
        for cmd in self.commands:
            if cmd.name in seen:
                errors.append(f"app {self.name}: duplicate command {cmd.name!r}")
            seen.add(cmd.name)
            if not cmd.argv and not cmd.pipe_lines:
                errors.append(f"app {self.name}/{cmd.name}: no argv or pipe lines")
            placeholders = set()
            for part in cmd.argv + cmd.pipe_lines:
                placeholders.update(re.findall(r"\{(\w+)\}", part))
            known = set(cmd.args) | set(cmd.optional_args)
            unknown = placeholders - known
            if unknown:
                errors.append(
                    f"app {self.name}/{cmd.name}: unknown placeholders {sorted(unknown)}"
                )
        return errors


def load_spec(path: str | Path) -> AppSpec:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    commands = [CommandSpec(**c) for c in data.pop("commands")]
    spec = AppSpec(commands=commands, **data)
    errors = spec.validate()
    if errors:
        raise ValueError(f"invalid spec {path}: " + "; ".join(errors))
    return spec


def load_all_specs(directory: str | Path | None = None) -> list[AppSpec]:
    directory = Path(directory or Path(__file__).parent / "apps")
    specs = [load_spec(p) for p in sorted(directory.glob("*.json"))]
    names = [s.name for s in specs]
    if len(names) != len(set(names)):
        raise ValueError(f"duplicate app names in {directory}")
    return specs
