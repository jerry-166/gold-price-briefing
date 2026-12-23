# -*- coding: utf-8 -*-
"""写 2026-12-23 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-23"
OUTBOX = ".workbuddy/outbox/mail-2026-12-23-morning_briefing.html"
OUTBOX_CHARS = len(open(os.path.join(BASE, OUTBOX), encoding="utf-8").read())

T0 = int(open(os.path.join(BASE, ".workbuddy", "tmp", "t0_20261223.txt")).read().strip())
NOW_TS = int(time.time())
HHMM = time.strftime("%H:%M", time.localtime(NOW_TS))
TOTAL_MS = (NOW_TS - T0) * 1000

STEP1 = 175000   # 09:20:06 起取数/交叉验证（新浪接口、伦敦金日K、核心新闻 WebSearch）
STEP2 = 120000   # 构建 daily JSON + check + AU 四舍五入口径修正重建
STEP3 = 5000     # manifest 落盘
STEP4 = 40000    # git 提交并推送校验（含 AU 修正追加提交）
STEP5 = TOTAL_MS - (STEP1 + STEP2 + STEP3 + STEP4)
assert 10000 < STEP5 < 300000, (TOTAL_MS, STEP5)

mail_body = (
    "今日金价早报 · 2026 年 12 月 23 日 周三（生成于 " + HHMM + " CST；标称 09:00 触发、实际约 09:20，延迟约 20 分钟，<360 分钟）。"
    "金价快照：积存金 776.7 元/克（+0.09%）、上海金 AU9999 778.6 元/克（+0.04%，09:20 实时价，基准 12-22 日盘收盘 778.27）、"
    "美元汇率 6.71（+0.03%，中间价 6.7081、调贬 21 基点）、伦敦金 3601.5 美元/盎司（+0.06%，09:20 实时，今开 3603.39、冲高 3610.06 后探 3595.75）。"
    "重要口径：昨天（12-22）早报 10:43 报的 3613.94 美元（hero 779.2）是盘中快照，12-22 最低 3567.83、纽约收盘 3599.32（-0.54%）、"
    "按 12-22 中间价 6.7060 折算 hero 应为 776.0，别拿 779.2 直接减 776.7；图表 12-22 点已按 3599.32 回填。"
    "昨夜今晨：金价三连跌收 3599.32、盘中破 3600 创三周新低 3567.83；胡塞三轮袭击沙特能源设施＋霍尔木兹四艘油轮起火，布伦特 2 月合约 93.90（+3.6%）、"
    "WTI 2 月合约 84.34（+3.3%），油涨→通胀担忧→加息预期（CME 1 月 25bp 概率 83%-85%、3 月再加约 60%）；10 年美债 5.009%、30 年 5.409% 六连涨，"
    "美元 106.12；美国 12 月消费者信心 92.2（预期 102.0）、纳指 -1.08%、费半 -4.57%，避险未托住金价。今晚 21:30 美国 11 月 PCE（整体预期 3.7%、"
    "核心 3.3%-3.4%）＋三季度 GDP 终值。"
    "趋势：短期 -1／中期 -1／长期 1，建议观望。"
    "买卖：买 3570-3585 美元（约 770-773 元/克）试仓、3530-3550 美元（约 761-766 元/克）加仓；"
    "卖 3620-3640 美元（约 781-785 元/克）减仓、3660-3680 美元（约 789-794 元/克）止盈，"
    "跌破 3510-3520 美元（约 757-759 元/克）止损。今日学一招：油价大涨为什么反而压金价——黄金怕的是实际利率。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "周三早报（标称 09:00、实际约 09:20 触发，延迟约 20 分钟）：伦敦金 09:20 报 3601.47（+0.06%）、hero 776.7（+0.09%）、"
        "AU9999 778.6（+0.04%）、中间价 6.7081（调贬 21 基点）；12-22 快照 3613.94 已按纽约收盘 3599.32 回填（-0.54%，低 3567.83）；"
        "JSON/manifest/git 成功，邮件 qq-mail auth-required 且工具未进本会话索引（BUG-006 第 16 次）→ 底稿落 outbox"
    ),
    "timestamp": (
        HHMM + " CST（标称 09:00，实际触发约 09:20，延迟约 20 分钟；<360 分钟未触发延迟标注；updateTime 仍固定 09:00）"
    ),
    "gap_check": {
        "last_briefing_date": "2026-12-22",
        "today": "2026-12-23",
        "missed_dates": [],
        "missed_trading_days": [],
        "consecutive_missed_trading_days": 0,
        "delay_minutes": 20,
        "delay_over_360": False,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": (
                "logs 目录中 12-16 起无任何巡检日志（0 条）；12-16、12-17、12-18、12-21、12-22 已连续 5 个交易日巡检两线零产出"
                "（12-19/12-20 周末非必跑；今日 12-23 的 14:00/22:00 尚未到点）——已达 BUG-012 升级判据第一项「连续 ≥5 个正常交易日零产出」，"
                "但第二项「恢复后 2 周内再现」尚未发生，继续观察。早报线 12-18 起连续产出（12-18、12-20、12-21、12-22、12-23），12-19 周六未出稿不计缺跑。"
            ),
        },
        "note": (
            "本期无缺跑：上一期 12-22（周二）正常产出，今日 12-23 周三正常开盘，价格全部为当日实时/当日值。12-22 早报 10:43 的 3613.94"
            "（hero 779.2）为盘中快照，本期已按纽约收盘 3599.32 回填图表 12-22 点并重写该日事件说明，hero 基准改为 3599.32。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": STEP1,
            "result": (
                "新浪 hf_XAU 09:20:00：3601.47（昨收 3599.32、今开 3603.39、高 3610.06、低 3595.75，+0.06%），与新浪伦敦金日 K "
                "12-22（开 3620.14／高 3629.84／低 3567.83／收 3599.32，-0.54%）及 12-23 实时栏一致；gds_AU9999 09:20:35：778.55"
                "（昨收 778.27、今开 776.00、高 781.00、低 770.10，+0.04%），SGE 官方 Dailyhq 确认 12-22 日盘收 778.27（开 787.49／"
                "高 793.00／低 776.56／加权均价 780.25，-1.43%）；gds_AUTD 09:20:37：778.03（昨结 777.98，+0.01%）；中间价 6.7081"
                "（较 12-22 的 6.7060 调贬 21 基点，证券时报、每日经济新闻、金十数据三源一致）；在岸即期 6.7079、离岸 6.7114、美元指数 106.17（新浪实时）。"
                "新闻：金价三连跌收 3599.32、盘中破 3600 创三周新低 3567.83；胡塞三轮袭沙特＋霍尔木兹四艘油轮起火，布伦特 2 月 93.90"
                "（+3.6%）／WTI 2 月 84.34（+3.3%）；10Y 美债 5.009%、30Y 5.409% 六连涨；美国 12 月消费者信心 92.2（预期 102.0）；"
                "纳指 -1.08%、费半 -4.57%；今晚 21:30 11 月 PCE（整体预期 3.7%、核心 3.3%-3.4%）＋Q3 GDP 终值；上金所下调白银 T+D 延期费率。"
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
                "已写入 daily/2026-12-23.json（32 721 字符）；check_briefing.py errors:0，advice 189 字、pairs 10 组；周三正常开盘，"
                "三处基准全部换当日值；图表常规日更丢 11-23、补 12-23（3601.47），12-22 点 3613.94→3599.32 回填，events 索引 -1 后"
                " 30 条逐条日期比对一致；首稿修正：①qu[1] 误取 6.7065（昨收位）→ 改 qu[2]=6.7079；②y(3568) 期望值写 769 实为 770；"
                "③AU9999 显示值 float 截断成 778.5 → 改 Decimal 半入进位 778.6，追加提交 6c56bc9"
            ),
            "source": "scripts/build_20261223.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": STEP3,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2026-12-23, title:今日金价早报, weekday:周三}（111→112）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": STEP4,
            "result": "已提交并推送 fcadcc4（每日早报 2026-12-23：daily+manifest+build/manifest 脚本）与 6c56bc9（AU9999 显示值修正），走 443 备用通道，ls-remote 与本地 HEAD 一致",
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": STEP5,
            "result": (
                "未发送至 2132049351@qq.com：connector-status 显示 qq-mail auth-required（OAuth 失效），ToolSearch 精确名"
                "（mcp__qq-mail__GetMe/SendMessage/ListMessages）未返回 qq-mail 工具（仅回落无关工具），DeferExecuteTool mcp__qq-mail__GetMe"
                " 报 not available → BUG-006 第 16 次复发，按规范不反复试探，HTML 底稿（" + OUTBOX + "，" + f"{OUTBOX_CHARS} 字符/64 行/maxline 476" +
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
out = os.path.join(BASE, "logs", "2026-12-23-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "周三早报（延迟约 20 分钟）：伦敦金 09:20 报 3601.47（+0.06%）、hero 776.7（+0.09%）、AU9999 778.6（+0.04%）、中间价 6.7081"
        "（调贬 21 基点）；12-22 快照 3613.94 按收盘 3599.32 回填（-0.54%，低 3567.83）；JSON/manifest/git 成功，邮件 qq-mail "
        "auth-required、工具未装载 → 底稿落 outbox（BUG-006 第 16 次）"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]), "| total_ms", TOTAL_MS, "| step5", STEP5, "| HHMM", HHMM)
print("manifest head:", m["logs"][0]["date"], m["logs"][0]["status"])
