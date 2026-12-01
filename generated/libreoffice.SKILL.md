# libreoffice

LibreOffice — convert documents between formats headlessly.

Binary: `soffice` — sudo apt install libreoffice (Linux) or download from libreoffice.org

## Commands

| Command | What it does |
| --- | --- |
| `libreoffice convert <input> [--format pdf] [--outdir .]` | Convert a document to another format (pdf, txt, html, docx). |
| `libreoffice to-pdf <input> [--outdir .]` | Convert a document to PDF in the same folder. |

## Rules for the agent

- Run with `--dry-run` first and read the exact command before executing.
- If the binary is missing, stop and tell the user how to install it — never claim the command ran.
- Never invent a file path, output, or result: report only what the command actually printed or produced.
