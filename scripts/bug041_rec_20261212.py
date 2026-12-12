# -*- coding: utf-8 -*-
p = ".buglog/bugs/2026-12-10-advice-char-budget.md"
s = open(p, encoding="utf-8").read()
if "2026-12-12 复发" in s:
    print("already"); raise SystemExit
s = s.rstrip() + """

## 2026-12-12 复发（第 2 次）

本期 `build_20261212.py` 首稿 `advice` 214 字，直接触发自写的 `assert 170 <= len(advice) <= 200`
（这次门禁起了作用，没有等到 `check_briefing.py` 报 `advice too long`）。
原因：本期用了 **4 组**配对（买 2 组、卖 2 组），按 `195 − 26N` 自由额度只剩 91 字，
但开头那句「周六休市 + 反弹幅度 + 加息概率 + 定性 + 下周大考」写到了 62 字，超支 24 字。
修法：删掉「这波」「、」与「下周 12-16 补发的两月非农才是裁判」共 24 字，把非农那句挪进
`trend.short`（该字段无字数上限），`advice` 落到 190 字、一次通过。

**结论：`N=4` 时自由额度只有 91 字，开头一句话就必须在 90 字内收住，不能既交代点位背景又交代定性。**
建议把 `assert len(advice) <= 195 - 26*N + 90` 的分档提示直接写进脚本模板注释，
让写之前就知道「4 组配对 = 只有一句话的空间」。
"""
open(p, "w", encoding="utf-8", newline="\n").write(s + "\n")
print("appended", len(s))
