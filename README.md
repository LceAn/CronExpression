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

---

## 仓库结构

- `.github/`
- `.gitignore`
- `CronExpression_GUI.py`
- `README.md`
- `cron_core.py`
- `tests/`

<!-- repo-readme-standard:v1 -->
## 仓库维护信息

- 项目类型：产品/工具
- 当前状态：本轮已整理（2026-07-28）
- 可见性：public
- 维护节奏：每月只选 1-2 个小更新
- 相关仓库：无已确认的重复仓库关系；如需合并请先核对功能边界。
- 维护边界：普通文档和代码更新可直接提交；归档、删除、历史重写或强制推送需单独确认。

## 许可

当前仓库未检测到根目录 `LICENSE`；使用或再分发前请先确认来源与许可边界。

---

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划
