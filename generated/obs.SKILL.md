# obs

OBS Studio — start/stop recording and streaming via obs-cli.

Binary: `obs-cli` — install OBS Studio, then obs-cli: https://github.com/muesli/obs-cli (and enable the obs-websocket server in OBS)

## Commands

| Command | What it does |
| --- | --- |
| `obs start-recording  ` | Start recording in OBS. |
| `obs stop-recording  ` | Stop recording in OBS. |
| `obs start-stream  ` | Start streaming in OBS. |
| `obs stop-stream  ` | Stop streaming in OBS. |

## Rules for the agent

- Run with `--dry-run` first and read the exact command before executing.
- If the binary is missing, stop and tell the user how to install it — never claim the command ran.
- Never invent a file path, output, or result: report only what the command actually printed or produced.
