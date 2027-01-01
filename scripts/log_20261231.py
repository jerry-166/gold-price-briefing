# -*- coding: utf-8 -*-
"""写 2026-12-31 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-31"
OUTBOX = ".workbuddy/outbox/mail-2026-12-31-morning_briefing.html"
OUTBOX_CHARS = len(open(os.path.join(BASE, OUTBOX), encoding="utf-8").read())

T0 = 1798683820   # 10:23:40 触发
T1 = 1798684020   # 10:27:00 取数完成
T2 = 1798684170   # 10:29:30 daily JSON + check 完成
T3 = 1798684185   # 10:29:45 manifest 完成
T4 = 1798684210   # 10:30:10 git 推送完成
NOW_TS = int(time.time())
HHMM = time.strftime("%H:%M", time.localtime(NOW_TS))
TOTAL_MS = (NOW_TS - T0) * 1000
STEP1 = (T1 - T0) * 1000
STEP2 = (T2 - T1) * 1000
STEP3 = (T3 - T2) * 1000
STEP4 = (T4 - T3) * 1000
STEP5 = (NOW_TS - T4) * 1000
assert 1000 < STEP5 < 300000, (TOTAL_MS, STEP5)

mail_body = (
    "今日金价早报 · 2026 年 12 月 31 日 周四（生成于 " + HHMM + " CST；标称 09:00 触发、实际约 10:25，延迟约 85 分钟，<360 分钟）。"
    "跨期补跑：上一期早报停在 12-23，12-24、12-25、12-28、12-29、12-30 五期缺跑（周末非必跑），本期一次补齐；12-23 早报 3601.47"
    "（hero 776.7）是盘中快照，实际收盘 3624.21（+0.69%）、按 6.7081 折算 hero 781.6，别拿 776.7 直接减 761.3，按收盘口径 781.6→761.3"
    "累计 -2.60%。"
    "金价快照：积存金 761.3 元/克（+0.22%）、上海金 AU9999 761.0 元/克（-0.60%，10:25 实时，基准 12-30 日盘收盘 765.53）、"
    "美元汇率 6.70（-0.01%，中间价 6.6988、调升 10 基点）、伦敦金 3534.7 美元/盎司（+0.24%，10:25 实时，今开 3525.78、低 3509.10、高 3536.44）。"
    "昨夜今晨：12-31 03:00 美联储 12 月纪要几乎全体官员认为 2027 年还要加息、两位称必要时可超 25 个基点，CME 1 月加息 25bp 概率 85%、"
    "3 月累计 50bp 62.4%；美元指数 107 近 22 个月高位、10 年美债 5.06%；12-30 现货金最低 3513.57（五周低）、收 3526.40（-0.47%），"
    "今天亚市探 3509 后拉回；12-28 美军空袭古巴、古巴断交，金价反跌 1.16%（避险买盘去了美元）；WTI 2 月 76.36（-3.26%）、"
    "布伦特 87.03（-2.62%）；SPDR 黄金 ETF 12-30 减 1.14 吨至 1034.362 吨；中国 12 月官方制造业 PMI 50.1 重回扩张。"
    "趋势：短期 -1／中期 -1／长期 1，建议观望。"
    "买卖：买 3500-3515 美元（约 754-757 元/克）试仓、3450-3470 美元（约 743-747 元/克）加仓；"
    "卖 3560-3572 美元（约 767-769 元/克）减仓、3595-3610 美元（约 774-777 元/克）止盈，"
    "跌破 3420-3430 美元（约 737-739 元/克）止损。今日学一招：美联储嘴里的中性利率，为什么一上调金价就跌。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "周四收官日早报（标称 09:00、实际约 10:25 触发，延迟约 85 分钟）：跨期补跑，上一期 12-23 后 12-24/25/28/29/30 连续 5 个交易日"
        "缺跑；伦敦金 10:25 报 3534.74（+0.24%）、hero 761.3（+0.22%）、AU9999 761.0（-0.60%）、中间价 6.6988（调升 10 基点）；"
        "12-23 快照 3601.47 已按收盘 3624.21 回填；JSON/manifest/git 成功，邮件 qq-mail auth-required、工具未装载且 agent-mail "
        "not_bound（BUG-006 第 17 次）→ 底稿落 outbox"
    ),
    "timestamp": (
        HHMM + " CST（标称 09:00，实际触发约 10:25，延迟约 85 分钟；<360 分钟未触发延迟标注；updateTime 仍固定 09:00）"
    ),
    "gap_check": {
        "last_briefing_date": "2026-12-23",
        "today": "2026-12-31",
        "missed_dates": ["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27", "2026-12-28", "2026-12-29", "2026-12-30"],
        "missed_trading_days": ["2026-12-24", "2026-12-25", "2026-12-28", "2026-12-29", "2026-12-30"],
        "consecutive_missed_trading_days": 5,
        "delay_minutes": 85,
        "delay_over_360": False,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": (
                "logs 目录中 12-16 起无任何巡检日志（0 条）；12-16、12-17、12-18、12-21、12-22、12-23、12-24、12-25、12-28、12-29、12-30 "
                "已连续 11 个交易日巡检两线零产出（12-26/27 周末非必跑；今日 14:00/22:00 尚未到点）。早报线 12-24 至 12-30 连续 5 个"
                "交易日缺跑，为项目史上最长连续缺跑；BUG-012 升级判据两项均已满足：①巡检连续 ≥5 个交易日零产出；②12-18 恢复产出后"
                " 2 周内（12-24～12-30）早报线再现连续 5 个交易日零产出、巡检线继续为零。调度器故障已从「偶发」升级为「系统性停摆」。"
            ),
        },
        "note": (
            "跨期补跑：上一期 daily 为 12-23，此后 12-24（周四）、12-25（周五，国际圣诞休市但上金所交易）、12-28（周一）、12-29（周二）、"
            "12-30（周三）五个交易日无任何早报产物，12-26/27 周末非必跑。12-23 早报 09:20 的 3601.47（hero 776.7）为盘中快照，实际"
            "纽约收盘 3624.21（+0.69%），按 12-23 中间价 6.7081 折算 hero 应为 781.6；本期已回填图表 12-23 点并重写该日事件，4 处"
            "（hero.note / prices[0].source / chart.source / 邮件顶部）提示「别拿 776.7 直接减 761.3」。图表丢 11-24～12-01 八个点、"
            "补 12-24～12-31 八个点，events 索引整体 -8。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": STEP1,
            "result": (
                "新浪 hf_XAU 10:25:00：3534.74（昨收 3526.40、今开 3525.78、高 3536.44、低 3509.10，+0.24%），与新浪伦敦金日 K 12-30"
                "（收 3526.396）一致；12-23 收 3624.21、12-24 收 3636.758、12-28 收 3594.452、12-29 收 3543.092，12-25 圣诞与 12-26/27"
                "周末无日 K。gds_AU9999 10:25:08：760.97（昨收 765.53、今开 760.10、高 765.00、低 753.60，-0.60%），SGE 官方确认 12-30"
                " 日盘收 765.53（-1.72%，开 773.10／高 776.80／低 760.00，成交 11,572.78 千克），12-24 785.59、12-25 782.25、12-28 775.94、"
                "12-29 778.90；gds_AUTD 10:25:08：760.00（昨结 765.61，-0.73%）。中间价 6.6988（较 12-30 的 6.6998 调升 10 基点，调升=人民币"
                "升值；中国经济网、中国新闻网、中宏网三源一致）；在岸 6.6660、离岸 6.6666、美元指数 107.05（新浪实时）。新闻：美联储"
                " 12 月纪要偏鹰（几乎全体认为 2027 年进一步加息合适、两位称可超 25bp，CME 1 月 85%、3 月累计 50bp 62.4%，10Y 5.06%）；"
                "12-30 金价低 3513.57、收 3526.40（-0.47%）；12-28 美国空袭古巴、古巴断交，金价反跌 1.16%；WTI 2 月 76.36（-3.26%）／"
                "布伦特 87.03（-2.62%），EIA 库存 +496 万桶；SPDR 减 1.14 吨至 1034.362 吨；中国 12 月官方制造业 PMI 50.1。"
                "neodata-financial-search 暂不可用（缺 requests 依赖），FinanceMCP 未接入，新闻走 WebSearch。"
            ),
            "source": (
                "新浪财经 hf_XAU/gds_AU9999/gds_AUTD/fx_susdcny/fx_susdcnh/DINIW 实时接口（GBK 解码）+ 新浪伦敦金日 K 接口 + 上金所 "
                "官方每日行情 + WebSearch 交叉验证（neodata-financial-search 缺 requests 依赖不可用、未假装调用；FinanceMCP 未接入）"
            ),
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": STEP2,
            "result": (
                "已写入 daily/2026-12-31.json（30 552 字符）；check_briefing.py errors:0，advice 189 字、pairs 10 组；跨期补跑：上一期 12-23"
                "（含 12-24/25/28/29/30 五交易日缺口），图表丢 11-24～12-01 八点、补 12-24～12-31 八点，events -8 后 30 条逐条日期比对一致；"
                "12-23 点 3601.47→3624.21 回填，12-25/26/27 沿用 3636.76；首稿修正：①新浪日 K 变量名为小写 _xau；②日 K 12-30 收 3526.396"
                " 与 hf_XAU 昨收 3526.40 差 0.004 放宽容差；③3595 的 ¥ 折算实为 774（首写 773）；④CUM_PP 实为 -0.14（首写 -0.13），文案同步；"
                "⑤D29 振幅 2.41、D28 振幅 1.69（首写 2.44/1.71）"
            ),
            "source": "scripts/build_20261231.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": STEP3,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2026-12-31, title:今日金价早报, weekday:周四}（112→113）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": STEP4,
            "result": "已提交并推送 d5e56e4（每日早报 2026-12-31：daily+manifest+build/manifest 脚本），走 443 备用通道，ls-remote 与本地 HEAD 一致",
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": STEP5,
            "result": (
                "未发送至 2132049351@qq.com：connector-status 显示 qq-mail auth-required（OAuth 失效），ToolSearch 精确名"
                "（mcp__qq-mail__GetMe/SendMessage/ListMessages）未返回 qq-mail 工具（只返回 agent-mail），DeferExecuteTool agent-mail GetMe"
                " 返回 not_bound（邮箱尚未开通）→ BUG-006 第 17 次复发；按规范不反复试探，HTML 底稿（" + OUTBOX + "，" + f"{OUTBOX_CHARS} 字符/66 行/maxline 553" +
                "）落 outbox 待人工补发"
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
out = os.path.join(BASE, "logs", "2026-12-31-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "周四收官日早报（延迟约 85 分钟）：跨期补跑，12-23 后 12-24/25/28/29/30 连续 5 个交易日缺跑；伦敦金 10:25 报 3534.74"
        "（+0.24%）、hero 761.3（+0.22%）、AU9999 761.0（-0.60%）、中间价 6.6988（调升 10 基点）；12-23 快照 3601.47 已按收盘"
        " 3624.21 回填；JSON/manifest/git 成功，邮件 qq-mail auth-required、agent-mail not_bound → 底稿落 outbox（BUG-006 第 17 次）"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]), "| total_ms", TOTAL_MS, "| steps", STEP1, STEP2, STEP3, STEP4, STEP5, "| HHMM", HHMM)
print("manifest head:", m["logs"][0]["date"], m["logs"][0]["status"])
