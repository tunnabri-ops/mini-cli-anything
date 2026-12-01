# vlc

VLC — play media headlessly and transcode it with cvlc.

Binary: `cvlc` — sudo apt install vlc (Linux) or download from videolan.org

## Commands

| Command | What it does |
| --- | --- |
| `vlc play <input> ` | Play a file headlessly and exit when it ends. |
| `vlc to-mp4 <input> <output> ` | Transcode a video to MP4 (H.264 + AAC). |
| `vlc extract-audio <input> <output> ` | Extract the audio track of a video as MP3. |

## Rules for the agent

- Run with `--dry-run` first and read the exact command before executing.
- If the binary is missing, stop and tell the user how to install it — never claim the command ran.
- Never invent a file path, output, or result: report only what the command actually printed or produced.
