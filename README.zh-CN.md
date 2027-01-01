# CronExpression

> 在桌面和命令行生成五字段或六字段 Cron 表达式，预览接下来的执行时间。

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![test](https://github.com/LceAn/CronExpression/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/CronExpression/actions/workflows/test.yml)

[English](README.md) · 简体中文

CronExpression 是一个小型桌面工具，按 `秒 分 时 日 月 周` 的六字段格式生成 Cron 表达式，适合青龙面板等支持秒字段的调度器使用。标准 Linux crontab 通常只有五个字段，使用前请先确认目标调度器的格式。项目把 Tkinter 界面与不依赖界面的核心模块分开，核心逻辑可以单独复用和测试。

在界面选择常用时间，或运行 `python cron_core.py --preset weekdays` 输出 `0 0 9 * * 1-5`。其余预设为 `minute`、`hourly` 和 `daily`。用 `python cron_core.py 0 30 8 "*" "*" 1-5` 可校验自定义时间。每个字段都能输入列表（`0,30`）、升序区间（`9-17`）和步长（`*/15` 或 `9-17/2`）。

## 确认执行时间

勾选 Linux crontab 后，界面省略秒字段。命令行可运行 `python cron_core.py --standard --next 3 --after 2026-12-31T23:00 --preset weekdays`，首条结果为 `2027-01-01 09:00:00`。省略 `--after` 时从本地当前时间开始，`--next` 范围为 1 到 100。仅生成单个表达式时，省略 `--next` 只输出表达式。

`next_runs(expression, after, count=3)` 自动识别两种格式。预览只列出晚于参考时间的结果，0 和 7 都表示周日。日、周均限定时匹配任一条件即可，任一字段以 `*` 开头时同时满足两个条件。预览按本地日历时间计算，未模拟夏令时调整或调度器的特殊规则。

## 比较两条计划

点击桌面的「比较两条计划…」，将当前表达式带入独立窗口。默认比较接下来 7 天，原输入保持不变。也可以在命令行直接比较五字段与六字段。

```bash
python cron_core.py --expression "*/15 * * * *" --compare "0 */20 * * * *" --after 2027-01-01T09:00 --until 2027-01-01T10:00
```

不计 09:00，计入 10:00。原计划触发 4 次，新计划 3 次。共同触发时刻为 10:00，新增 09:20 和 09:40，移除 09:15、09:30、09:45。计数完整，`--samples 1` 到 `--samples 20` 控制每组展示的最早几次。区间最长 366 天。计数只比较开始时间，未考虑任务持续时长。

加 `--json` 输出结构化结果，字段 `before` 和 `afterChange` 分别表示新旧切换前后的总次数。用 `--expression` 传入完整表达式时自动判断五或六字段。改用 `--next 3` 和 `--after` 可看下一次触发，不受比较区间限制。所有计算都使用无 UTC 偏移的本地日历时间，未模拟夏令时变化。

## AI 协作与只读 MCP

[项目技能](skills/cron-review/SKILL.md)可以单独使用。[开发指南](AGENTS.md)记录了兼容性和回归要求。仅在使用 MCP 时安装可选依赖。

```bash
python -m pip install -r requirements-mcp.txt
python cron_mcp.py
```

在客户端配置 stdio，命令使用独立环境里的 Python，参数为 `cron_mcp.py` 的绝对路径。`cron://presets` 提供两种格式的四个预设。`cron_preview` 需要表达式和参考时间，`cron_compare` 接收两条计划和起止时刻。两者都只计算时间，不读取系统任务或执行命令。

## 功能特性

- 六个下拉框依次对应秒、分钟、小时、日期、月份、星期，每个字段都可以选择 `*` 或合法范围内的数值。
- 实时预览：任意字段变化后立即重新生成表达式。
- 「重置」把所有字段恢复为 `*`；「复制」只借助 Tkinter 将表达式写入剪贴板，不依赖第三方剪贴板库。
- `cron_core.py` 校验字段数量、取值范围、通配符和星期区间。
- 桌面和命令行使用标准库。只有桌面需要 Tkinter。
- 界面与核心逻辑分属不同模块，不打开窗口也能生成表达式。

## 快速开始

需要 Python 3.10 或更高版本，并带有 Tkinter（大多数桌面版 Python 安装时已自带），无需安装其他依赖。

```bash
python CronExpression_GUI.py
```

请在仓库根目录运行，因为脚本会从同一目录导入 `cron_core`。

## 使用

### 字段说明

| 顺序 | 界面标签 | 字段 | 可选值 |
| ---- | -------- | ---- | ------ |
| 1 | 秒 | 秒 | `*` 或 0–59 |
| 2 | 分钟 | 分钟 | `*` 或 0–59 |
| 3 | 小时 | 小时 | `*` 或 0–23 |
| 4 | 日期 | 日 | `*` 或 1–31 |
| 5 | 月份 | 月 | `*` 或 1–12 |
| 6 | 星期 | 星期 | `*` 或 0–7 或 `1-5` |

界面标签与状态提示为简体中文。「重置」按钮把所有字段恢复为 `*`，「复制」按钮把当前表达式写入剪贴板。

### 直接调用核心模块

```python
from cron_core import build_cron

build_cron(["*"] * 6)                        # "* * * * * *"
build_cron(["0", "30", "8", "1", "6", "1"])  # "0 30 8 1 6 1"
```

`build_cron` 默认接受六个字段，提供 `standard=True` 时接受五个字段，返回以空格连接的表达式；字段数量不对或取值非法时会抛出 `ValueError`。

## 项目结构

```text
CronExpression_GUI.py    Tkinter 界面：下拉框、重置、复制、状态提示
cron_core.py             build_cron() 与字段范围校验
tests/
  test_cron_core.py      核心模块的 unittest 测试
.github/workflows/
  test.yml               CI：在 Python 3.12 上运行单元测试
CHANGELOG.md             更新日志
ROADMAP.md               未来更新计划
LICENSE                  MIT 许可证
```

## 测试

```bash
python -m unittest discover -s tests -v
```

GitHub Actions（`.github/workflows/test.yml`）会在每次 push 和 pull request 时用 Python 3.12 运行同一条命令。测试覆盖通配符输出、具体数值、越界值拒绝以及必须提供六个字段的校验。

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划

## 许可证

MIT，详见 [LICENSE](LICENSE)。
