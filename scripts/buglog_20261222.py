# -*- coding: utf-8 -*-
"""12-22 早报 buglog 复核：追加观察段（无新增 bug 编号，异常均为 BUG-003/012/006/013 复发）。幂等。"""
import os

p = ".buglog/index.md"
s = open(p, encoding="utf-8").read()
HEAD = "## 2026-12-22（周二）"
if HEAD in s:
    print("SKIP: section exists")
else:
    sec = """

## 2026-12-22（周二）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open（本期正常范围） | 标称 09:00、实际约 10:40:37 触发，延迟约 100 分钟（落在 4-788 区间中段）；<360 不触发「延迟交付」标注；周二正常开盘，延迟对价格方向无影响；`updateTime` 仍固定 09:00，真实时点写 logs `timestamp` |
| BUG-012 | 维持 open；巡检两线仍静默 | 早报线连续四期产出（12-18、12-20、12-21、12-22）；巡检两线自 12-15 后仍无任何日志（12-16/17/18/21 四个交易日零产出，12-19/20 周末非必跑，今日 14:00/22:00 尚未到点）；未达升级判据，继续观察 |
| BUG-006 | 第 15 次复发（auth-required＋索引未装载形态） | connector-status qq-mail auth-required；ToolSearch 精确名（GetMe/SendMessage/ListMessages）只返回 agent-mail 三工具；agent-mail GetMe 返回 not_bound（邮箱尚未开通）。email_sent:false、status partial，底稿 .workbuddy/outbox/mail-2026-12-22-morning_briefing.html（12 551 字符/66 行/maxline 471）待人工补发。不构成修复证据 |
| BUG-013 | 维持 open（连续命中） | hook 仍把整段自动化任务提示词当 bug 报告 → 判误判、未按字面建档；附带误报：build_20261222.py / mail_20261222.py / log_20261222.py 的多次 Edit 属自检返工（AU_OVER 8.9、X21_HERO_GAP 6.5、图表与 events 下标、邮件 3648.6 单位、日志 3613.9 笔误、耗时基准）与正常开发 |
| BUG-037／039／040／041／042／043 | 维持 open，本期通过 | advice 198 字（≤200）、pairs 10 组复算全过、change 无 -0.0、产物无 %% / U+FFFD / ASCII 引号；同一档美元区间以 pair() 统一生成、全字段复用同一变量；折算差（0.1／0.5／1.9 元/克、8.9 美元、29.92 美元＝6.5 元/克、0.03 个百分点）均在 build 脚本内逐条 assert 复算；邮件无 HH:MM 掩码（生成于实测 NOW 10:47） |

### 本期口径记录

- 周二正常开盘：伦敦金 10:43 实时 3613.94（今开 3620.14、高 3629.84、低 3603.77，-0.13%）；AU9999 10:43 实时 781.10（基准 12-21 日盘收 789.58，-1.07%）；中间价 6.7060（调升 23 基点，-0.03%）；hero 779.2（-0.17%，比伦敦金多跌 0.03 个百分点＝人民币升值因素）。
- 12-21 回填：昨日 11:05 快照 3648.60（hero 786.9）按纽约收盘 3618.68（-1.08%）回填，图表 12-21 点改为 3618.68、该日事件按收盘重写；按 12-21 中间价 6.7083 折算 hero 应为 780.5，差 6.5 元/克；hero.note / prices[0].source / chart.source / 邮件顶部四处提示「别拿 786.9 直接减 779.2」。
- 图表：常规日更丢 11-22、补 12-22（3613.94），events 索引 -1 后 30 条且逐条日期比对一致。
- 本期踩坑（无新增 bug 编号，均为脚本编写期一次性失误、已即时修正）：①AU_OVER 首写 9.0（实为 8.9）；②12-21 快照差首写 6.4（实为 6.5）；③图表 values / events 下标断言错位（12-18 应在新 25 而非 26）；④邮件「3648.6 元/克」单位笔误、日志「3613.5」应为 3613.9；⑤log 脚本 STEP 合计大于 TOTAL_MS → 按实际起止（10:40:37）重设分段。

### 本期 buglog 复核凭据（2026-12-22）

- 无新增 bug 编号：邮件 auth-required＋工具未加载 / 巡检线静默 / hook 误判均为 BUG-006、BUG-012、BUG-013 复发；计数维持 Open 24 / Fixed 19 / Total 43
- 幂等守卫：`## 2026-12-22（周二）` 已存在即整体 SKIP
- 逐文件 grep -c 2026-12-22：见脚本输出（BUG-006、BUG-013 两个 bug 文件已同步追加 12-22 条目）
"""
    s = s.rstrip("\n") + sec
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("APPENDED index")

f006 = ".buglog/bugs/2026-09-14-inspection-email-connector-down.md"
if not os.path.exists(f006):
    # 兼容不同命名
    import glob
    cand = glob.glob(".buglog/bugs/*email*.md")
    print("BUG-006 candidates:", cand)
    f006 = cand[0]
t = open(f006, encoding="utf-8").read()
if "## 12-22（周二）" not in t:
    t = t.rstrip("\n") + """

## 12-22（周二）：第 15 次复发（auth-required＋索引未装载形态）

- `connector-status` 显示 qq-mail `auth-required`；ToolSearch 精确名 `mcp__qq-mail__GetMe/SendMessage/ListMessages`
  只返回 agent-mail 三工具；`mcp__agent-mail__GetMe` 返回 `not_bound`（邮箱尚未开通）→ 双通道同时失效。
- `email_sent: false`、status partial，HTML 底稿 `.workbuddy/outbox/mail-2026-12-22-morning_briefing.html`
  （12 551 字符/66 行/maxline 471）落 outbox 待人工补发。
- 不构成修复证据；按规范未在两通道间反复试探（各 1 次即止）。
"""
    open(f006, "w", encoding="utf-8", newline="\n").write(t)
    print("APPENDED 006", f006)

f013 = ".buglog/bugs/2026-09-26-buglog-hook-misfire.md"
t = open(f013, encoding="utf-8").read()
if "## 2026-12-22（周二）" not in t:
    t = t.rstrip("\n") + """

## 2026-12-22（周二）：又一期命中（自 9/26 起连续）

- hook 再次把自动化提示词全文透传成「用户报告的 bug」→ 判误判、未按字面建档。
- 附带误报：`scripts/build_20261222.py`、`scripts/mail_20261222.py`、`scripts/log_20261222.py` 的多次 Edit 被弱提示为
  「在修 bug」——实为自检返工（AU_OVER 8.9、X21_HERO_GAP 6.5、图表/events 下标、邮件单位、日志笔误、耗时分段），属正常开发。
- 本期工具调用失败：1 次（ToolSearch 精确名 qq-mail 返回 agent-mail；agent-mail GetMe not_bound，即 BUG-006 本身）；零用户纠正。
"""
    open(f013, "w", encoding="utf-8", newline="\n").write(t)
    print("APPENDED 013")

for fp in (f006, f013):
    txt = open(fp, encoding="utf-8").read()
    cnt = txt.count("2026-12-22") + txt.count("12-22（周二）")
    print("grep", cnt, fp)
print("index count 2026-12-22:", open(p, encoding="utf-8").read().count("2026-12-22"))
