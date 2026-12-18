# -*- coding: utf-8 -*-
"""写 2026-12-18 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-18"
OUTBOX = ".workbuddy/outbox/mail-2026-12-18-morning_briefing.html"

mail_body = (
    "今日金价早报 · 2026 年 12 月 18 日 周五（生成于 22:19 CST；延迟交付：标称 09:00、实际 22:08 触发，"
    "晚约 13 小时 8 分；12-16、12-17 两个交易日早报缺跑）。"
    "金价快照：积存金 784.6 元/克（-1.54%）、上海金 AU9999 788.4 元/克（-0.56%，22:15 周五夜盘读数、"
    "归 12-21 周一；12-18 日盘收 792.82、-0.58%）、美元汇率 6.71（-0.04%，中间价 6.7060、调升 27 基点）、"
    "伦敦金 3639.2 美元/盎司（-1.50%，22:16 美盘实时，日内高 3712.34/低 3634.35，周线两连阴）。"
    "缺期提示：勿拿 12-15 早报的 796.5 直接减 784.6 说今天跌 1.49%——那是跨 3 个交易日且以盘中快照为起点的"
    "累计；按 12-15 真实收盘折算 798.5 起算三天累计 -1.74%，今天相对昨天 -1.54%。"
    "昨夜今晨：日本央行加息 25bp 到 1.5%（1995 年以来最高、年内第三次），欧洲央行 12-17 加到 2.75%、"
    "英国央行意外维持 4.0%；美国初请 18.1 万创 1969 年以来最低、11 月进口价格 +0.8%，1 月加息概率 85%-87.3%，"
    "美元周线八连涨、10 年美债 4.989% 逼近 5%；伊朗 24 小时袭击至少 8 艘油轮、布伦特 +4% 到 89.66，"
    "油价推高通胀预期反而强化加息逻辑；SPDR 黄金 ETF 12-17 减 3.775 吨到 1024.96 吨；今晚 23:00 密歇根"
    "通胀预期终值、12-23 美国 11 月 PCE。趋势：短期 -1／中期 -1／长期 1，建议观望。"
    "买卖：买 3613-3620 美元（约 779-780 元/克）试仓、3570-3585 美元（约 770-773 元/克）加仓；"
    "卖 3670-3685 美元（约 791-794 元/克）减仓、3700-3712 美元（约 798-800 元/克）止盈，"
    "跌破 3595-3600 美元（约 775-776 元/克）止损。今日学一招：日本加息隔着一个海，为什么也能砸到黄金？"
    "——日元套息交易。网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "延迟交付早报（标称 09:00、实际 22:08 触发，晚约 13 小时 8 分）：12-16、12-17 两个交易日早报缺跑"
        "（巡检两线同期亦零产出）；12-18 伦敦金冲高 3712.34 后跳水至 3639.23（-1.50%）、周线两连阴，"
        "hero 784.6（-1.54%）、AU9999 夜盘 788.4（-0.56%）、中间价 6.7060（调升 27 基点），1 月加息概率 "
        "85%-87.3%；JSON/manifest/git 成功，邮件双通道工具未注册进本会话索引（BUG-006 第 12 次复发）→ 底稿"
        "落 outbox 待人工补发"
    ),
    "timestamp": "22:20 CST（标称 09:00，实际触发 22:08，延迟约 788 分钟；>360 分钟，已按规则在 _meta.updated、"
                 "hero.note、邮件顶部与日志标注「延迟交付」；updateTime 仍固定 09:00）",
    "gap_check": {
        "last_briefing_date": "2026-12-15",
        "today": "2026-12-18",
        "missed_dates": ["2026-12-16", "2026-12-17"],
        "missed_trading_days": ["2026-12-16", "2026-12-17"],
        "consecutive_missed_trading_days": 2,
        "delay_minutes": 788,
        "delay_over_360": True,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": "logs 目录中 12-16、12-17、12-18 无任何巡检日志（0 条），两条巡检线与早报线同期静默 2 个完整交易日；12-18 仅本期末班早报在 22:08 触发。",
        },
        "note": (
            "12-16 周三、12-17 周四为交易日但全天零产出（早报、14:00 午后巡检、22:00 晚间巡检全无记录），"
            "构成连续 2 个交易日缺跑。已在 logs summary、logs/manifest、本 gap_check、邮件顶部、hero.note 与 "
            "prices[0].source 六处提示「勿拿 12-15 早报 796.5 直接减 784.6」，并给出真实基准 798.5 与三天累计 -1.74%。"
            "另：12-16 伦敦金 -1.22%（3703.32→3658.00）、12-17 +1.00%（→3694.65）已按官方收盘补录进图表 events。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": 380000,
            "result": (
                "新浪 hf_XAU 22:16:00：3639.23（昨收 3694.65＝12-17 纽约收盘、今开 3697.62、高 3712.34、"
                "低 3634.35，-1.50%，振幅 2.11%）；gds_AU9999 22:15:49：788.38（日盘收 792.82 为昨收，-0.56%，"
                "夜盘开 799.00/高 799.00/低 785.00，夜盘归 12-21 周一）；gds_AUTD 22:15:55：786.23（昨收 792.68）。"
                "中间价 12-18 6.7060（调升 27 基点，12-17 为 6.7087，中新网/新华网/中国经济网/中新经纬四源一致）；"
                "离岸 6.7118（22:13，-0.02%）。SGE 官方日线：12-15 收 798.46、12-16 收 795.88、12-17 收 797.47、"
                "12-18 收 792.82（开 798.99/高 802.00/低 791.48）；新浪日 K 补全伦敦金 12-15 收 3703.32、12-16 收 "
                "3658.00、12-17 收 3694.65。COMEX 2 月期金 3657.0（-2.08%，前收 3734.6）。新闻：日本央行加息至 "
                "1.5%、欧央行 12-17 加息至 2.75%、英央行维持 4.0%；美初请 18.1 万（1969 年以来最低）、11 月进口"
                "价格 +0.8%；1 月加息概率 85%-87.3%；美元指数 106.17、周线八连涨；10 年美债 4.989%；伊朗袭 8 艘"
                "油轮、布伦特 89.66（+4%）；SPDR 持仓 1024.96 吨（12-17 减 3.775 吨）；12-23 美国 11 月 PCE。"
            ),
            "source": (
                "新浪财经 hf_XAU/gds_AU9999/gds_AUTD 实时接口 + 新浪伦敦金日 K 接口 + 上金所 graph/Dailyhq 官方"
                "历史收盘 + WebSearch 交叉验证（neodata-financial-search 仍因缺 requests 依赖不可用、未假装调用；"
                "FinanceMCP 未接入，新闻走 WebSearch）"
            ),
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": 250000,
            "result": (
                "已写入 daily/2026-12-18.json（32 524 字符）；check_briefing.py errors:0，advice 193 字、pairs 10 组；"
                "图表跨 3 个交易日滚动：丢 11-16/11-17/11-18，补 12-16（3658.0）/12-17（3694.65）/12-18（3639.23），"
                "12-15 由盘中快照 3693.99 回填为收盘 3703.32，events 索引 -3 后 30 条、逐条日期比对一致；"
                "12-16、12-17、12-18 三条事件均写明早报缺跑/延迟交付与驱动因素"
            ),
            "source": "scripts/build_20261218.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": 4000,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2026-12-18, title:今日金价早报, weekday:周五}（107→108，12-16/17 未补占位）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": 45000,
            "result": "已提交并推送 e8beab5（每日早报 2026-12-18：daily+manifest），走 443 备用通道，ls-remote 与本地 HEAD 一致 e8beab5；脚本/日志/buglog 另提交",
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": 110000,
            "result": (
                "未发送至 2132049351@qq.com：QQ Mail 已生成底稿（" + OUTBOX + "，10 866 字符/62 行/maxline 473），"
                "但 mcp__qq-mail__GetMe / SendMessage 不在本会话 deferred tools 索引（DeferExecuteTool 返回 not an "
                "available deferred tool in this run；ToolSearch 精确名与关键词均未返回 qq-mail 工具集），"
                "agent-mail 亦不可用 → 套用 BUG-006「索引未装载」形态，按规范不反复试探，落 outbox 待人工补发"
            ),
            "outputs": [
                {"label": "邮件内容", "body": mail_body},
                {"label": "outbox 底稿路径", "body": OUTBOX},
            ],
        },
    ],
    "summary_stats": {
        "total_steps": 5, "success_steps": 4, "failed_steps": 1,
        "total_duration_ms": 789000, "email_sent": False, "git_pushed": True,
    },
}

assert sum(x["duration_ms"] for x in log["steps"]) == log["summary_stats"]["total_duration_ms"]
raw = json.dumps(log, ensure_ascii=False, indent=2)
assert "%%" not in raw
out = os.path.join(BASE, "logs", "2026-12-18-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "延迟交付早报（标称 09:00、实际 22:08 触发，晚约 13 小时 8 分）：12-16、12-17 两交易日早报缺跑"
        "（巡检两线同期零产出）；12-18 伦敦金冲高 3712 后跳水到 3639.23（-1.50%）、周线两连阴，hero 784.6"
        "（-1.54%）、AU9999 夜盘 788.4（-0.56%）、中间价 6.7060；JSON/manifest/git 成功，邮件双通道未注册、"
        "底稿落 outbox 待补发"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]))
print("manifest head:", m["logs"][0])
