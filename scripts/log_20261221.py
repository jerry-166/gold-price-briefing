# -*- coding: utf-8 -*-
"""写 2026-12-21 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-21"
OUTBOX = ".workbuddy/outbox/mail-2026-12-21-morning_briefing.html"
OUTBOX_CHARS = len(open(os.path.join(BASE, OUTBOX), encoding="utf-8").read())

T0 = int(open(os.path.join(BASE, ".workbuddy", "tmp", "t0_20261221.txt")).read().strip())
NOW_TS = int(time.time())
HHMM = time.strftime("%H:%M", time.localtime(NOW_TS))
TOTAL_MS = (NOW_TS - T0) * 1000

STEP1 = 330000   # 11:03 触发 → 约 11:08:30 取数/交叉验证完成
STEP2 = 125000   # 11:08:30 → 11:10:40 daily 落盘 + check + 邮件底稿
STEP3 = 10000    # manifest 落盘
STEP4 = 20000    # git 提交并推送校验（含时间戳修正提交 7a6b5f5）
STEP5 = TOTAL_MS - (STEP1 + STEP2 + STEP3 + STEP4)
assert STEP5 > 0, (TOTAL_MS, STEP1 + STEP2 + STEP3 + STEP4)

mail_body = (
    "今日金价早报 · 2026 年 12 月 21 日 周一（生成于 " + HHMM + " CST；标称 09:00 触发、实际约 11:03，延迟约 123 分钟，<360 分钟）。"
    "金价快照：积存金 786.9 元/克（-0.22%）、上海金 AU9999 788.0 元/克（-0.61%，12-21 日盘 11:06 实时价，基准 12-18 日盘收盘 792.82）、"
    "美元汇率 6.71（+0.03%，中间价 6.7083、调贬 23 基点）、伦敦金 3648.60 美元/盎司（-0.26%，11:05 实时，今开 3660.19、"
    "早盘冲高 3689.74 后倒跌回 3644.81，振幅 1.23%）。"
    "昨夜今晨：美元指数站稳 106.3 附近、上周八连涨创 2023 年 7 月以来最长，CME 1 月加息 25bp 概率 83.8%、3 月累计 50bp 58.1%，"
    "10 年美债 4.98%；胡塞周末袭沙特吉达港、吉赞港与输油泵站，油价涨破 81/88 美元但金价没跟涨（油涨金弱）；"
    "周三 21:30 美国 11 月 PCE（核心预期 3.3%）＋三季度 GDP 终值，12-24 美股提前收市、12-25 休市；12 月 LPR 1 年 3.0%／5 年以上 3.5% 不变。"
    "趋势：短期 -1／中期 -1／长期 1，建议观望。"
    "买卖：买 3613-3628 美元（约 779-782 元/克）试仓、3570-3585 美元（约 770-773 元/克）加仓；"
    "卖 3680-3690 美元（约 794-796 元/克）减仓、3710-3720 美元（约 800-802 元/克）止盈，"
    "跌破 3595-3600 美元（约 775-776 元/克）止损。今日学一招：为什么亚盘冲高总容易回落——黄金一天里三个时段的定价权。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "周一早报（标称 09:00、实际约 11:03 触发，延迟约 123 分钟、<360 不标延迟）：伦敦金早盘冲高 3689.74 后倒跌回 3648.60"
        "（-0.26%）、hero 786.9（-0.22%）、AU9999 788.0（-0.61%）、中间价 6.7083（调贬 23 基点）；图表常规日更丢 11-21 补 12-21；"
        "JSON/manifest/git 成功，邮件 qq-mail auth-required 且工具未进本会话索引、agent-mail 未开通（BUG-006 第 14 次）→ 底稿落 outbox"
    ),
    "timestamp": (
        HHMM + " CST（标称 09:00，实际触发约 11:02:50，延迟约 123 分钟；<360 分钟未触发票延迟标注；updateTime 仍固定 09:00）"
    ),
    "gap_check": {
        "last_briefing_date": "2026-12-20",
        "today": "2026-12-21",
        "missed_dates": [],
        "missed_trading_days": [],
        "consecutive_missed_trading_days": 0,
        "delay_minutes": 123,
        "delay_over_360": False,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": (
                "logs 目录中 12-16 起无任何巡检日志（0 条）；12-16、12-17、12-18 为 3 个交易日巡检两线零产出，12-19/12-20 周末"
                "非必跑；今日 12-21 的 14:00/22:00 巡检尚未到点。早报线 12-18、12-20、12-21 连续三期产出，12-19 周六未出稿不计缺跑。"
            ),
        },
        "note": (
            "本期无缺跑：上一期 12-20（周日）为休市稿，12-21 周一正常开盘，价格全部换为当日实时/当日值，非沿用。"
            "12-18 早报 22:16 快照 3639.23 已在 12-20 那期按收盘 3658.02 回填（hero 784.6→788.7），本期沿用回填后的 3658.02 作昨收基准。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": STEP1,
            "result": (
                "新浪 hf_XAU 11:05:00：3648.60（昨收 3658.02、今开 3660.19、高 3689.74、低 3644.81，-0.26%），与新浪伦敦金日 K "
                "12-21 实时栏（开 3660.19／高 3689.74／低 3644.81）一致；gds_AU9999 11:06:00：788.02（昨收 792.82、今开 799.00、"
                "高 799.00、低 783.00，-0.61%），SGE 官方 quotations 分时（delaystr 2026-12-21 11:02:59、now 11:03、min 783／max 799）"
                "确认日盘 09:00 开 792.00、09:01 高 796.00；gds_AUTD 11:06:01：788.18（昨结 792.68，-0.57%）；中间价 6.7083（较 12-18 "
                "的 6.7060 调贬 23 基点，中新网/中国经济网/新华网三源一致）；在岸即期 6.7052、离岸 6.7104、美元指数 106.34（新浪 DINIW）。"
                "新闻：1 月加息 25bp 概率 83.8%、3 月累计 50bp 58.1%、10Y 4.98%、美元八连涨；胡塞 12-20 晚袭沙特吉达港/吉赞港/输油泵站；"
                "12-23 21:30 PCE（核心预期 3.3%，野村中值 3.4%）＋Q3 GDP 终值 4.3%；机构看金市（中金财富/国投/光大/StoneX/EverBank/道富）；"
                "12 月 LPR 1 年 3.0%／5 年以上 3.5% 不变。neodata-financial-search 暂不可用（缺 requests 依赖），FinanceMCP 未接入，"
                "新闻走 WebSearch。"
            ),
            "source": (
                "新浪财经 hf_XAU/gds_AU9999/gds_AUTD/USDCNY/fx_susdcnh/DINIW 实时接口（GBK 解码）+ 新浪伦敦金日 K 接口 + 上金所 "
                "graph/Dailyhq 与 graph/quotations 官方数据 + WebSearch 交叉验证（neodata-financial-search 缺 requests 依赖不可用、"
                "未假装调用；FinanceMCP 未接入）"
            ),
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": STEP2,
            "result": (
                "已写入 daily/2026-12-21.json（32 747 字符）；check_briefing.py errors:0，advice 199 字、pairs 10 组；周一正常开盘，"
                "三处基准全部换当日值；图表常规日更丢 11-21、补 12-21（3648.6），events 索引 -1 后 30 条逐条日期比对一致；"
                "首稿因汇率差百分点断言写 0.04（实为 0.03）与建议价取整（3690/3649 与正文 3689.7/3648.6 不统一）各修一次"
            ),
            "source": "scripts/build_20261221.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": STEP3,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2026-12-21, title:今日金价早报, weekday:周一}（109→110）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": STEP4,
            "result": (
                "已提交并推送 7314da6（每日早报 2026-12-21：daily+manifest）与 7a6b5f5（生成时间戳改为实测 11:10），走 443 备用通道，"
                "ls-remote 与本地 HEAD 一致 7a6b5f5"
            ),
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": STEP5,
            "result": (
                "未发送至 2132049351@qq.com：connector-status 显示 qq-mail auth-required（OAuth 失效），ToolSearch 精确名"
                "（mcp__qq-mail__GetMe/SendMessage/ListMessages）只返回 agent-mail 三工具，DeferExecuteTool mcp__qq-mail__GetMe "
                "报 not an available deferred tool in this run；agent-mail GetMe 返回 not_bound（邮箱尚未开通）→ BUG-006 第 14 次"
                "复发，按规范不反复试探，HTML 底稿（" + OUTBOX + "，" + f"{OUTBOX_CHARS} 字符/64 行/maxline 478" + "）落 outbox 待人工补发"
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
out = os.path.join(BASE, "logs", "2026-12-21-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "周一早报（延迟约 123 分钟，<360 不标延迟）：伦敦金早盘冲高 3689.74 后倒跌回 3648.60（-0.26%）、hero 786.9（-0.22%）、"
        "AU9999 788.0（-0.61%）、中间价 6.7083（调贬 23 基点）；JSON/manifest/git 成功，邮件 qq-mail auth-required、"
        "agent-mail 未开通 → 底稿落 outbox（BUG-006 第 14 次）"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]), "| total_ms", TOTAL_MS, "| step5", STEP5)
print("manifest head:", m["logs"][0])
