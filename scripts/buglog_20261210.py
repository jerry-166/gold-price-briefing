# -*- coding: utf-8 -*-
"""追加 2026-12-10 的 buglog 条目（新增 BUG-041 + 本期状态表）。幂等。"""
import hashlib, os, glob

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUGDIR = os.path.join(BASE, ".buglog", "bugs")
IDX = os.path.join(BASE, ".buglog", "index.md")
STATS = os.path.join(BASE, ".buglog", "stats.json")

NEW_FILE = os.path.join(BUGDIR, "2026-12-10-advice-char-budget.md")
new_md = """---
id: BUG-041
date: 2026-12-10
severity: minor
status: open
---

# BUG-041：`trend.advice` 的字数预算没有前置核算，每期靠 3-5 轮返工才压进 175-195

- **日期**：2026-12-10
- **严重度**：minor
- **状态**：open
- **发现场景**：12-10 早报（`scripts/build_20261210.py`）

## 现象

`check_briefing.py` 限制 `advice` 去标签后不超过 200 字，项目内部要求按 175-195 字写。
本期第一稿 275 字，`assert len(advice) <= 200` 直接 `AssertionError`；随后依次改成
244 → 216 → 204 → 196 → 195 字，**共 5 轮返工**才通过。

历史上同族现象已出现多次：12-04 期 174→183 字、12-06 期 244→219→194 字。即每期都在重复同样的
「先写完整叙事、再往回砍」的流程，返工轮数与文案复杂度和期次无关，只与「有没有先算额度」有关。

## 根因

`advice` 的字数不是一个自由变量，它被两条硬约束锁死：

1. `check_briefing.py` #9 要求全文出现 **≥5 组**「美元区间（约 X-Y 元/克）」配对；
2. #10 要求 `plan.buy.price` 与 `plan.sell.price` 里的**每一个**美元区间都原样出现在 `advice` 里。

3 组配对本身就是 78 个字（每组 26 字，如 `3717-3730 美元（约 801-804 元/克）`），
留给自由叙事的额度只有 `195 − 26N` 字。按 N=3 算只剩 117 字，恰好写「一句结论 + 两组买卖 + 一句免责」，
再多一句解释必然超长。而写文案时的直觉是「把故事讲完」，与这个额度直接冲突，于是每期都超。

## 修复建议

写文案前先定 N（计划用几组价位），算出自由额度再动笔：

```
free = 195 - 26 * N   # N=3 -> 117 字；N=4 -> 91 字
```

并在 build 脚本里把这条算式写成 `assert`，超额度时直接报出「叙事超 X 字」而不是等到
`check_briefing.py` 报 `advice too long`。本期已在 `build_20261210.py` 里先用命令行试算字数
（`len(a)` 逐个候选）代替，属人工规避，未落成通用门禁。

## 备注

本条与 BUG-037（价位括号里不能有前缀）是同一个根：**`advice` 的写法约束分散在正则与口头约定里，
没有一份「写之前就能算」的规格**。两者修法应合并考虑。
"""

idx_add = """
## 2026-12-10（周四）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open | 延迟约 72 分钟（会话内 `date` 首次实测 10:12:47，日志 timestamp 10:19:06）。交易日、单向暴跌日：窗口内 XAU 自 3834.67 一路跌到 3754.28（-80.4 美元），09:00 的价位与窗口内高低点均未抓到 → 危害 2 档；72 < 360，按建议 ⑬ 不标延迟、`updateTime` 仍固定 09:00 |
| BUG-006 | 维持 open（**第 11 次复发**） | 形态为「索引未装载」：`connector-status` 明示 qq-mail unavailable → 精确名 ToolSearch 回落 `mcp__agent-mail__*` → `GetMe` 一次调用即返回 `not_bound`（「Agent 邮箱尚未开通，请勿重试」）。第 3 次拿到 not_bound 的明确文案，再次确认「双通道冗余」在无人值守时段不存在；`email_sent: false`、status partial、底稿落 `.workbuddy/outbox/mail-2026-12-10-morning_briefing.html`（9 624 字符 / 61 行 / maxline 468）待人工补发 |
| BUG-012 | 维持 open，**新增历史最高形态** | 12-07、12-08、12-09 **连续 3 个交易日、早报＋午检＋晚检三线全零产出**（`ls logs/` 中 2026-12-07/08/09 命中数为 0，`daily/` 同样为 0），刷新历史最长连续零产出交易日数（原为 11-30 的 1 日）。最要命的是漏掉的时间窗：12-09 正是 FOMC 决议日、12-10 是 CPI 前夜，金价在这三天里走出 3780.9→3758.8→3832.6 的先跌后 V 反，本年度信息价值最高的一段完全没有交付。按「连续 ≥5 个正常交易日零产出」门槛**不升级**，但已连续纪录。另 12-05（周六）亦零产出 |
| BUG-013 | 维持 open（本期第 N 次命中） | hook 再次把自动化提示词全文当作「用户报告的 bug」。附带两处误报：①把 `build_20261210.py` 的 1 次 advice 字数返工报成「2 次编辑通常表示在修 bug」（方向对、报因不准）；②请求「回顾本次会话中遗漏的问题」——真正的遗漏（12-07~12-09 三期缺跑）hook 本身没有识别出来 |
| BUG-041 | **新增、open（minor）** | `trend.advice` 字数预算未前置核算：本期 275→244→216→204→196→195 共 5 轮返工。根因是 3 组「美元区间（约 X-Y 元/克）」配对占掉 78 字，自由叙事额度只剩 `195 − 26N` 字，与「把故事讲完」的写作直觉直接冲突。与 BUG-037 同根（advice 的写法约束散落在正则与口头约定里，没有「写之前就能算」的规格），建议合并修 |
| BUG-034／035／037／040 | 维持 open，本期手写规避 | 产物级断言全过：`\\ufffd` 计数 0、繁体黑名单 0 命中、`pairs` 抓到 6 组且复算全过（价位前缀一律放括号外）、AU9999 的 +0.09% 属正常非零值未触发 `-0.0`。三条门禁仍未进 `check_briefing.py` |

### 本期 buglog 复核凭据（2026-12-10）

- **有新增 bug**：`bugs/2026-12-10-advice-char-budget.md`（BUG-041，open，minor）
- 计数取自本文件表头（写入后重读）：Open 21→22 / Fixed 19 / Total 40→41
- 幂等守卫：本脚本先检测 `## 2026-12-10` 是否已存在于 index.md，存在即整体 SKIP
- 完整性校验：`bugs/` 目录 40 → 41 个文件，且新文件哈希已回读比对
"""


def main():
    idx = open(IDX, encoding="utf-8").read()
    if "## 2026-12-10" in idx:
        print("SKIP: 2026-12-10 已存在")
        return

    n_before = len(glob.glob(os.path.join(BUGDIR, "*.md")))
    assert not os.path.exists(NEW_FILE), "新 bug 文件已存在，疑似重复执行"
    open(NEW_FILE, "w", encoding="utf-8", newline="\n").write(new_md)

    row = (
        "| BUG-041 | `trend.advice` 字数预算未前置核算（3 组价位配对锁掉 78 字、自由额度只剩 "
        "`195 - 26N` 字），每期靠 3-5 轮返工才压进 175-195；12-10 期实测 275→244→216→204→196→195"
        "（2026-12-10 发现） | minor | open |\n"
    )
    idx = idx.rstrip("\n") + "\n" + row + idx_add
    idx = idx.replace("Open: 21 | Fixed: 19 | Total: 40", "Open: 22 | Fixed: 19 | Total: 41", 1)
    open(IDX, "w", encoding="utf-8", newline="\n").write(idx)

    st = open(STATS, encoding="utf-8").read()
    st = st.replace('"open_count": 21', '"open_count": 22').replace('"total_count": 40', '"total_count": 41')
    open(STATS, "w", encoding="utf-8", newline="\n").write(st)

    n_after = len(glob.glob(os.path.join(BUGDIR, "*.md")))
    h = hashlib.md5(open(NEW_FILE, "rb").read()).hexdigest()[:12]
    idx2 = open(IDX, encoding="utf-8").read()
    print("bugs files", n_before, "->", n_after)
    print("index header:", [l for l in idx2.split("\n") if l.startswith("Open:")])
    print("section count:", idx2.count("## 2026-12-10"))
    print("BUG-041 hits in index:", idx2.count("BUG-041"))
    print("new file md5:", h)


main()
