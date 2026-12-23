# -*- coding: utf-8 -*-
"""12-23 早报 buglog 复核：追加观察段（无新增 bug 编号，异常均为 BUG-003/012/006/013 复发）。幂等。"""
import os

p = ".buglog/index.md"
s = open(p, encoding="utf-8").read()
HEAD = "## 2026-12-23（周三）"
if HEAD in s:
    print("SKIP: section exists")
else:
    sec = """

## 2026-12-23（周三）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open（本期正常范围） | 标称 09:00、实际约 09:20 触发，延迟约 20 分钟（落在 4-788 区间低段）；<360 不触发「延迟交付」标注；周三正常开盘，延迟对价格方向无影响；`updateTime` 仍固定 09:00，真实时点写 logs `timestamp` |
| BUG-012 | 维持 open；巡检两线连续 5 个交易日零产出，已达升级判据第一项 | 早报线连续五期产出（12-18、12-20、12-21、12-22、12-23）；巡检两线自 12-15 后仍无任何日志：12-16/17/18/21/22 共 5 个交易日零产出（12-19/20 周末非必跑，今日 14:00/22:00 尚未到点），已达「连续 ≥5 个正常交易日零产出」第一项；第二项「恢复后 2 周内再现连续 ≥3 日零产出」未发生，继续观察 |
| BUG-006 | 第 16 次复发（auth-required＋索引未装载形态） | connector-status qq-mail auth-required；ToolSearch 精确名（mcp__qq-mail__GetMe/SendMessage/ListMessages）未返回 qq-mail 工具；DeferExecuteTool mcp__qq-mail__GetMe 报 not available；未再试探 agent-mail（前日已 not_bound）。email_sent:false、status partial，底稿 .workbuddy/outbox/mail-2026-12-23-morning_briefing.html（11 961 字符/64 行/maxline 476）待人工补发。不构成修复证据 |
| BUG-013 | 维持 open（连续命中） | hook 仍把整段自动化任务提示词当 bug 报告 → 判误判、未按字面建档；附带误报：build_20261223.py / mail_20261223.py / log_20261223.py 的多次 Edit 属自检返工（在岸汇率字段位、y(3568) 期望值、AU 四舍五入、邮件 trigger 断言、日志文案笔误）与正常开发 |
| BUG-037／039／040／041／042／043 | 维持 open，本期通过 | advice 189 字（≤200）、pairs 10 组复算全过、change 无 -0.0、产物无 %% / U+FFFD / ASCII 引号；同一档美元区间以 pair() 统一生成并全字段复用同一变量；折算差（0.02／0.4／1.8 元/克、8.4 美元、14.62 美元＝3.2 元/克、0.03 个百分点）均在 build 脚本内逐条 assert 复算；邮件无 HH:MM 掩码（生成于实测 NOW 09:25） |

### 本期口径记录

- 周三正常开盘：伦敦金 09:20 实时 3601.47（今开 3603.39、高 3610.06、低 3595.75，+0.06%）；AU9999 09:20 实时 778.55（基准 12-22 日盘收 778.27，+0.04%）；中间价 6.7081（调贬 21 基点，+0.03%）；hero 776.7（+0.09%，比伦敦金多涨 0.03 个百分点＝人民币贬值因素）。
- 12-22 回填：昨日 10:43 快照 3613.94（hero 779.2）按纽约收盘 3599.32（-0.54%，盘中低 3567.83 创三周新低）回填，图表 12-22 点改为 3599.32、该日事件按收盘重写；按 12-22 中间价 6.7060 折算 hero 应为 776.0，差 3.2 元/克；hero.note / prices[0].source / chart.source / 邮件顶部四处提示「别拿 779.2 直接减 776.7」。
- 图表：常规日更丢 11-23、补 12-23（3601.47），events 索引 -1 后 30 条且逐条日期比对一致。
- 本期踩坑（无新增 bug 编号，均为脚本编写期一次性失误、已即时修正）：①新浪 fx_susdcny 字段位变化：qu[1]=6.7065 为昨收参考位、qu[2]=6.7079 才是最新在岸价，首稿误取 qu[1] 致 ON_DISC 断言失败；②y(3568) 期望值手算写 769（实为 770）；③AU9999 778.55 经 float 格式化得 778.5（银行家/二进制截断），改 Decimal ROUND_HALF_UP 得 778.6，并追加提交 6c56bc9 修正已推送 JSON；④mail 脚本把「776.7 在 trigger」当作断言（实际 trigger 只写 3601.5 与 ¥ 区间）。

### 本期 buglog 复核凭据（2026-12-23）

- 无新增 bug 编号：邮件 auth-required＋工具未装载 / 巡检线静默 / hook 误判均为 BUG-006、BUG-012、BUG-013 复发；计数维持 Open 24 / Fixed 19 / Total 43
- 幂等守卫：`## 2026-12-23（周三）` 已存在即整体 SKIP
- 逐文件 grep -c 2026-12-23：见脚本输出（BUG-006、BUG-013 两个 bug 文件已同步追加 12-23 条目）
"""
    s = s.rstrip("\n") + sec
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("APPENDED index")

f006 = ".buglog/bugs/2026-09-14-inspection-email-connector-down.md"
t = open(f006, encoding="utf-8").read()
if "## 12-23（周三）" not in t:
    t = t.rstrip("\n") + """

## 12-23（周三）：第 16 次复发（auth-required＋索引未装载形态）

- `connector-status` 显示 qq-mail `auth-required`；ToolSearch 精确名 `mcp__qq-mail__GetMe/SendMessage/ListMessages`
  未返回 qq-mail 工具；`DeferExecuteTool mcp__qq-mail__GetMe` 报 not available → 未再试探 agent-mail，按规范 1 次即止。
- `email_sent: false`、status partial，HTML 底稿 `.workbuddy/outbox/mail-2026-12-23-morning_briefing.html`
  （11 961 字符/64 行/maxline 476）落 outbox 待人工补发。
- 不构成修复证据。
"""
    open(f006, "w", encoding="utf-8", newline="\n").write(t)
    print("APPENDED 006", f006)

f013 = ".buglog/bugs/2026-09-26-buglog-hook-misfire.md"
t = open(f013, encoding="utf-8").read()
if "## 2026-12-23（周三）" not in t:
    t = t.rstrip("\n") + """

## 2026-12-23（周三）：又一期命中（自 9/26 起连续）

- hook 再次把自动化提示词全文透传成「用户报告的 bug」→ 判误判、未按字面建档。
- 附带误报：`scripts/build_20261223.py`、`scripts/mail_20261223.py`、`scripts/log_20261223.py` 的多次 Edit 被弱提示为
  「在修 bug」——实为自检返工（在岸汇率字段位、y(3568) 期望值、AU 四舍五入、邮件 trigger 断言、日志文案笔误），属正常开发。
- 本期工具调用失败：1 次（ToolSearch 精确名 qq-mail 未返回 + DeferExecuteTool not available，即 BUG-006 本身）；零用户纠正。
"""
    open(f013, "w", encoding="utf-8", newline="\n").write(t)
    print("APPENDED 013")

for fp in (f006, f013):
    txt = open(fp, encoding="utf-8").read()
    cnt = txt.count("2026-12-23") + txt.count("12-23（周三）")
    print("grep", cnt, fp)
print("index count 2026-12-23:", open(p, encoding="utf-8").read().count("2026-12-23"))
