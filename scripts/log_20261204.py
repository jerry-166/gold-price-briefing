# -*- coding: utf-8 -*-
"""写 2026-12-04 早报运行日志 + 更新 logs/manifest.json。"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "logs", "2026-12-04-morning_briefing.json")

MAIL_BODY = """今日金价早报 · 2026 年 12 月 4 日 周五
生成于 11:15 CST（计划 09:00，延迟约 135 分钟）｜伦敦金亚市盘中 3702.6 美元/盎司，较昨收 -0.82%

一、金价快照
招行积存金买入价  798.2 元/克   -0.82%
上海金 AU9999     793.9 元/克   +1.01%
美元汇率          6.71         0.00%
伦敦金 XAUUSD     3702.6 美元/盎司  -0.82%
积存金为估算值（伦敦金 3702.62 × 中间价 6.7050 ÷ 31.1035 = 798.2 元/克），实际以银行挂牌为准。
与昨日早报的 791.5 元/克相比账面涨 0.85%，但那是假象：昨日 791.5 用的是 11:51 盘中快照（3671.52），
真实纽约收盘 3733.27 折算约 804.8 元/克，按真实收盘算今天其实是跌 0.82%。

二、昨夜今晨大事
1) 现货金一夜暴涨 2%、盘中触 3778 创两周新高，今晨又跌破 3700
2) ISM 服务业 55.8 超预期，就业分项却从 51.4 跌到 48.9 重回收缩
3) 12 月加息 25bp 已被 91.9% 定价，今晚 21:30 非农才是真裁判
4) 美元指数 105.04 创 2025 年 4 月以来新高，10Y 美债 5.09%
5) 油价单日跌 3%、比特币暴跌 9.4%，资金从加密转向黄金
6) 金饰克价一夜涨 28-30 元，周大福、周生生重回 1123 元

三、趋势判断（当前建议：观望）
短期：冲高回落、3700 两次失守，非农公布前多空都不敢重仓，区间 3660-3760 震荡
中期：12-08/09 议息落地前加息预期压顶，中期仍属反弹而非反转，别当趋势做
长期：长期看多不变，央行持续购金＋实际利率见顶回落

四、买卖时机
买入：别在 3700 上方追。等回踩到 3660-3680（约 789-793 元/克）再分批买
卖出：冲高到 3760-3780（约 810-815 元/克）分批止盈一半；跌破 3630（约 783 元/克）止损

五、今日学一招：为什么国际金价跌 0.8%，国内金价反而涨 1%？
AU9999 的昨收是昨天 15:30 日盘收盘，伦敦金的昨收是纽约收盘，后者晚 8 小时；
昨天那波 +2% 正好落在这 8 小时里，对国际算「昨天」、对国内算「今天」。

完整版：https://jerry-166.github.io/gold-price-briefing/"""

log = {
    "date": "2026-12-04",
    "type": "morning_briefing",
    "status": "success",
    "summary": (
        "12-04 早报：伦敦金回落至 3702.62（−0.82%，昨收 3733.27）、AU9999 793.90"
        "（+1.01%，基准 786.00）、中间价 6.7050 调升 2 点；六环节全部完成，"
        "邮件已投递 11:12:10 CST。"
    ),
    "timestamp": "11:12 CST",
    "steps": [
        {
            "num": 1,
            "name": "获取数据",
            "status": "success",
            "duration_ms": 225000,
            "result": (
                "新浪 hf_XAU 11:08:00 报 3702.62（昨收 3733.27、今开 3735.00、高 3754.16、"
                "低 3694.15）；gds_AU9999 793.90（昨收 786.00、高 809.99、低 792.00）；"
                "gds_AUTD 793.39（昨收 785.20）；中间价 6.7050（中国经济网／新华网／中宏网三源"
                "一致，调升 2bp）；交叉源：汇通网（12-03 收 3733.27）、凤凰财经、每日经济新闻、"
                "华尔街见闻（DXY 105.04 创 2025-04 新高、10Y 5.09%）、同花顺（TIPS 2.79%、"
                "COMEX 2 月结算 3770.90）。NeoData 未调用（本机缺 requests 依赖，如实注明，"
                "未假装调用）。"
            ),
            "source": "新浪财经实时接口 + WebSearch（中国经济网／新华网／中宏网／汇通网／凤凰财经／华尔街见闻／同花顺／金投网）；NeoData 未调用",
        },
        {
            "num": 2,
            "name": "生成早报JSON",
            "status": "success",
            "duration_ms": 39000,
            "result": (
                "已写入 daily/2026-12-04.json（13 976 字节）。check_briefing 首轮 errors: 0、"
                "pairs = 6、advice 183 字；图表丢 11-04 补 12-04，12-03 已按真实收盘 3733.3 "
                "回填（原 3671.5，差 61.75 美元≈13.3 元/克）。"
            ),
        },
        {
            "num": 3,
            "name": "更新manifest",
            "status": "success",
            "duration_ms": 1500,
            "result": "已在 briefings 头部追加 2026-12-04／周五，共 102 条。",
        },
        {
            "num": 4,
            "name": "Git推送",
            "status": "success",
            "duration_ms": 25000,
            "result": (
                "提交 6ee6b0b（每日早报 2026-12-04），经 443 备用通道推送至 "
                "ssh.github.com:jerry-166/gold-price-briefing.git；ls-remote 回读 "
                "6ee6b0b43937f635d515ca00e2b38940a38aa64d，与 rev-parse 一致。"
            ),
        },
        {
            "num": 5,
            "name": "发送邮件",
            "status": "success",
            "duration_ms": 55000,
            "result": (
                "已发送至 2132049351@qq.com，SendMessage 一次返回 queued:true；"
                "sent 回读 created_at 2026-12-04T03:12:10Z（= 11:12:10 CST），主题与 snippet "
                "与产物一致。底稿 .workbuddy/outbox/mail-2026-12-04-morning_briefing.html"
                "（10 521 字符／65 行／maxline 468）。"
            ),
            "outputs": [{"label": "邮件内容", "body": MAIL_BODY}],
        },
    ],
    "summary_stats": {
        "total_steps": 5,
        "success_steps": 5,
        "failed_steps": 0,
        "total_duration_ms": 345500,
        "email_sent": True,
        "git_pushed": True,
    },
    "notes": (
        "触发 11:06:05（标称 09:00，延迟约 132 分钟，交易日双向行情，危害 2 档）；"
        "邮件头部「生成于 11:15 CST」为发送前预估，实际投递 11:12:10，偏差 3 分钟，已如实记录。"
        "返工两处：advice 首轮 174 字未达自设下限 175 → 补至 183；邮件模板对 change=0 渲染"
        "「— +0.00%」→ 改为「— 0.00%」（新增 BUG-040）。"
    ),
    "buglog_verification": {
        "date_string": "2026-12-04",
        "grep_counts": {
            "bugs/2026-09-08-briefing-scheduler-missed-days.md": 2,
            "bugs/2026-09-14-inspection-email-connector-down.md": 3,
            "bugs/2026-09-26-buglog-hook-misfire.md": 3,
            "bugs/2026-12-04-negative-zero-change.md": 2,
        },
        "file_bytes": {
            "index.md": 110983,
            "bugs/2026-09-08-briefing-scheduler-missed-days.md": 80754,
            "bugs/2026-09-14-inspection-email-connector-down.md": 63281,
            "bugs/2026-09-26-buglog-hook-misfire.md": 68565,
            "bugs/2026-12-04-negative-zero-change.md": 2904,
        },
        "sha1": {
            "index.md": "1ce157f601b2146e72a2f994af36c52fc9d2c8a2",
            "bugs/2026-09-08-briefing-scheduler-missed-days.md": "ec347fdbf08e30a7401537b154a969270a833522",
            "bugs/2026-09-14-inspection-email-connector-down.md": "8ec3b19ceb5b26f191778200e03296038668b35a",
            "bugs/2026-09-26-buglog-hook-misfire.md": "5f7a96bafeb393634d435805cc761e77fa6f216a",
            "bugs/2026-12-04-negative-zero-change.md": "5b2337f912306a4aca994b1098834d102dec9a3b",
        },
        "header": "Open: 21 | Fixed: 19 | Total: 40",
    },
}

raw = json.dumps(log, ensure_ascii=False, indent=2)
assert "%%" not in raw and "\ufffd" not in raw
open(OUT, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", OUT, len(raw))

# ---- logs/manifest.json ----
mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
if any(x["date"] == "2026-12-04" and x["type"] == "morning_briefing" for x in m["logs"]):
    print("logs manifest skip (idempotent)")
else:
    m["logs"].insert(0, {
        "date": "2026-12-04",
        "type": "morning_briefing",
        "status": "success",
        "summary": (
            "12-04 早报：伦敦金 3702.62（−0.82%）、AU9999 793.90（+1.01%）、"
            "中间价 6.7050，五步全部成功，邮件已投递。"
        ),
    })
    s = json.dumps(m, ensure_ascii=False, indent=2)
    assert "%%" not in s and "\ufffd" not in s
    open(mp, "w", encoding="utf-8", newline="\n").write(s + "\n")
    print("logs manifest updated", len(m["logs"]))
