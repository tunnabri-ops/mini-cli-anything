"""mini CLI-Anything."""

from .spec import AppSpec, CommandSpec, load_all_specs, load_spec
from .runner import run_command

__all__ = ["AppSpec", "CommandSpec", "load_spec", "load_all_specs", "run_command"]
__version__ = "0.1.0"
