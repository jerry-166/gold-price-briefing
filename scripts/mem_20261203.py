# -*- coding: utf-8 -*-
"""写入 12-03 的自动化记忆与工作区日志。"""
import io, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTO = os.path.join(BASE, ".workbuddy", "memory", "automations",
                    "automation-1784188098041", "memory.md")
DAILY = os.path.join(BASE, ".workbuddy", "memory", "2026-12-03.md")

A = """
## 2026-12-03（周四）早报
- 触发 11:50:45、生成 11:56:35，标称 09:00 → 延迟约 176 分钟（观察期第 4 高位）。交易日单向急涨：09:00 约 3662，窗口内低 3637.66、高 3678.60 全在延迟段内 → 危害 2 档；<360 不标「延迟交付」，邮件头写真实生成时点。
- 行情：伦敦金 3671.52（+0.30%，昨收 3660.58、今开 3662.25、高 3678.60、低 3637.66）；AU9999 786.20（+1.60%，基准 773.80、开 779.00、高 788.16、低 776.02）；T+D 786.10（+1.66%）；中间价 6.7052（调升 27bp）；离岸即期 6.6635；COMEX 主力连续 3694.7（+0.41%）、近月 12 月结算 3651.90（+1.43%，对现货贴水约 9 美元、远月升水约 34 美元）；白银 44.74（+3.39%）；WTI 1 月 86.99（+0.67%）、布伦特 2 月 95.33（+0.57%）；DXY 104.84（盘中 104.90，20 个月新高）；10Y 5.076%、2Y 4.864%；金饰周大福 1095（+18）/老凤祥 1093/周生生 1093。hero 791.5。
- 主线：11 月 ADP 私营就业 7.6 万（预期 8 万）、10 月从 8.6 万下修至 6.7 万 → 就业边际转弱 → 昨夜金价自 3576 拉回 3660.58（+1.50%），今晨亚盘续涨；但 12 月加息 25bp 仍被 91.5% 定价、50bp 8.5%，1 月累计 50bp 69.5%，美元 20 个月新高、10Y 5.08% 未松。中信期货定性「震荡修复」。周五非农（预期 9 万、失业率 4.1%）是真裁判。趋势 短 0/中 0/长 1、watch；advice 190 字，买 3630-3650（782-787）与 3580-3600（772-776），卖 3710-3730（800-804），止损 3590（774）。
- 「昨晨快照 vs 真实收盘」第 9 次：12-02 早报 hero 772.2 是 09:20 快照（3580.71），真实收盘 3660.58 → 789.5，虚低 17.3 元/克；chart 12-02 回填 3660.6、event 28 追加回填注。不修正会让读者以为今天涨 2.5%（真实 +0.26%）。
- 图表常规日更：丢 11-03 补 12-03，labels 11-04…12-03，events 整体 −1 后新增 1 条。
- **邮件双通道全挂（BUG-006 第 9 次复发，形态升级）**：connector-status 明示 qq-mail unavailable → 精确名 ToolSearch 回落 agent-mail → request_mcp_connection 返回 skipped → agent-mail SendMessage 返回「Agent 邮箱尚未开通」+ not_bound。**首次拿到明确文案：不是 OAuth 过期，是 Agent Mail 从未开通，故无人值守时段该降级路径永久不可用。** email_sent false、status partial，底稿 mail-2026-12-03-morning_briefing.html（12 556 字符/67 行/maxline 528）。
- **新增 BUG-039（minor/open）**：「二次运算/手算折算」类数字无门禁。①hero 涨跌幅用已取整的 791.5/789.5 算得 0.25%，真值 0.26%（须用未取整乘积），靠自建断言拦下；②正文「差 79.87 美元≈21.5 元/克」手算错乘（真值 17.2），check_briefing 不校验 change、也不解析「≈ X 元/克」，靠人工复算拦下。计数 Open 20／Fixed 19／Total 39，bugs/ 38→39。
- 返工三处：build 脚本第 247 行行尾闭合引号被 Write 吞掉致 SyntaxError（Edit 补回）；advice 237→207→190 字；折算值 21.5→17.2。其余一次通过。
- commit：早报+manifest+脚本 867c19a；日志+buglog 9ec3ba3；脚本归档与空格修正 27d689f（三次 ls-remote 与 rev-parse 一致）。
- buglog：BUG-003/006/013 逐文件追加 + 新增 BUG-039；凭据（index 110 705 字节、SHA-1 5d66d0f1…、header Open 20/Fixed 19/Total 39）写入 logs 的 buglog_verification。
"""

D = """# 2026-12-03

## 12-03 早报（automation:1784188098041）
- 生成 daily/2026-12-03.json（33 541 字符，check 0 error / pairs 9 / advice 190 字），manifest 头部追加，Git 已推（27d689f）。
- 数据源仍走「新浪 hf_XAU + gds_AU9999/gds_AUTD + 东财 push2（GC00Y）+ WebSearch 交叉验证」；neodata 仍不可用（BUG-033）。
- 邮件未送达：qq-mail unavailable、agent-mail not_bound（未开通），底稿落 .workbuddy/outbox/。
- 新增 BUG-039（四舍五入后再运算 / 手算「美元差≈元/克」无门禁）；BUG-006 结论修正为「Agent Mail 未开通，双通道冗余实际不存在」。
"""

for p, txt, tag in [(AUTO, A, "auto"), (DAILY, D, "daily")]:
    with io.open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("written", tag, p, os.path.getsize(p))
