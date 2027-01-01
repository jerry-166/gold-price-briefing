# -*- coding: utf-8 -*-
"""写 2027-01-01 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2027-01-01"
OUTBOX = ".workbuddy/outbox/mail-2027-01-01-morning_briefing.html"
OUTBOX_CHARS = len(open(os.path.join(BASE, OUTBOX), encoding="utf-8").read())

NOW_TS = int(time.time())
HHMM = time.strftime("%H:%M", time.localtime(NOW_TS))


def ts(h, m, s):
    return int(time.mktime((2027, 1, 1, h, m, s, 0, 0, -1)))


T0 = ts(10, 3, 34)     # 实际触发
T1 = ts(10, 8, 40)     # 取数（新浪接口 + SGE + 日K + WebSearch 多轮）
T2 = ts(10, 11, 30)    # daily JSON + check_briefing + 独立复核
T3 = ts(10, 11, 45)    # manifest
T4 = ts(10, 12, 20)    # git 两次提交并推送完成（含 12-31 日志补提交）
assert NOW_TS > T4, (NOW_TS, T4)
TOTAL_MS = (NOW_TS - T0) * 1000
STEP1 = (T1 - T0) * 1000
STEP2 = (T2 - T1) * 1000
STEP3 = (T3 - T2) * 1000
STEP4 = (T4 - T3) * 1000
STEP5 = (NOW_TS - T4) * 1000
assert 1000 < STEP5 < 400000, (TOTAL_MS, STEP5)

mail_body = (
    "今日金价早报 · 2027 年 1 月 1 日 周五 · 元旦（生成于 " + HHMM + " CST；标称 09:00 触发、实际约 10:04，延迟约 64 分钟，<360 分钟）。"
    "元旦休市：伦敦金、COMEX、上金所与外汇交易中心全休，四个价格与涨跌幅整体沿用 12-31 收盘口径，非今日新行情。"
    "金价快照：积存金 770.4 元/克（+1.42%）、上海金 AU9999 768.4 元/克（+0.37%，12-31 日盘收 768.36、基准 765.53）、"
    "美元汇率 6.70（-0.01%，中间价 6.6988 调升 10 基点）、伦敦金 3577.0 美元/盎司（+1.44%，12-31 收 3577.03，最低 3509.10、最高 3593.98）。"
    "口径提醒：12-31 早报 10:25 的 3534.74（hero 761.3）是盘中快照，收盘回填后按 6.6988 折算应为 770.4，"
    "别拿 761.3 直接减 770.4（会误算成 +1.20%）；正确基准是 12-30 收盘折算的 759.6，759.6→770.4 为 +1.42%。"
    "昨夜今晨：12-31 特朗普称尚未决定是否重启对伊朗打击、伊朗外长称已做好战争准备、霍尔木兹四艘油轮爆炸，"
    "布伦特 3 月合约 90.33（+7.13%）、WTI 2 月 80.87（+5.91%），金价从 3509.10 深 V 收 3577.03（+1.44%）；"
    "白宫宣布 2027-01-01 起对进口精炼铜加征 15% 关税（2028 年 30%），伦铜 +4.09%、沪铜 +8.18%；"
    "美国初请 18.8 万（预期 19 万）、续请 163.7 万，10 年期美债升 13bp 至 5.20%（1999 年以来最高年终收盘）、2 年期 4.99%、"
    "美元指数 107.441（+0.41%，全年涨约 8%、近十年最佳）；人民币中间价 6.6988 三连升、2022-07-11 以来最高，在岸 6.6688、离岸 6.6669；"
    "2026 全年金价 -17.18%（2013 年以来最差）、白银 -40%、WTI +40%、布伦特 +48%；2027 机构目标集中在 4500-5000（高盛 4650、瑞银 5000）。"
    "趋势：短期 0／中期 -1／长期 1，建议观望。"
    "买卖：买 3550-3560 美元（约 765-767 元/克）试仓、3510-3525 美元（约 756-759 元/克）加仓；"
    "卖 3595-3610 美元（约 774-777 元/克）减仓、3640-3660 美元（约 784-788 元/克）止盈，"
    "跌破 3465-3480 美元（约 746-749 元/克）止损。今日学一招：为什么年末最后一天的行情总被放大（薄市、空头回补、调仓）。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "元旦休市早报（标称 09:00、实际约 10:04 触发，延迟约 64 分钟）：全市场休市，价格与涨跌幅整体沿用 12-31 收盘——"
        "伦敦金 3577.03（+1.44%）、hero 770.4（+1.42%）、AU9999 768.4（+0.37%）、中间价 6.6988；12-31 快照 3534.74 已按收盘"
        " 3577.03 回填（差 42.29 美元≈9.1 元/克）；JSON/manifest/git 成功（并补提交上期漏提交的 12-31 日志），邮件 qq-mail "
        "auth-required、工具未装载且 agent-mail not_bound（BUG-006 第 18 次）→ 底稿落 outbox"
    ),
    "timestamp": (
        HHMM + " CST（标称 09:00，实际触发约 10:04，延迟约 64 分钟；<360 分钟未触发延迟标注；updateTime 仍固定 09:00）"
    ),
    "gap_check": {
        "last_briefing_date": "2026-12-31",
        "today": "2027-01-01",
        "missed_dates": [],
        "missed_trading_days": [],
        "consecutive_missed_trading_days": 0,
        "delay_minutes": 64,
        "delay_over_360": False,
        "inspection_lines": {
            "inspection_noon_last": "2026-12-15",
            "inspection_pm_last": "2026-12-15",
            "note": (
                "logs 目录 12-16 起仍无任何巡检日志（0 条）；12-16、12-17、12-18、12-21、12-22、12-23、12-24、12-25、12-28、12-29、"
                "12-30、12-31 已连续 12 个交易日巡检两线零产出（12-26/27 周末非必跑；今日元旦休市，14:00/22:00 尚未到点）。"
                "BUG-012 升级判据维持「已满足」状态：①巡检连续 ≥5 个交易日零产出；②12-18 恢复产出后 2 周内早报线再现连续 5 个"
                "交易日缺跑（12-24～12-30），巡检线仍为零。早报线本期正常（12-31 有稿、今日为休市日），但调度器停摆未修复。"
            ),
        },
        "note": (
            "无缺口：上一期早报 2026-12-31 已在当日产出（10:25 触发、10:30 出稿），其后 2027-01-01 元旦为休市日，无交易日断档。"
            "本期为休市日例行更新：四个价格与涨跌幅整体沿用 12-31 收盘口径（不是今天的新变动）；12-31 早报的 3534.74（hero 761.3）"
            "是 10:25 盘中快照，已按纽约收盘 3577.03（+1.44%）回填图表 12-31 点，并在 hero.note / prices[0].source / chart.source / "
            "plan.note / 邮件顶部 / 本期学一招 / logs 多处提示「别拿 761.3 直接减 770.4」。图表常规日更：丢 12-02 一点、补 01-01 一点"
            "（与 12-31 同值 3577.03），events 索引整体 -1，30 条日期逐条比对一致。上一期（12-31）logs 目录的日志文件与 logs/manifest "
            "改动当时未提交，本期一并补提交（a4eee20）。"
        ),
    },
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": STEP1,
            "result": (
                "元旦全休市，取到的是 12-31 收盘与最新静态口径：新浪 hf_XAU（行情日标注 2027-01-01、时间 05:57:00）报 3577.03＝12-31 "
                "纽约收盘，昨收 3526.40、今开 3525.78、高 3593.977、低 3509.103（+1.44%），与新浪伦敦金日 K 完全一致；日 K 复核 2025-12-31"
                " 收 4318.85、2026 高 5596.33（01-29）、低 3426.64（11-25）、11-30 收 3626.59。gds_AU9999（日期 2026-12-31 15:30:00）报 "
                "768.30，上金所官方 Dailyhq 确认 12-31 日盘开 760.10／收 768.36／低 753.60／高 770.00（源：sge.com.cn/graph/Dailyhq）；"
                "gds_AUTD 收 766.50（昨结 765.61）。fx_susdcny 夜盘 6.6675、fx_susdcnh 6.6680、DINIW 107.4550；中间价 6.6988 经外汇局"
                "中间价表、中新网、中国经济网三源确认（调升 10 基点、2022-07-11 以来最高），12-31 在岸收 6.6688、离岸 6.6669（东方财富）。"
                "新闻：12-31 特朗普称尚未决定是否重启对伊朗打击、霍尔木兹四艘油轮爆炸、布伦特 3 月 90.33（+7.13%）／WTI 2 月 80.87"
                "（+5.91%）；美国对精炼铜 2027-01-01 起加征 15% 关税；初请 18.8 万（预期 19 万）、续请 163.7 万；10Y 5.20%（+13bp，"
                "1999 年以来最高年终收盘）、2Y 4.99%；美元 107.441（+0.41%、全年约 +8%）；2026 全年金 -17.18%、银 -40%、WTI +40%、"
                "布伦特 +48%；2027 展望（高盛 4650、瑞银/道明 5000、摩根大通 4500-4600、花旗 4500、ING 4500、MKS 均价 4300、国投期货"
                "底部 3000／反弹 4700、WGC 双向情景）；上金所元旦休市 1-1 至 1-3、12-31 晚无夜盘、1-4 复市且 Au(T+D) 保证金降至 12%。"
                "neodata-financial-search 未调用（缺 requests 依赖，脚本 exit 0 静默降级），FinanceMCP 未接入，新闻走 WebSearch。"
            ),
            "source": (
                "新浪财经 hf_XAU/gds_AU9999/gds_AUTD/fx_susdcny/fx_susdcnh/DINIW 接口（GBK 解码）+ 新浪伦敦金日 K 接口 + 上金所官方 "
                "Dailyhq 与休市公告 + WebSearch 交叉验证（neodata-financial-search 缺 requests 依赖不可用、未假装调用；FinanceMCP 未接入）"
            ),
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": STEP2,
            "result": (
                "已写入 daily/2027-01-01.json（31 043 字符）；check_briefing.py errors:0、advice 179 字、pairs 10 组；独立复核脚本另验："
                "labels/values 30/30、events 30 条索引 0-29 且逐条日期对齐、图表 values[-2:]=[3577.03,3577.03]、5 个价位区间在全部字段"
                "只有一种 ¥ 写法。首稿修正 2 处：①价位断言 3526.40 折算为 759（首写 760）；②删去「12-30 中间价 6.6998 为 2022 年 7 月来"
                "首次高于 6.70」（新华财经原句易被误读，6.6998 实际低于 6.70），只保留可核的「连续三个交易日走高、为 2022-07-11 以来最高」。"
            ),
            "source": "scripts/build_20270101.py",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": STEP3,
            "result": "已追加记录到 manifest.json briefings 头部：{date:2027-01-01, title:今日金价早报, weekday:周五}（113→114）",
            "source": "manifest.json",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": STEP4,
            "result": (
                "已提交并推送 e6a35d5（每日早报 2027-01-01：daily+manifest+build/manifest 脚本）与 a4eee20（日志：早报 2026-12-31 补提交："
                "上期收尾漏提交的 logs 文件、logs/manifest、log/mail 脚本），走 443 备用通道，ls-remote 与本地 HEAD 一致（a4eee20）"
            ),
            "source": "git push git@ssh.github.com:jerry-166/gold-price-briefing.git master",
        },
        {
            "num": 5, "name": "发送邮件", "status": "failed", "duration_ms": STEP5,
            "result": (
                "未发送至 2132049351@qq.com：connector-status 显示 qq-mail auth-required（OAuth 失效），ToolSearch 精确名"
                "（mcp__qq-mail__GetMe/SendMessage/ListMessages）未返回 qq-mail 工具（只返回 agent-mail），DeferExecuteTool qq-mail GetMe"
                " 报 not an available deferred tool、agent-mail GetMe 返回 not_bound → BUG-006 第 18 次复发；按规范不反复试探，HTML 底稿"
                "（" + OUTBOX + "，" + f"{OUTBOX_CHARS} 字符/66 行/maxline 495" + "）落 outbox 待人工补发"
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
out = os.path.join(BASE, "logs", "2027-01-01-morning_briefing.json")
assert not os.path.exists(out), "日志文件已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "partial",
    "summary": (
        "元旦休市早报（延迟约 64 分钟）：全市场休市，沿用 12-31 收盘——伦敦金 3577.03（+1.44%）、hero 770.4（+1.42%）、"
        "AU9999 768.4（+0.37%）、中间价 6.6988；12-31 快照 3534.74 按收盘 3577.03 回填；JSON/manifest/git 成功（含补提交 12-31 日志），"
        "邮件 qq-mail auth-required、agent-mail not_bound → 底稿落 outbox（BUG-006 第 18 次）"
    ),
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]), "| total_ms", TOTAL_MS, "| steps", STEP1, STEP2, STEP3, STEP4, STEP5, "| HHMM", HHMM)
print("manifest head:", m["logs"][0]["date"], m["logs"][0]["status"])
