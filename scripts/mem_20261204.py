# -*- coding: utf-8 -*-
"""追加 12-04 自动化记忆（避免 bash heredoc 的反引号陷阱）。"""
import os

p = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "memory", "automations", "automation-1784188098041", "memory.md",
)
p = os.path.join(os.path.dirname(p), "..", "..", "automations",
                 "automation-1784188098041", "memory.md")
p = os.path.abspath(os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    ".workbuddy", "memory", "automations", "automation-1784188098041", "memory.md"))
text = """
## 2026-12-04（周五）早报
- 触发 11:06:05，标称 09:00 → 延迟约 132 分钟（观察期第 5 高位）；邮件投递 11:12:10。交易日双向行情（隔夜高 3754.16、日内低 3694.15），两个极值都在延迟窗口内 → 危害 2 档；<360 不标延迟，邮件头写真实生成时点。
- 行情：伦敦金 3702.62（−0.82%，昨收 3733.27、今开 3735.00、高 3754.16、低 3694.15）；AU9999 793.90（+1.01%，基准 786.00＝12-03 日盘收盘，夜盘高 809.99）；T+D 793.39（+1.04%）；中间价 6.7050（调升 2bp，三源一致）；即期 6.6618；DXY 105.04（2025-04 以来新高）、10Y 5.09%、TIPS 2.79%、COMEX 2 月结算 3770.90。hero 798.2，即期口径 793.0（差 5.2 元/克）。
- 主线：12-03 现货金 +2.00%、盘中 3778 创两周新高（ADP 7.6 万转弱＋油价 −3% 催出的抢跑），今晨无新利好接力、获利盘落袋破 3700；压制端更硬（美元 20 个月新高、10Y 5.09%）。今晚 21:30 非农（预期 9-9.2 万、失业率 4.1%）为真裁判，CME 12 月 25bp 91.9%/50bp 8.1%、1 月累计 50bp 72.6%。趋势 短 0/中 0/长 1、watch；advice 183 字，买 3660-3680（789-793）、卖 3760-3780（810-815）、止损 3630（783）。
- 内外盘背离本期 teach：AU9999 昨收是 12-03 日盘 15:30、XAU 昨收是纽约收盘，晚 8 小时，那波 +2% 对国内算今日、对国际算昨日 → 国际 −0.82%、国内 +1.01%，两边都对。
- 「昨晨快照 vs 真实收盘」第 10 次：12-03 hero 791.5 是 11:51 快照 3671.52，真实收盘 3733.27 → 804.8，差 61.75 美元≈13.3 元/克；chart 12-03 回填 3733.3、event 28 加注。build 脚本加 4 条折算差断言，BUG-039 未复发。
- 图表：丢 11-04 补 12-04，labels 11-05…12-04，events 整体 −1 后新增 1 条。
- commit：早报 6ee6b0b；日志+buglog+脚本 f5faaa2（ls-remote 与 rev-parse 一致，工作区 clean）。
- 邮件成功（email_sent:true）：精确名 ToolSearch 一次命中、skip_confirmation 直发一次 queued，sent 回读 11:12:10 CST。底稿 mail-2026-12-04-morning_briefing.html（10 521 字符/65 行/maxline 468）。
- 新增 BUG-040（minor/open）：零涨跌幅符号无门禁。①round(-0.00298,2) 得 -0.0 → JSON 输出 -0.0，前端显示「-0.0%」与「调升 2bp」相反；②邮件模板 arrow(0) 返回「—」但 pct 仍用带正号格式 → 「— +0.00%」。本期手改（daily 写 0.0＋source 注基点；mail 零值分支），check_briefing 未改。计数 Open 21／Fixed 19／Total 40，bugs/ 39→40。
- 返工两处：advice 174→183 字（自设下限 175）；邮件 change=0 显示。另记：邮件头「生成于 11:15」为预估，实际 11:12:10，偏差 3 分钟 → 以后先取 date。
- 本期踩坑：用 bash heredoc 追加本文件时，正文里的反引号触发命令替换，报「unexpected EOF」→ 改用独立 .py 写入。与 MEMORY.md 既有纪律一致。
"""
with open(p, "a", encoding="utf-8", newline="\n") as f:
    f.write(text)
print("appended", len(text), "chars")
