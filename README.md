# mini CLI-Anything

**Make any desktop app agent-native — a small framework that turns a desktop
application into a CLI plus a SKILL.md an AI agent can follow.**

Inspired by [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything)
(66k stars, 70+ apps) — this is a *mini* version: the same idea, five real
apps, one framework, stdlib-only Python, no dependencies to install.

## How it works

1. Each app is a plain JSON spec: which binary drives it, and which commands
   map to which **real invocations** of that binary.
2. `cli-anything generate <app>` writes a working CLI script and a SKILL.md
   from the spec.
3. `cli-anything run <app> <command> ...` runs it — or `--dry-run` first to
   see the exact command that will execute.

## The five apps

| App | Binary | Commands |
| --- | --- | --- |
| LibreOffice | `soffice` | `convert`, `to-pdf` |
| GIMP | `gimp` | `resize`, `convert-format` |
| OBS Studio | `obs-cli` | `start-recording`, `stop-recording`, `start-stream`, `stop-stream` |
| Audacity | `audacity` | `normalize`, `export-mp3`, `trim-silence` |
| VLC | `cvlc` | `play`, `to-mp4`, `extract-audio` |

## Quick start

```bash
python3 -m cli_anything.cli list
python3 -m cli_anything.cli generate --all
./generated/libreoffice.py --dry-run convert report.docx
python3 -m cli_anything.cli run libreoffice convert report.docx --outdir out --format pdf
```

## Honest scope

- **Verified live here:** LibreOffice — `convert` really produced a PDF
  (see `examples/sample.pdf`, made from `examples/sample.txt`).
- **Dry-run verified:** GIMP, OBS, Audacity, VLC — their exact command lines
  are asserted in the tests, but the apps themselves were not installed in
  this environment, so they were not executed live.
- **Never fakes success:** if the driving binary is missing, the command
  fails with exit code 127 and tells you how to install it. Audacity needs
  to be running with `mod-script-pipe` enabled; if it is not, you get a
  clear error, not a silent pass.

## Add your own app

Copy `cli_anything/apps/vlc.json`, change the binary and commands, and run
`cli-anything generate <name>`. No Python needed — the spec is just data.

## Tests

```bash
python3 -m unittest discover -s tests   # 12 tests, stdlib only
```

## License

MIT. Inspired by CLI-Anything (Apache 2.0); no code was copied from it.
