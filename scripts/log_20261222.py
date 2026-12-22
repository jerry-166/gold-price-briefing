# -*- coding: utf-8 -*-
"""写 2026-12-22 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-22"
OUTBOX = ".workbuddy/outbox/mail-2026-12-22-morning_briefing.html"
OUTBOX_CHARS = len(open(os.path.join(BASE, OUTBOX), encoding="utf-8").read())

T0 = int(open(os.path.join(BASE, ".workbuddy", "tmp", "t0_20261222.txt")).read().strip())
NOW_TS = int(time.time())
HHMM = time.strftime("%H:%M", time.localtime(NOW_TS))
TOTAL_MS = (NOW_TS - T0) * 1000

STEP1 = 190000   # 10:40:37 起取数/交叉验证完成（新浪接口、上金所 Dailyhq、核心新闻 WebSearch）
STEP2 = 150000   # 新闻补充搜索 + 构建 daily JSON + check + 回填 12-21 收盘
STEP3 = 8000    # manifest 落盘
STEP4 = 25000    # git 提交并推送校验
STEP5 = TOTAL_MS - (STEP1 + STEP2 + STEP3 + STEP4)
assert STEP5 > 0, (TOTAL_MS, STEP1 + STEP2 + STEP3 + STEP4)

mail_body = (
    "今日金价早报 · 2026 年 12 月 22 日 周二（生成于 " + HHMM + " CST；标称 09:00 触发、实际约 10:40，延迟约 100 分钟，<360 分钟）。"
    "金价快照：积存金 779.2 元/克（-0.17%）、上海金 AU9999 781.1 元/克（-1.07%，10:43 实时价，基准 12-21 日盘收盘 789.58）、"
    "美元汇率 6.71（-0.03%，中间价 6.7060、调升 23 基点）、伦敦金 3613.9 美元/盎司（-0.13%，10:43 实时，今开 3620.14、"
    "冲高 3629.84 后探 3603.77，振幅 0.72%）。"
    "重要口径：昨天（12-21）早报 11:05 报的 3648.60 美元（hero 786.9）是盘中快照，12-21 实际纽约收盘 3618.68（-1.08%）、"
    "按 12-21 中间价 6.7083 折算 hero 应为 780.5，别拿 786.9 直接减 779.2；图表 12-21 点已按 3618.68 回填。"
    "昨夜今晨：威廉姆斯称通胀驱动已从供给冲击转为需求冲击、哈玛克预计 2027 年还有多次加息，CME 1 月加息 25bp 概率 82.7%-83.8%、"
    "3 月再加约 59%，10 年期美债收益率 +4.70bp 到 5.029%、2 年期 4.860%，美元指数八周连涨后首次收跌 0.14% 报 106.18；"
    "伊朗称两艘油轮在霍尔木兹海峡触雷、油价涨 1%+ 反而强化加息定价（油涨金弱）；周三 21:30 美国 11 月 PCE（核心预期 3.3%，"
    "道明上调到 3.4%）＋三季度 GDP 终值（预期 4.3%）。"
    "趋势：短期 -1／中期 -1／长期 1，建议观望。"
    "买卖：买 3595-3610 美元（约 775-778 元/克）试仓、3550-3570 美元（约 765-770 元/克）加仓；"
    "卖 3655-3672 美元（约 788-792 元/克）减仓、3700-3712 美元（约 798-800 元/克）止盈，"
    "跌破 3535-3545 美元（约 762-764 元/克）止损。今日学一招：美联储最看重的通胀指标——核心 PCE 和 CPI 差在哪。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "周二早报（标称 09:00、实际约 10:40 触发，延迟约 100 分钟、<360 不标延迟）：伦敦金亚市探 3603.77 后回到 3613.94"
        "（-0.13%）、hero 779.2（-0.17%）、AU9999 781.1（-1.07%）、中间价 6.7060（调升 23 基点）；12-21 快照 3648.60 已按"
        "纽约收盘 3618.68 回填；JSON/manifest/git 成功，邮件 qq-mail auth-required 且工具未进本会话索引、agent-mail not_bound"
        "（BUG-006 第 15 次）→ 底稿落 outbox"
    ),
    "timestamp": (
        HHMM + " CST（标称 09:00，实际触发约 10:40:37，延迟约 100 分钟；<360 分钟未触发延迟标注；updateTime 仍固定 09:00）"
    ),
    "gap_check": {
        "last_briefing_date": "2026-12-21",
        "today": "2026-12-22",
        "missed_dates": [],
        "missed_trading_days": [],
        "consecutive_missed_trading_days": 0,
        "delay_minutes": 100,
        "delay_over_360": False,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": (
                "logs 目录中 12-16 起无任何巡检日志（0 条）；12-16、12-17、12-18、12-21 为 4 个交易日巡检两线零产出，"
                "12-19/12-20 周末非必跑；今日 12-22 的 14:00/22:00 巡检尚未到点。早报线 12-18、12-20、12-21、12-22 连续产出，"
                "12-19 周六未出稿不计缺跑。"
            ),
        },
        "note": (
            "本期无缺跑：上一期 12-21（周一）正常产出，今日 12-22 周二正常开盘，价格全部为当日实时/当日值。12-21 早报 11:05 的"
            " 3648.60（hero 786.9）为盘中快照，本期已按纽约收盘 3618.68 回填图表 12-21 点并重写该日事件说明，hero 基准改为 3618.68。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": STEP1,
            "result": (
                "新浪 hf_XAU 10:43:00：3613.94（昨收 3618.68、今开 3620.14、高 3629.84、低 3603.77，-0.13%），与新浪伦敦金日 K "
                "12-21（开 3660.19／高 3689.74／低 3612.01／收 3618.68，-1.08%）及 12-22 实时栏一致；gds_AU9999 10:43:11：781.10"
                "（昨收 789.58、今开 787.49、高 793.00、低 779.00，-1.07%），SGE 官方 Dailyhq 确认 12-21 日盘收 789.58（开 799.00／"
                "高 799.00／低 783.00）；gds_AUTD 10:43:27：780.81（昨结 789.16，-1.06%）；中间价 6.7060（较 12-21 的 6.7083 调升 "
                "23 基点，中新网/中国经济网/中宏网三源一致）；在岸即期 6.7067、离岸 6.7101、美元指数 106.26（新浪实时）。"
                "新闻：威廉姆斯与哈玛克鹰派讲话、CME 1 月加息 82.7%-83.8%／3 月约 59%、10Y 美债 5.029%、美元指数 12-21 收跌 0.14% "
                "报 106.18；霍尔木兹两艘油轮触雷、WTI 81.68／布伦特 90.55；12-23 21:30 PCE（核心预期 3.3%，道明上调 3.4%）＋Q3 GDP "
                "终值 4.3%；机构（高盛 2027 年底 4650、StoneX 3453、EverBank 5000、Kitco 23% 看涨）；SPDR 1037.78 吨。"
                "neodata-financial-search 暂不可用（缺 requests 依赖），FinanceMCP 未接入，新闻走 WebSearch。"
            ),
            "source": (
                "新浪财经 hf_XAU/gds_AU9999/gds_AUTD/fx_susdcny/fx_susdcnh/DINIW 实时接口（GBK 解码）+ 新浪伦敦金日 K 接口 + 上金所 "
                "graph/Dailyhq 官方数据 + WebSearch 交叉验证（neodata-financial-search 缺 requests 依赖不可用、未假装调用；FinanceMCP 未接入）"
            ),
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": STEP2,
            "result": (
                "已写入 daily/2026-12-22.json（33 106 字符）；check_briefing.py errors:0，advice 198 字、pairs 10 组；周二正常开盘，"
                "三处基准全部换当日值；图表常规日更丢 11-22、补 12-22（3613.94），12-21 点 3648.60→3618.68 回填，events 索引 -1 后"
                " 30 条逐条日期比对一致；首稿三处断言写错（AU_OVER 8.9、X21_HERO_GAP 6.5、图表/events 下标）已即时修正"
            ),
            "source": "scripts/build_20261222.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": STEP3,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2026-12-22, title:今日金价早报, weekday:周二}（110→111）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": STEP4,
            "result": "已提交并推送 e603a36（每日早报 2026-12-22：daily+manifest+build/manifest 脚本），走 443 备用通道，ls-remote 与本地 HEAD 一致",
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": STEP5,
            "result": (
                "未发送至 2132049351@qq.com：connector-status 显示 qq-mail auth-required（OAuth 失效），ToolSearch 精确名"
                "（mcp__qq-mail__GetMe/SendMessage/ListMessages）只返回 agent-mail 三工具；agent-mail GetMe 返回 not_bound（邮箱尚未开通）"
                "→ BUG-006 第 15 次复发，按规范不反复试探，HTML 底稿（" + OUTBOX + "，" + f"{OUTBOX_CHARS} 字符/66 行/maxline 471" +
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
out = os.path.join(BASE, "logs", "2026-12-22-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "周二早报（延迟约 100 分钟，<360 不标延迟）：伦敦金亚市探 3603.77 后回到 3613.94（-0.13%）、hero 779.2（-0.17%）、"
        "AU9999 781.1（-1.07%）、中间价 6.7060（调升 23 基点）；12-21 快照 3648.60 按收盘 3618.68 回填；JSON/manifest/git 成功，"
        "邮件 qq-mail auth-required、agent-mail not_bound → 底稿落 outbox（BUG-006 第 15 次）"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]), "| total_ms", TOTAL_MS, "| step5", STEP5)
print("manifest head:", m["logs"][0])
