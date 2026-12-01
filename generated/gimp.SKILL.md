# gimp

GIMP — batch-edit images from the command line (Script-Fu).

Binary: `gimp` — sudo apt install gimp (Linux) or download from gimp.org

## Commands

| Command | What it does |
| --- | --- |
| `gimp resize <input> <output> [--width 800]` | Resize an image to a width, keeping aspect ratio, and save it. |
| `gimp convert-format <input> <output> ` | Open an image and save it in another format (by output extension). |

## Rules for the agent

- Run with `--dry-run` first and read the exact command before executing.
- If the binary is missing, stop and tell the user how to install it — never claim the command ran.
- Never invent a file path, output, or result: report only what the command actually printed or produced.
