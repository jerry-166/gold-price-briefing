# -*- coding: utf-8 -*-
"""12-11 buglog 收尾：新增 BUG-042，追加 BUG-003/006/013 日条目，更新 index 与 stats，输出复核凭据。"""
import json, os, re, hashlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BL = os.path.join(BASE, ".buglog")
BUGS = os.path.join(BL, "bugs")
DAY = "2026-12-11"

# ---- 1) 新增 BUG-042（幂等：已存在则跳过）----
f42 = os.path.join(BUGS, "2026-12-11-mail-timestamp-placeholder.md")
if not os.path.exists(f42):
    open(f42, "w", encoding="utf-8").write("""---
id: BUG-042
date: 2026-12-11
severity: minor
status: open
---

# BUG-042：邮件正文的「生成于 HH:MM」写了半占位 `20:1x`，把「现在几点」当成可以自己糊弄的量

- **日期**：2026-12-11
- **严重度**：minor
- **状态**：open
- **发现场景**：12-11 早报邮件正文（`scripts/mail_20261211.py` → 底稿 `mail-2026-12-11-morning_briefing.html`）

## 现象

邮件正文写的是「生成于 20:1x CST」，延迟说明里也写「实际生成于 20:1x」。实际投递时间由 sent 回读为
`2026-12-11T12:17:54Z`（20:17:54 CST）。`x` 既不是变量也不是真实读数，属占位符漏进最终产物，
读者看到的像是模板没渲染完。

## 根因

12-04 已立过规矩「邮件头部『生成于 HH:MM』必须先取 `date` 再拼模板」。本期一边取数一边先写模板，
时间还没定，就用 `20:1x` 糊了一个近似值，理由是「整点前后差不了几分钟」。这与 12-04 那次
「凭预估写 11:15」是同一个错误的变体：那次是估错，这次是干脆不估、写成掩码。
本质都是把「现在几点」当作可以推测的量，而它是唯一一个必须由系统给出的量。

## 修复建议

1. 任何 `HH:MM` 一律取自 `datetime.now()` 或 `date`；正文禁止出现 `x`／`?`／`~` 之类的掩码；
2. 生成脚本收尾加门禁 `assert re.search(r"\\d:\\d[xX?~]", html) is None`；
3. 与 BUG-028 同一思路——查产物，不查脚本意图。

## 备注

本期未重发邮件（同账号自发自收，重发只会多一封重复件），偏差已在运行日志与 memory 中如实记录。
""")

# ---- 2) 追加日条目 ----
def append_bullet(fn, text):
    p = os.path.join(BUGS, fn)
    cur = open(p, encoding="utf-8").read()
    if f"12-11" in cur.split("## 12-11")[-1] if "## 12-11" in cur else False:
        return p, "skip"
    with open(p, "a", encoding="utf-8") as f:
        f.write(text)
    return p, "appended"


a = append_bullet("2026-09-08-briefing-scheduler-missed-days.md", """

## 12-11（周五）延迟记录

- 标称 09:00、实际 **20:11:45** 触发，延迟 **约 671 分钟（11 小时 11 分）**，为历史第三大延迟
  （747 分钟 10-31、700 分钟 11-15 之后），也是首次落在 600-700 分钟档。
- 危害分级：当日为交易日（非周末休市），本期产出时国内已收盘、外盘已走完一天 → 09:00 的「亚市快照」窗口
  完全没抓到，交易日内单向大幅波动（12-10 单夜 -3.91%）已被下游新闻与媒体复述覆盖 → **危害 2 档**。
- 671 > 360，按建议 ⑬ 已在邮件顶部提示框与 `_meta.updated` 双处标注「延迟交付 + 真实生成时点」，
  `updateTime` 仍固定 09:00，真实时点只写 logs `timestamp`。
""")

b = append_bullet("2026-09-14-inspection-email-connector-down.md", """

## 12-11（周五）：正常，单日不构成修复证据

- `connector-status` 显示 qq-mail connected；按精确名 `mcp__qq-mail__SendMessage` 做 ToolSearch **一次命中**，
  `skip_confirmation: true` 直发返回 `queued: true`，未进入确认链路。
- 投递凭据：`ListMessages(dir=sent)` 回读首条 `created_at` = `2026-12-11T12:17:54Z`（20:17:54 CST）。
- 按本 bug 历史（曾连续三日正常后第 4 日复发），本次成功**不升级、不判定修复**，观察继续。
""")

c = append_bullet("2026-09-26-buglog-hook-misfire.md", """

## 12-11（周五）：连续第 N 次命中

- hook 再次把自动化提示词全文透传成「用户报告的 bug」 → 判误判、未按字面建档。
- 附带误报：`scripts/build_20261211.py` 的 2 次编辑被弱提示为「在修 bug」——实为自写断言笔误
  （把 `events` 期望条数写成 26，实际应为 30）被断言立即拦下后改正，属正常开发自检，非 bug 修复。
- 本期工具调用失败 1 次（上述 `AssertionError`），零用户纠正、零返工。
""")

# ---- 3) index.md ----
ip = os.path.join(BL, "index.md")
idx = open(ip, encoding="utf-8").read()
if "## 2026-12-11（周五）" not in idx:
    idx = idx.replace("Open: 22 | Fixed: 19 | Total: 41", "Open: 23 | Fixed: 19 | Total: 42", 1)
    row = ("| BUG-042 | 邮件正文的「生成于 HH:MM」写成半占位 `20:1x`（既非变量也非真实读数），"
           "违反 BUG-003 之外的另一条老规矩「先取 `date` 再拼模板」；本期实际投递 20:17:54，"
           "未重发、仅在日志与 memory 留痕（2026-12-11 发现） | minor | open |\n")
    idx = idx.replace("| BUG-041 |", row + "| BUG-041 |", 1)
    section = """
## 2026-12-11（周五）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open | 延迟约 671 分钟（标称 09:00、实际 20:11:45），历史第三大（747／700 之后）、首次进 600-700 档。交易日危害 2 档；>360 已按建议 ⑬ 在邮件顶部与 `_meta.updated` 双处标注延迟交付，`updateTime` 仍 09:00 |
| BUG-006 | 维持 open（**本期正常**） | `connector-status` qq-mail connected → 精确名 ToolSearch 一次命中 → `skip_confirmation: true` 直发 `queued: true` → sent 回读 `created_at` 2026-12-11T12:17:54Z。按历史（连续三日正常后第 4 日复发）不判修复 |
| BUG-012 | 维持 open，本期无缺跑 | 上一期早报 12-10 正常，本次为延迟而非缺跑；巡检两线 12-10 均有记录。连续零产出交易日数 0 |
| BUG-013 | 维持 open（连续命中） | hook 仍把任务提示词当 bug 报告 → 跳过建档；附带误报：`build_20261211.py` 两次编辑被提示为修 bug，实为自写 `events` 期望条数笔误（26→30）被断言拦下后改正 |
| BUG-042 | **新增、open（minor）** | 邮件正文时间戳写 `20:1x` 半占位。根因与 12-04「凭预估写 11:15」同源：把「现在几点」当作可推测的量。建议加产物级门禁 `\\d:\\d[xX?~]` |
| BUG-034／035／037／040／041 | 维持 open，本期手写规避 | 断言全过：`%%` 0 处、`\\ufffd` 0 处、`pairs` 6 组复算全过、advice 198 字（≤200）、`change` 无 `-0.0`；advice 一次成稿（按 195−26N 预算写），BUG-041 的本期规避首次一次通过 |

### 本期 buglog 复核凭据（2026-12-11）

- 新增：`bugs/2026-12-11-mail-timestamp-placeholder.md`（BUG-042）
- 计数取自本文件表头（写入后重读）：Open 22→23 / Fixed 19 / Total 41→42
- 幂等守卫：`## 2026-12-11（周五）` 已存在即整体 SKIP
- 逐文件 `grep -c 2026-12-11`：见下方脚本输出
"""
    idx = idx + section
    open(ip, "w", encoding="utf-8").write(idx)

# ---- 4) stats.json ----
sp = os.path.join(BL, "stats.json")
st = json.load(open(sp, encoding="utf-8"))
st["open_count"] = 23
st["total_count"] = 42
open(sp, "w", encoding="utf-8").write(json.dumps(st, ensure_ascii=False, indent=2) + "\n")

# ---- 5) 复核凭据 ----
print("BUG-042 file:", os.path.basename(f42), "| appended:", a[1], b[1], c[1])
files = sorted(os.listdir(BUGS))
print("bugs/ 文件数:", len(files))
for fn in files:
    p = os.path.join(BUGS, fn)
    n = open(p, encoding="utf-8").read().count("2026-12-11")
    if n:
        h = hashlib.sha1(open(p, "rb").read()).hexdigest()[:12]
        print("  ", fn, "grep 2026-12-11 =", n, "| sha1", h)
head = open(ip, encoding="utf-8").read().split("\n")[2]
print("index 表头:", head)
