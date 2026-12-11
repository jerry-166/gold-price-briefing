# -*- coding: utf-8 -*-
"""12-11 收尾：写工作区日日志、自动化 memory、MEMORY.md 追加硬约束。"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEM = os.path.join(BASE, ".workbuddy", "memory")
AUTO = os.path.join(MEM, "automations", "automation-1784188098041", "memory.md")

daily = """# 2026-12-11（周五）

## 早报（延迟 671 分钟交付）

- 触发 20:11，标称 09:00 → 延迟约 11 小时 11 分（历史第三大，首进 600-700 档）；已在邮件顶部与 `_meta.updated` 双处标延迟。
- 行情：XAU 3731.40（+1.32%，昨收 3682.70）；12-10 单日 -3.91% 为两月最大跌幅；hero 804.8（+1.38%）；AU9999 日盘 789.99（-2.59%）/夜盘 800.5；中间价 6.7088（调贬 35bp）。
- 主线：核心 CPI 2.9%（整体 -0.1% 被汽油拖累）打掉降息幻想；今日反弹＝油价跌＋美元回落＋空头回补，机构口径一致「修复非反转」。
- 产物：daily/2026-12-11.json、manifest、logs/2026-12-11-morning_briefing.json、logs/manifest；三次提交 147a167 / 92c19f0 / 9ef74b7。
- 邮件：qq-mail 一次命中直发，sent 回读 20:17:54 CST。
- 新增 BUG-042：邮件正文时间戳写成 `20:1x` 半占位；BUG-041 的「先算额度再写 advice」本期首次一次通过（198 字）。
"""
open(os.path.join(MEM, "2026-12-11.md"), "w", encoding="utf-8").write(daily)

auto = """
## 2026-12-11（周五）早报
- 触发 20:11:45，标称 09:00 → 延迟约 671 分钟（11h11m），历史第三大（747/700 之后）、首进 600-700 档；>360 已按建议 ⑬ 在邮件顶部与 `_meta.updated` 标延迟，`updateTime` 仍 09:00。
- 数据：XAU 3731.40（昨收 3682.70＝12-10 NY 收盘，+1.32%，日内高 3740.04／低 3641.46）；12-10 单日 -3.91%（-149.9 美元）为两月最大跌幅；hero 804.8（+1.38%，昨收折算 793.9）；AU9999 日盘收 789.99（-2.59%）／夜盘 800.5；T+D 789.50；中间价 6.7088（调贬 35bp）；离岸 6.6826；美元指数 105.68（一年半新高，回落到 105.00）；白银 12-10 -8.18%。
- 主线：整体 CPI 环比 -0.1% 被汽油拖累、核心同比反升 2.9% → 1 月加息概率 71.2% → 金价砸穿 3700、最低 3681.68；今日反弹是「油价跌＋美元回落＋空头回补」，机构一致称修复非反转（3654 生死线、3755 天花板、3790 趋势线）。
- 趋势 0／0／1、watch；advice 198 字一次成稿（按 195−26N 先算额度，BUG-041 规避首次一次通过）：买 3685-3700（795-798）与 3635-3645（784-786）、卖 3755-3790（810-817）、跌破 3635 止损。
- 图表：丢 11-11 补 12-11，12-10 点回填 3682.7，events −1、30 条且索引连续。
- commit：早报+manifest 147a167；日志 92c19f0；buglog+脚本 9ef74b7（三次 ls-remote 与 rev-parse 一致，走 443 通道）。
- 邮件成功（**BUG-006 本期正常，不构成修复证据**）：精确名 ToolSearch 一次命中、`skip_confirmation` 直发 queued、sent 回读 `2026-12-11T12:17:54Z`；底稿 `mail-2026-12-11-morning_briefing.html`（10 269 字符／62 行／maxline 468）。
- 新 bug **BUG-042**（minor/open）：邮件正文时间戳写 `20:1x` 半占位，未先取 `date`；计数 Open 23／Fixed 19／Total 42。
- 本期踩坑：①`build_20261211.py` 把 `events` 期望条数写成 26（应为 30），断言立即拦下后改正——断言本身写错，不是产物错；②邮件时间戳用掩码回避「现在几点」。
"""
open(AUTO, "a", encoding="utf-8").write(auto)

# MEMORY.md：补两条硬约束
mp = os.path.join(MEM, "MEMORY.md")
s = open(mp, encoding="utf-8").read()
old = "- **邮件头部「生成于 HH:MM」必须先取 `date` 再拼模板**（12/04 教训）：本期凭预估写 11:15，实际投递 11:12:10，偏差 3 分钟。"
new = ("- **邮件头部「生成于 HH:MM」必须先取 `date` 再拼模板**（12/04 教训）：凭预估写 11:15，实际投递 11:12:10，偏差 3 分钟。"
       "**12/11 出现变体（BUG-042）：干脆写成 `20:1x` 掩码回避「现在几点」，产物像模板没渲染完 → 任何 HH:MM 只能取自 `date`/`datetime.now()`，正文禁 `x`/`?`/`~` 掩码，收尾加 `assert re.search(r'\\d:\\d[xX?~]', html) is None`。**")
if old in s:
    s = s.replace(old, new, 1)
    open(mp, "w", encoding="utf-8").write(s)
    print("MEMORY.md updated")
else:
    print("MEMORY.md anchor not found, skipped")

print("daily log + automation memory written")
