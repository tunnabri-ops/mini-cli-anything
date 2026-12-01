# audacity

Audacity — run audio edits through its mod-script-pipe scripting.

Binary: `audacity` — install Audacity from audacityteam.org, then enable mod-script-pipe in Preferences > Modules and restart Audacity

## Commands

| Command | What it does |
| --- | --- |
| `audacity normalize <output> ` | Normalize the open project to -1 dB peak and export it as MP3. |
| `audacity export-mp3 <output> ` | Export the open project as MP3. |
| `audacity trim-silence <output> ` | Trim leading/trailing silence in the open project, then export as MP3. |

## Rules for the agent

- Run with `--dry-run` first and read the exact command before executing.
- If the binary is missing, stop and tell the user how to install it — never claim the command ran.
- Never invent a file path, output, or result: report only what the command actually printed or produced.
