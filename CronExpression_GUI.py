from __future__ import annotations

from datetime import datetime
import tkinter as tk
from tkinter import ttk

from cron_core import PRESETS, build_cron, next_runs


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

        self.standard = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Linux crontab（五字段，省略秒）", variable=self.standard,
                        command=self._update_expression).grid(row=1, columnspan=2, pady=(2, 8))
        self.boxes = []
        for row, (label, options) in enumerate(FIELD_OPTIONS.items(), start=2):
            ttk.Label(frame, text=f"{label}:").grid(row=row, column=0, padx=(0, 12), pady=4, sticky="w")
            value = tk.StringVar(value="*")
            value.trace_add("write", self._update_expression)
            self.values.append(value)
            box = ttk.Combobox(
                frame,
                textvariable=value,
                values=["*", *map(str, options)],
                width=24,
            )
            box.grid(row=row, column=1, pady=4)
            self.boxes.append(box)

        ttk.Label(frame, text="支持 *、1,3、1-5、*/15 等写法").grid(row=8, columnspan=2, pady=6)
        ttk.Button(frame, text="重置", command=self._reset).grid(row=9, column=0, pady=8, sticky="ew")
        self.copy_button = ttk.Button(frame, text="复制", command=self._copy)
        self.copy_button.grid(row=9, column=1, pady=8, sticky="ew")
        self.expression = tk.StringVar()
        self.status = tk.StringVar()
        self.preview = tk.StringVar()
        ttk.Label(frame, textvariable=self.expression, font=("Arial", 12, "bold"), wraplength=360).grid(
            row=10, columnspan=2, pady=6)
        ttk.Label(frame, textvariable=self.status, wraplength=360).grid(row=11, columnspan=2)
        ttk.Button(frame, text="刷新接下来三次执行时间（本地）",
                   command=self._update_expression).grid(row=12, columnspan=2, pady=(14, 4))
        ttk.Label(frame, textvariable=self.preview, justify="center").grid(row=13, columnspan=2)
        self._update_expression()

    def _update_expression(self, *_args: object) -> None:
        standard = self.standard.get()
        self.boxes[0].configure(state="disabled" if standard else "normal")
        try:
            expression = build_cron([v.get() for v in self.values[int(standard):]], standard=standard)
            upcoming = next_runs(expression, datetime.now())
        except ValueError as error:
            self.expression.set("")
            self.preview.set("")
            self.copy_button.configure(state="disabled")
            self.status.set(f"请检查输入 · {error}")
            return
        self.expression.set(expression)
        self.preview.set("\n".join(t.isoformat(" ") for t in upcoming))
        self.copy_button.configure(state="normal")
        self.status.set("五字段：分 时 日 月 周" if standard else "六字段：秒 分 时 日 月 周")

    def _apply_preset(self, key: str) -> None:
        for field, value in zip(self.values, PRESETS[key], strict=True):
            field.set(value)
        self.status.set("已套用预设，可继续调整")

    def _reset(self) -> None:
        for value in self.values:
            value.set("*")
        self.status.set("已重置")

    def _copy(self) -> None:
        if not self.expression.get():
            return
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
