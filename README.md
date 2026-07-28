# CronExpression

一个使用 Tkinter 编写的六字段 Cron 表达式生成器，字段顺序为：

```text
秒 分 时 日 月 周
```

适合青龙面板等支持秒字段的调度器。标准 Linux crontab 通常只有五个字段，使用前请确认目标调度器的格式。

## 运行

需要 Python 3.10 或更高版本，Tkinter 随大多数桌面版 Python 一起安装。

```bash
python CronExpression_GUI.py
```

应用不再依赖第三方剪贴板库，复制功能直接使用 Tkinter。

## 测试

```bash
python -m unittest discover -s tests -v
```

核心生成和校验逻辑位于 `cron_core.py`，可以不启动图形界面单独测试或复用。
