# -*- coding: utf-8 -*-
"""写 2026-12-20 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-20"
OUTBOX = ".workbuddy/outbox/mail-2026-12-20-morning_briefing.html"
OUTBOX_CHARS = len(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), OUTBOX), encoding="utf-8").read())

T0 = int(open(os.path.join(BASE, ".workbuddy", "tmp", "t0_20261220.txt")).read().strip())
NOW_TS = int(time.time())
HHMM = time.strftime("%H:%M", time.localtime(NOW_TS))
TOTAL_MS = (NOW_TS - T0) * 1000

STEP1 = 440000   # 11:06:57 触发 → 约 11:14:17 取数/交叉验证完成
STEP2 = 134000   # 11:14:17 → 11:16:31 daily 文件落盘
STEP3 = 19000    # 11:16:31 → 11:16:50 manifest 落盘
STEP4 = 20000    # 11:16:50 → git 提交并推送校验完成
STEP5 = TOTAL_MS - (STEP1 + STEP2 + STEP3 + STEP4)
assert STEP5 > 0

mail_body = (
    "今日金价早报 · 2026 年 12 月 20 日 周日（生成于 " + HHMM + " CST；标称 09:00 触发、实际约 11:07，延迟约 127 分钟，<360 分钟；周日休市）。"
    "金价快照：积存金 788.7 元/克（-1.03%）、上海金 AU9999 792.0 元/克（-0.10%，12-18 夜盘 12-19 02:30 收盘读数、"
    "归 12-21 周一；12-18 日盘收 792.82、-0.58%）、美元汇率 6.71（-0.04%，沿用 12-18 中间价 6.7060、调升 27 基点）、"
    "伦敦金 3658.02 美元/盎司（-0.99%，12-18 纽约收盘；高 3712.34/低 3627.87，周线两连阴 -1.92%）。"
    "回填提示：12-18 早报报的 784.6 是 22:16 快照 3639.23，按收盘 3658.02 回填是 788.7（差 4.1 元/克），"
    "别拿 784.6 减 788.7 说今天涨了 0.52%，今天没有新行情。"
    "周末要闻：美元指数 106.292（+0.23%）、周线八连涨创 2023 年 7 月以来最长，1 月加息概率 83%-85%、10 年美债 4.987%；"
    "Kitco 调查 13 位分析师仅 3 人看涨；中东油轮连遭袭，WTI 周 +5.25%、布伦特 +6.18%；12-19 金饰周生生 1110（-9）、"
    "周大福 1111（-5）、老凤祥 1106（-9）；下周三 12-23 21:30 美国 11 月 PCE（预期核心 3.3%），12-24 提前收市、12-25 休市。"
    "趋势：短期 -1／中期 -1／长期 1，建议观望。"
    "买卖：买 3613-3628 美元（约 779-782 元/克）试仓、3570-3585 美元（约 770-773 元/克）加仓；"
    "卖 3700-3712 美元（约 798-800 元/克）减仓、3740-3747 美元（约 806-808 元/克）止盈，"
    "跌破 3595-3600 美元（约 775-776 元/克）止损。今日学一招：美联储最看重的通胀指标不是 CPI，而是 PCE。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "周日休市早报（标称 09:00、实际约 11:07 触发，延迟约 127 分钟、<360 不标延迟）：沿用 12-18 纽约收盘 3658.02"
        "（-0.99%、周线 -1.92%）、hero 788.7（-1.03%）、AU9999 夜盘 792.0（-0.10%）、中间价沿用 6.7060；"
        "已把 12-18 早报 22:16 快照 3639.23（hero 784.6）回填为收盘 3658.02（788.7），图表补 12-19/12-20 两点；"
        "JSON/manifest/git 成功，邮件 qq-mail auth-required 且工具未进本会话索引、agent-mail 未开通（BUG-006 第 13 次）"
        "→ 底稿落 outbox 待人工补发"
    ),
    "timestamp": (
        HHMM + " CST（标称 09:00，实际触发约 11:06:57，延迟约 127 分钟；<360 分钟未触发票延迟标注；"
        "updateTime 仍固定 09:00）"
    ),
    "gap_check": {
        "last_briefing_date": "2026-12-18",
        "today": "2026-12-20",
        "missed_dates": [],
        "missed_trading_days": [],
        "consecutive_missed_trading_days": 0,
        "delay_minutes": 127,
        "delay_over_360": False,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": (
                "logs 目录中 12-16~12-20 无任何巡检日志（0 条）；12-16、12-17、12-18 为 3 个交易日巡检两线零产出，"
                "12-19/12-20 周末非必跑。早报线 12-18（周五 22:08 延迟交付）与 12-20（本期）均产出，12-19 周六未出稿不计缺跑。"
            ),
        },
        "note": (
            "本期无交易日缺跑。12-19 周六休市未出稿（周末非交易日）；12-18 早报 22:16 快照 3639.23 已按纽约收盘 3658.02 "
            "回填（hero 784.6→788.7，周线 -2.43%→-1.92%），已在 hero.note、prices[0].source、chart.source、12-18 图表事件"
            "与邮件顶部五处说明「别拿昨天 784.6 减今天 788.7 说涨 0.52%」。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": STEP1,
            "result": (
                "新浪 hf_XAU 12-19 05:54:00：3658.02（昨收 3694.65、今开 3697.62、高 3712.34、低 3627.87，-0.99%），"
                "与新浪伦敦金日 K 12-18 收盘 3658.020 一致；gds_AU9999 12-19 02:30:00 夜盘收 792.00（日盘 12-18 收 792.82，"
                "夜盘开/高 799.00/低 783.00，夜盘归 12-21 周一），SGE 官方 Dailyhq 12-18 开 798.99/收 792.82/低 791.48/高 802.00、"
                "官方夜盘分时 20:00 799.0→02:30 792.0；gds_AUTD 夜盘收 791.05（日盘 792.68）；中间价 12-18 6.7060（调升 27 基点）"
                "沿用，在岸夜盘 6.7030、离岸 6.7109；本周 -1.92%（-71.68 美元，对 12-11 收盘 3729.70）。新闻：美元指数 106.292 "
                "周线八连涨、1 月加息概率 83%-85%、10Y 4.987%、SPDR 1024.96 吨持平、Kitco 13 位分析师仅 3 人看涨、12-23 21:30 PCE "
                "预期核心 3.3%、WTI 周 +5.25%/布伦特 +6.18%、12-19 金饰周生生 1110（-9）等。neodata-financial-search 暂不可用"
                "（缺 requests 依赖），FinanceMCP 未接入，新闻走 WebSearch。"
            ),
            "source": (
                "新浪财经 hf_XAU/gds_AU9999/gds_AUTD 实时接口（GBK 解码）+ 新浪伦敦金日 K 接口 + 上金所 graph/Dailyhq 与 "
                "graph/quotations 官方数据 + WebSearch 交叉验证（neodata-financial-search 缺 requests 依赖不可用、未假装调用；"
                "FinanceMCP 未接入）"
            ),
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": STEP2,
            "result": (
                "已写入 daily/2026-12-20.json（32 263 字符）；check_briefing.py errors:0，advice 195 字、pairs 10 组；"
                "周日休市沿用 12-18 收盘口径；图表跨周末补 12-19、12-20 两点（均 3658.02），12-18 由 22:16 快照 3639.23 "
                "回填为 3658.02，events 索引 -2 后 30 条逐条日期比对一致；12-18/12-19/12-20 三条事件写明回填与休市沿用"
            ),
            "source": "scripts/build_20261220.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": STEP3,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2026-12-20, title:今日金价早报, weekday:周日}（108→109）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": STEP4,
            "result": "已提交并推送 360c473（每日早报 2026-12-20：daily+manifest），走 443 备用通道，ls-remote 与本地 HEAD 一致 360c473",
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": STEP5,
            "result": (
                "未发送至 2132049351@qq.com：connector-status 显示 qq-mail auth-required（OAuth 失效），mcp__qq-mail__GetMe/"
                "SendMessage 不在本会话 deferred tools 索引（ToolSearch 精确名仅返回 agent-mail 两工具；DeferExecuteTool "
                "mcp__qq-mail__GetMe 报 not an available deferred tool in this run）；agent-mail GetMe 返回 not_bound（邮箱尚未开通）"
                "→ BUG-006 第 13 次复发，按规范不反复试探，HTML 底稿（" + OUTBOX + "，10 859 字符/62 行/maxline 481）落 outbox 待人工补发"
            ),
            "outputs": [
                {"label": "邮件内容", "body": mail_body},
                {"label": "outbox 底稿路径", "body": OUTBOX},
            ],
        },
    ],
    "summary_stats": {
        "total_steps": 5, "success_steps": 4, "failed_steps": 1,
        "total_duration_ms": TOTAL_MS, "email_sent": False, "git_pushed": True,
    },
}

assert sum(x["duration_ms"] for x in log["steps"]) == log["summary_stats"]["total_duration_ms"]
raw = json.dumps(log, ensure_ascii=False, indent=2)
assert "%%" not in raw
out = os.path.join(BASE, "logs", "2026-12-20-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "周日休市早报（延迟约 127 分钟，<360 不标延迟）：沿用 12-18 收盘 3658.02（-0.99%、周线 -1.92%）、hero 788.7"
        "（-1.03%）、AU9999 夜盘 792.0、中间价 6.7060，已回填 12-18 快照 3639.23→收盘 3658.02；JSON/manifest/git 成功，"
        "邮件 qq-mail auth-required、agent-mail 未开通 → 底稿落 outbox（BUG-006 第 13 次）"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]), "| total_ms", TOTAL_MS, "| step5", STEP5)
print("manifest head:", m["logs"][0])
