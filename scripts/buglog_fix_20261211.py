# -*- coding: utf-8 -*-
"""修正 12-11 buglog 条目里的日期写法与 N 占位（复核要求：条目内须含完整日期）。"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUGS = os.path.join(BASE, ".buglog", "bugs")

pairs = [
    ("2026-09-08-briefing-scheduler-missed-days.md",
     "## 12-11（周五）延迟记录", "## 2026-12-11（周五）延迟记录"),
    ("2026-09-26-buglog-hook-misfire.md",
     "## 12-11（周五）：连续第 N 次命中", "## 2026-12-11（周五）：又一期命中（自 9/26 起连续）"),
]
for fn, old, new in pairs:
    p = os.path.join(BUGS, fn)
    s = open(p, encoding="utf-8").read()
    if old in s:
        open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
        print("fixed", fn)
    else:
        print("pattern not found", fn)

for fn in ("2026-09-08-briefing-scheduler-missed-days.md", "2026-09-26-buglog-hook-misfire.md",
           "2026-09-14-inspection-email-connector-down.md"):
    p = os.path.join(BUGS, fn)
    print(fn, "grep 2026-12-11 =", open(p, encoding="utf-8").read().count("2026-12-11"))
