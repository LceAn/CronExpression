---
name: cron-review
description: Compare, explain or preview numeric five-field or seconds-first six-field cron expressions with CronExpression. Use for Cron 时间核对、执行时间预览、排程重叠、调整前后差异 and calendar edge cases. Suitable for local time calculations only.
---

# 核对 Cron 计划

1. 先确定调度器使用的字段顺序。五字段从分钟开始，秒固定为零。六字段第一列是秒。星期 0 和 7 都代表周日。日和周均不以 `*` 开头时任一匹配即触发，其他情况两者都要匹配。`0 8 1 * 1` 会在每月 1 日或周一的 8 点触发。
2. 给出可复现的本地日期和时间。比较时明确窗口、时区语境与原计划。计算器接受无偏移量的本地时间，只按日历求值。涉及夏令时、命名月份、年份字段或 Quartz 特殊字符时，先标明目标调度器差异，避免默默转换。
3. 用 `cron_preview` 查看前三次，用 `cron_compare` 计算原计划和拟议计划的交集、增量和移除项。接口只读。也可在包含 `cron_core.py` 的项目根目录用标准库执行以下命令。将整条表达式作为一个带引号的参数传入。

```bash
python cron_core.py --expression "0 8 1 * 1" --after 2026-12-31T23:00 --next 2 --json
python cron_core.py --expression "*/15 * * * *" --compare "0 */20 * * * *" --after 2027-01-01T09:00 --until 2027-01-01T10:00 --json
```

4. 报告字段数、起止时刻和计数。上例不含 9 点，含 10 点。原来 4 次，新计划 3 次，共同 1 次，新增 2 次，移除 3 次。验证 `before = shared + removed`，`afterChange = shared + added`。示例只展示每组最早若干次。窗口内没有交集，仅说明这段时间未同时触发。任务持续时间另算。
5. 预览稀疏日期时用下一次触发时间，避免在短窗口无结果时推断永不触发。若要分段，前一段的结束就是下一段的开始。每段最长 366 天。本技能只核对计划，不安装、写入或执行任务。
