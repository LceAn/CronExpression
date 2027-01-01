# CronExpression

> Build and preview five- or six-field schedules in Tkinter or the terminal.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![test](https://github.com/LceAn/CronExpression/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/CronExpression/actions/workflows/test.yml)

English · [简体中文](README.zh-CN.md)

CronExpression is a small desktop tool that generates cron expressions in the six-field format `second minute hour day month weekday`. It is aimed at schedulers that support a seconds field, such as the QingLong (青龙面板) panel. A standard Linux crontab uses five fields, so check the target scheduler's format before using a generated expression. The project keeps a thin Tkinter interface apart from a dependency-free core module that can be reused or tested on its own.

Choose a schedule in the GUI or run `python cron_core.py --preset weekdays` to print `0 0 9 * * 1-5`. Other presets are `minute`, `hourly` and `daily`. To validate a custom schedule, run `python cron_core.py 0 30 8 "*" "*" 1-5`. Fields accept lists (`0,30`), ascending ranges (`9-17`) and steps (`*/15` or `9-17/2`).

## Check the next runs

Select Linux crontab to omit seconds, or try `python cron_core.py --standard --next 3 --after 2026-12-31T23:00 --preset weekdays`. The first result is `2027-01-01 09:00:00`. Omit `--after` for the current local time. Preview 1–100 results, strictly after the reference. For a single schedule with no `--next` the command prints just the expression.

`build_cron(fields, standard=True)` accepts five fields. `next_runs(expression, after, count=3)` detects either format. Sunday is 0 or 7. A restricted day of month or weekday can match when both are specified. A leading wildcard makes both filters apply. The preview uses local calendar times without daylight-saving adjustments or scheduler-specific rules.

## Compare two schedules

Open the comparison window to copy the current expression into two editable fields. It initially covers the next seven days. The generator stays unchanged. The CLI accepts schedules of different widths.

```bash
python cron_core.py --expression "*/15 * * * *" --compare "0 */20 * * * *" --after 2027-01-01T09:00 --until 2027-01-01T10:00
```

The interval excludes 09:00 and includes 10:00. Four triggers become three. The schedules share 10:00, add 09:20 and 09:40, and lose 09:15, 09:30 and 09:45. Counts are exact. `--samples` sets how many examples to show per group (1–20, default 3). Compare up to 366 days at once. The comparison covers trigger times only. Running jobs may still overlap.

Use `--json` for totals (`before` and `afterChange`) and samples. `--expression` detects five or six fields automatically. Use `--next 3` and `--after` without a comparison to find rare future matches. Times are local wall times without offsets or daylight saving adjustments.

## Optional skill and MCP

See the [schedule review skill](skills/cron-review/SKILL.md) for example queries and [AGENTS.md](AGENTS.md) for contribution notes. The SDK is optional.

```bash
python -m pip install -r requirements-mcp.txt
python cron_mcp.py
```

Run the isolated Python interpreter over stdio with the absolute path to `cron_mcp.py`. Read `cron://presets` for four examples in both formats. `cron_preview` requires an expression and a reference time. `cron_compare` takes two expressions and a window. Both are read-only. They do not access system schedules or execute jobs.

## Features

- Six dropdowns in the order second, minute, hour, day of month, month, day of week; each accepts `*` or a value in its valid range.
- Live preview: the expression is rebuilt as soon as any field changes.
- Reset button restores every field to `*`; Copy button puts the expression on the clipboard using Tkinter only, with no third-party clipboard library.
- `cron_core.py` validates the field count, bounds, wildcard and weekday ranges.
- The desktop and CLI use the standard library. Only the desktop needs Tkinter.
- GUI and core logic live in separate modules, so expressions can be generated without opening a window.

## Quick Start

Requires Python 3.10 or newer with Tkinter, which ships with most desktop Python installations. There is nothing else to install.

```bash
python CronExpression_GUI.py
```

Run the command from the repository root, because the script imports `cron_core` from the same directory.

## Usage

### Fields

| # | GUI label | Field | Allowed values |
| - | --------- | ----- | -------------- |
| 1 | 秒 | Second | `*` or 0–59 |
| 2 | 分钟 | Minute | `*` or 0–59 |
| 3 | 小时 | Hour | `*` or 0–23 |
| 4 | 日期 | Day of month | `*` or 1–31 |
| 5 | 月份 | Month | `*` or 1–12 |
| 6 | 星期 | Day of week | `*`, 0–7 or `1-5` |

The interface labels and status messages are in Simplified Chinese. The buttons are 重置 (reset) and 复制 (copy).

### Using the core module directly

```python
from cron_core import build_cron

build_cron(["*"] * 6)                        # "* * * * * *"
build_cron(["0", "30", "8", "1", "6", "1"])  # "0 30 8 1 6 1"
```

`build_cron` accepts six values by default or five with `standard=True` and returns the space-joined expression. An invalid field count or value raises `ValueError`.

## Project Structure

```text
CronExpression_GUI.py    Tkinter interface: dropdowns, reset, copy, status
cron_core.py             build_cron() and field range validation
tests/
  test_cron_core.py      unittest suite for the core module
.github/workflows/
  test.yml               CI: runs the unit tests on Python 3.12
CHANGELOG.md             Change history
ROADMAP.md               Planned updates
LICENSE                  MIT license
```

## Testing

```bash
python -m unittest discover -s tests -v
```

GitHub Actions (`.github/workflows/test.yml`) runs the same command on Python 3.12 for every push and pull request. Tests cover both formats, calendar boundaries, CLI previews, field syntax and invalid input.

## Documentation

- [CHANGELOG.md](CHANGELOG.md) — change history
- [ROADMAP.md](ROADMAP.md) — planned updates

## License

MIT — see [LICENSE](LICENSE).
