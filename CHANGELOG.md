# 更新日志

本文件记录 CronExpression 的重要变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [未发布] - 2026-12-31

### 新增

- 支持标准五字段和带秒的六字段模式、列表、升序范围与步长。界面预览接下来三次执行时间，遇到无效日期会停用复制。命令行可指定起始时间和预览条数。
- 图形界面和命令行共用每分钟、整点、每天 9 点、工作日 9 点四种预设。命令行也可独立校验六个字段。

## [未发布] - 2026-08-30

### 新增
- 新增 `CHANGELOG.md` 与 `ROADMAP.md`。
- README 增加文档索引。

### 说明
- 本次为文档整理，生成器代码与测试未改动。

## 历史概要

- 2026-07-28 `refactor: modernize cron generator and add tests` — 重构生成逻辑并补充单元测试，界面与核心逻辑拆分为 `CronExpression_GUI.py` 与 `cron_core.py`。
- 2026-07-28 `docs: standardize README structure` — 标准化 README 结构。
- 2023-12-11 最早的 Tkinter 图形界面版本。
