from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from cron_core import PRESETS, build_cron


FIELD_OPTIONS = {
    "秒": range(60),
    "分钟": range(60),
    "小时": range(24),
    "日期": range(1, 32),
    "月份": range(1, 13),
    "星期": (*range(8), "1-5"),
}


class CronExpressionApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Cron 表达式生成器")
        self.root.resizable(False, False)

        frame = ttk.Frame(root, padding=20)
        frame.grid(sticky="nsew")
        self.values: list[tk.StringVar] = []

        presets = ttk.Frame(frame)
        presets.grid(row=0, columnspan=2, pady=(0, 8))
        for label, key in (("每分钟", "minute"), ("整点", "hourly"),
                           ("每天 9 点", "daily"), ("工作日 9 点", "weekdays")):
            ttk.Button(presets, text=label, command=lambda k=key: self._apply_preset(k)).pack(side="left")

        for row, (label, options) in enumerate(FIELD_OPTIONS.items(), start=1):
            ttk.Label(frame, text=f"{label}:").grid(row=row, column=0, padx=(0, 12), pady=4, sticky="w")
            value = tk.StringVar(value="*")
            value.trace_add("write", self._update_expression)
            self.values.append(value)
            ttk.Combobox(
                frame,
                textvariable=value,
                values=["*", *map(str, options)],
                state="readonly",
                width=10,
            ).grid(row=row, column=1, pady=4)

        ttk.Button(frame, text="重置", command=self._reset).grid(row=7, column=0, pady=(16, 8), sticky="ew")
        ttk.Button(frame, text="复制", command=self._copy).grid(row=7, column=1, pady=(16, 8), sticky="ew")

        self.expression = tk.StringVar(value="* * * * * *")
        ttk.Label(frame, textvariable=self.expression, font=("Arial", 12, "bold")).grid(
            row=8, column=0, columnspan=2, pady=(8, 0)
        )
        self.status = tk.StringVar(value="六字段格式：秒 分 时 日 月 周")
        ttk.Label(frame, textvariable=self.status).grid(row=9, column=0, columnspan=2, pady=(6, 0))

    def _update_expression(self, *_args: object) -> None:
        self.expression.set(build_cron([value.get() for value in self.values]))
        self.status.set("六字段格式：秒 分 时 日 月 周")

    def _apply_preset(self, key: str) -> None:
        for field, value in zip(self.values, PRESETS[key], strict=True):
            field.set(value)
        self.status.set("已套用预设，可继续调整")

    def _reset(self) -> None:
        for value in self.values:
            value.set("*")
        self.status.set("已重置")

    def _copy(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(self.expression.get())
        self.root.update()
        self.status.set("已复制到剪贴板")


def main() -> None:
    root = tk.Tk()
    CronExpressionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
