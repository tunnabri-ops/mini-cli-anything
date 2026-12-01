"""Run a spec command for real, or show exactly what would run.

The runner is deliberately honest: it never pretends a command succeeded.
If the driving binary is not installed, it fails with a clear error and a
non-zero exit code, naming the binary and how to install it. ``--dry-run``
prints the exact argv (or pipe text) without executing anything.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass

from .spec import AppSpec

AUDACITY_PIPE = "/tmp/audacity_script_pipe"


@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    argv: list[str] | None = None
    pipe_text: str | None = None

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def _binary_missing(spec: AppSpec) -> RunResult:
    return RunResult(
        returncode=127,
        stdout="",
        stderr=(
            f"{spec.binary} is not installed, so '{spec.name}' cannot run here.\n"
            f"Install it first: {spec.install_hint}\n"
        ),
    )


def run_command(
    spec: AppSpec, command_name: str, values: dict[str, str], dry_run: bool = False
) -> RunResult:
    cmd = spec.command(command_name)
    merged = {**cmd.optional_args, **values}

    if cmd.transport == "audacity-pipe":
        pipe_text = cmd.render_pipe(merged)
        if dry_run:
            return RunResult(0, pipe_text, "", pipe_text=pipe_text)
        return _run_audacity_pipe(spec, pipe_text)

    argv = cmd.render_argv(merged)
    if dry_run:
        return RunResult(0, " ".join(argv) + "\n", "", argv=argv)
    if shutil.which(spec.binary) is None:
        return _binary_missing(spec)
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=300)
    return RunResult(proc.returncode, proc.stdout, proc.stderr, argv=argv)


def _run_audacity_pipe(spec: AppSpec, pipe_text: str) -> RunResult:
    """Audacity scripting works through a named pipe, not argv.

    Audacity must be running with mod-script-pipe enabled; it creates
    /tmp/audacity_script_pipe. We write the script lines there and read
    nothing back (Audacity answers on a separate reply pipe).
    """
    import os

    if shutil.which(spec.binary) is None:
        return _binary_missing(spec)
    if not os.path.exists(AUDACITY_PIPE):
        return RunResult(
            returncode=127,
            stdout="",
            stderr=(
                "Audacity is not running with scripting enabled.\n"
                "Start Audacity, enable mod-script-pipe in Preferences > Modules,\n"
                "restart Audacity, then run this command again.\n"
            ),
        )
    try:
        with open(AUDACITY_PIPE, "w", encoding="utf-8") as pipe:
            pipe.write(pipe_text)
    except OSError as exc:
        return RunResult(1, "", f"could not write to Audacity pipe: {exc}\n")
    return RunResult(0, pipe_text, "", pipe_text=pipe_text)
