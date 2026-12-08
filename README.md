# Log Analyzer

[راهنمای فارسی](README_FA.md)

Read, edit, and summarize structured text logs. At startup, enter a log path or press Enter to use `app.log` in the current directory. A missing file starts with sample records.

## Quick install on Ubuntu

Use Python 3.8 or newer and `curl`.

```bash
bash -o pipefail -c 'curl -fsSL https://raw.githubusercontent.com/seetaayeesh/log-analyzer/main/install.sh | bash'
```

Run `~/.local/bin/log-analyzer`. Repeat the install command to update. From a local copy, use `python3 main.py` on Linux or macOS and `py main.py` on Windows. The program uses only the Python standard library.

## Log format

```text
2026-12-01 09:05:00 WARNING Disk space is low
2026-12-02 10:00:00 ERROR Database connection failed
```

A line contains a date, a time, one of `ERROR`, `INFO`, `WARNING`, or `DEBUG`, and a message.

| Menu | Action |
| --- | --- |
| `1` | Add a record |
| `2` / `3` | Read the main file, optionally followed by a second file |
| `4` | Edit a record by its physical line number |
| `5` | Count records by level on a date |
| `6` | Find all dates tied for the most errors |
| `7` | Save valid errors to `ERROR.log` in the current directory |
| `0` | Exit |

Malformed lines are reported by line number. Fix them before using option `4`. Option `7` replaces the previous export.

[MIT license](LICENSE)
