# -*- coding: utf-8 -*-
"""12-21 早报 buglog 复核：追加观察段（无新增 bug 编号，异常均为 BUG-003/012/006/013 复发）。幂等。"""
import os

p = ".buglog/index.md"
s = open(p, encoding="utf-8").read()
HEAD = "## 2026-12-21（周一）"
if HEAD in s:
    print("SKIP: section exists")
else:
    sec = """

## 2026-12-21（周一）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open（本期正常范围） | 标称 09:00、实际触发约 11:02:50，延迟约 123 分钟（落在 4-788 区间中段）；<360 不触发「延迟交付」标注；周一正常开盘，延迟对价格无影响；`updateTime` 仍固定 09:00，真实时点写 logs `timestamp` |
| BUG-012 | 维持 open；巡检两线仍静默 | 早报线连续三期产出（12-18 延迟交付、12-20 休市稿、12-21 本期）；巡检两线自 12-15 后仍无任何日志（12-16/17/18 三个交易日零产出，12-19/20 周末非必跑，今日 14:00/22:00 尚未到点）；未达升级判据，继续观察 |
| BUG-006 | 第 14 次复发（auth-required＋索引未装载形态） | connector-status qq-mail auth-required；ToolSearch 精确名（GetMe/SendMessage/ListMessages）只返回 agent-mail 三工具，DeferExecuteTool mcp__qq-mail__GetMe 返回 not an available deferred tool in this run；agent-mail GetMe 返回 not_bound。email_sent:false、status partial，底稿 .workbuddy/outbox/mail-2026-12-21-morning_briefing.html（11 800 字符/64 行/maxline 478）待人工补发。不构成修复证据 |
| BUG-013 | 维持 open（连续命中） | hook 仍把整段自动化任务提示词当 bug 报告 → 判误判、未按字面建档；附带误报：build_20261221.py / mail_20261221.py 的多次 Edit 属自检返工（QRAW 误按 gbk 解码、HERO_PP 断言 0.04→0.03、建议价取整口径统一、邮件断言改用未取整值）与正常开发 |
| BUG-037／039／040／041／042／043 | 维持 open，本期通过 | advice 199 字（≤200）、pairs 10 组复算全过、change 无 -0.0、产物无 %% / U+FFFD / ASCII 引号；同一档美元区间以 pair() 统一生成、全字段复用同一变量；全部折算差（0.4／0.2／1.1 元/克、5.1／2.17／9.42 美元、0.03 个百分点）在 build 脚本内逐条 assert 复算；邮件无 HH:MM 掩码（生成于实测 NOW 11:11） |

### 本期口径记录

- 周一正常开盘：伦敦金 11:05 实时 3648.60（今开 3660.19、高 3689.74、低 3644.81，-0.26%）；AU9999 11:06 实时 788.02（基准 12-18 日盘收 792.82，-0.61%；12-18 夜盘 792.00 归属今日）；中间价 6.7083（调贬 23 基点，+0.03%）；hero 786.9（-0.22%，比伦敦金少跌 0.03 个百分点＝汇率因素）。
- 图表：常规日更丢 11-21、补 12-21（3648.6），events 索引 -1 后 30 条且逐条日期比对一致。
- 本期踩坑（无新增 bug 编号，均为脚本编写期一次性失误、已即时修正）：①q_20261221.txt 已 iconv 转 utf-8，build 仍按 gbk 读取报 UnicodeDecodeError；②HERO_PP 断言写 0.04（实为 0.03，= 汇率 +0.034%）；③advice/标题/trigger 的取整写法 3690/3649 与正文 3689.7/3648.6 不统一 → 统一为一位小数；④_meta.updated 首写 11:12 晚于实测 11:10 → 重建并追加提交 7a6b5f5 校正。

### 本期 buglog 复核凭据（2026-12-21）

- 无新增 bug 编号：邮件 auth-required＋工具未加载 / 巡检线静默 / hook 误判均为 BUG-006、BUG-012、BUG-013 复发；计数维持 Open 24 / Fixed 19 / Total 43
- 幂等守卫：`## 2026-12-21（周一）` 已存在即整体 SKIP
- 逐文件 grep -c 2026-12-21：见脚本输出（BUG-006、BUG-013 两个 bug 文件已同步追加 12-21 条目，修正 12-20 期只写 index 未写 bugs/ 的脱节）
"""
    s = s.rstrip("\n") + sec
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("APPENDED index")

f006 = ".buglog/bugs/2026-09-14-inspection-email-connector-down.md"
t = open(f006, encoding="utf-8").read()
if "## 12-21（周一）" not in t:
    t = t.rstrip("\n") + """

## 12-21（周一）：第 14 次复发（auth-required＋索引未装载形态）

- `connector-status` 显示 qq-mail `auth-required`；ToolSearch 精确名 `mcp__qq-mail__GetMe/SendMessage/ListMessages`
  只返回 agent-mail 三工具；`DeferExecuteTool mcp__qq-mail__GetMe` 报 `not an available deferred tool in this run`；
  agent-mail `GetMe` 返回 `not_bound`（邮箱尚未开通）→ 双通道同时失效。
- `email_sent: false`、status partial，HTML 底稿 `.workbuddy/outbox/mail-2026-12-21-morning_briefing.html`
  （11 800 字符/64 行/maxline 478）落 outbox 待人工补发。
- 不构成修复证据；按规范未在两通道间反复试探（各 1 次即止）。
"""
    open(f006, "w", encoding="utf-8", newline="\n").write(t)
    print("APPENDED 006")

f013 = ".buglog/bugs/2026-09-26-buglog-hook-misfire.md"
t = open(f013, encoding="utf-8").read()
if "## 2026-12-21（周一）" not in t:
    t = t.rstrip("\n") + """

## 2026-12-21（周一）：又一期命中（自 9/26 起连续）

- hook 再次把自动化提示词全文透传成「用户报告的 bug」→ 判误判、未按字面建档。
- 附带误报：`scripts/build_20261221.py`、`scripts/mail_20261221.py` 的多次 Edit 被弱提示为「在修 bug」——实为自写断言
  与文案口径的一次性修正（gbk 解码、HERO_PP 0.04→0.03、取整口径统一、邮件断言改用未取整值），属正常开发自检。
- 本期工具调用失败：1 次（DeferExecuteTool qq-mail GetMe 不可用，即 BUG-006 本身）；零用户纠正。
"""
    open(f013, "w", encoding="utf-8", newline="\n").write(t)
    print("APPENDED 013")

for fp in (f006, f013):
    cnt = open(fp, encoding="utf-8").read().count("2026-12-21") + open(fp, encoding="utf-8").read().count("12-21（周一）")
    print("grep", cnt, fp)
print("index count 2026-12-21:", open(p, encoding="utf-8").read().count("2026-12-21"))
