# -*- coding: utf-8 -*-
"""写入 12-06 早报运行日志 + 更新 logs/manifest.json。"""
import json, os
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-06"
LOG = os.path.join(BASE, "logs", f"{DATE}-morning_briefing.json")
MAN = os.path.join(BASE, "logs", "manifest.json")
NOW = datetime.now().strftime("%H:%M")

MAIL_BODY = f"""今日金价早报 · 2026 年 12 月 6 日 周日
延迟交付：生成于 {NOW} CST（计划 09:00，延迟约 582 分钟）；周日全市场休市，价格沿用 12-04 纽约收盘 3794.9 美元/盎司（+1.65%）。

一、金价快照
招行积存金买入价（估算） 818.1 元/克 +1.65%
上海金 AU9999 806.3 元/克 +3.05%
美元汇率 6.71 USD/CNY 0.00%（沿用 12-04 中间价 6.7050）
伦敦金 XAUUSD 3794.9 美元/盎司 +1.65%
说明：12-04 早报的 798.2 是 11:08 盘中快讯（3702.62），当日真实纽约收盘 3794.92 折算 818.1，差 19.9 元/克；与真实昨收 804.8 相比才是干净的 +1.65%。

二、昨夜今晨大事（6 条）
1. 11 月非农意外减少 0.6 万，金价 3 小时 V 型反转 165 美元（同花顺财经）
2. 12-09 加息 25bp 已 94.9% 定价，市场却把明年加息次数砍到两次（新浪财经）
3. 下周真正的胜负手是点阵图，不是这 25 个基点（金投网）
4. 10 月全球央行净购金 40 吨、连续第 7 个月，中国单月增 26 吨居首（腾讯新闻）
5. 原料金站上 806 元，金店挂牌 1137、回收只给 795（腾讯新闻）
6. 美元从 105 高位退回 104.916，10 年期美债 5.013%（华西证券周报）

三、趋势判断（观望）
短期：V 型反转收在全周最高、逼近 3800 这道硬门槛，议息前多头占优但不追高，区间 3700-3800
中期：12-09 议息＋点阵图是分水岭，这波仍属减仓驱动的修复反弹而非反转
长期：看多不变——央行连续 7 个月净购金＋美国国债 40.79 万亿，美元信用重估是最硬支撑

四、买卖时机
买入：回踩 3700-3720（约 798-802 元/克）买三成，3630-3660（约 783-789 元/克）再补；跌破 3595-3610（约 775-778 元/克）先撤
卖出：冲高 3860-3880（约 832-836 元/克）止盈一半，跌破 3595-3610 止损

五、今日学一招：点阵图是什么？为什么它比这次加不加息更重要

完整版：https://jerry-166.github.io/gold-price-briefing/"""

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "周日早报（19:42 触发，计划 09:00 → 延迟约 582 分钟，为观察期第二高位，仅次于 10-31 的 747）："
        "周日全市场休市，价格沿用 12-04 纽约收盘——伦敦金 3794.92（+1.65%，昨收 3733.27）、"
        "Au99.99 夜盘收 806.32（+3.05%，基准 782.49）、中间价沿用 6.7050，hero 818.1；"
        "JSON/manifest/git 全部成功，邮件双通道全挂（qq-mail 未进工具索引＋agent-mail not_bound），"
        "email_sent=false，HTML 底稿已落 outbox 待人工补发。"
    ),
    "timestamp": f"{NOW} CST",
    "steps": [
        {
            "num": 1,
            "name": "获取数据",
            "status": "success",
            "duration_ms": 246000,
            "result": (
                "新浪 hf_XAU 12-05 05:55 收 3794.92（昨收 3733.27、今开 3735.00、高 3795.52、低 3630.55）；"
                "gds_AU9999 02:29 夜盘收 806.32（昨收 782.49、开 786.50、高 809.00、低 779.00，+3.05%）、"
                "gds_AUTD 806.00（昨结 781.73，+3.10%）；东财 101.GC00Y 期金 3820.10（+1.30%，昨结 3770.9）、"
                "118.AU9999 交叉校验 806.32／+3.05% 一致。中间价 12-04 为 6.7050（周末不发布，沿用）。"
                "新闻经 WebSearch 拿到 6 条带原文 url 的条目（非农、CME 定价、点阵图、央行购金、金饰四层价格、美元美债）。"
                "NeoData 未调用：本机 requests 依赖缺失导致 scripts/query.py 必然静默失败，如实注明、未假装调用。"
            ),
            "source": "新浪财经实时接口 hf_XAU／gds_* ＋ 东方财富 push2 ＋ WebSearch（金投网／同花顺／新浪财经／腾讯新闻／华西证券）；NeoData 未调用",
        },
        {
            "num": 2,
            "name": "生成早报JSON",
            "status": "success",
            "duration_ms": 208000,
            "result": (
                "已写入 daily/2026-12-06.json：check_briefing.py 一次通过（errors 0，pairs 12，advice 194 字），"
                "产物级门禁 %%＝0、U+FFFD＝0、ASCII 直引号＝0；chart 丢 11-05/11-06 补 12-05/12-06，"
                "12-04 点由 11:08 快照 3702.6 回填为真实收盘 3794.9（差 92.30 美元≈19.9 元/克），events 索引 0..29 连续。"
                "首轮 advice 244 字超限、次轮 219 字仍超，第三轮压到 194 字通过（两次返工）。"
            ),
        },
        {
            "num": 3,
            "name": "更新manifest",
            "status": "success",
            "duration_ms": 1800,
            "result": "已在 briefings 数组头部追加 {date: 2026-12-06, weekday: 周日}，条目数 102→103，diff 仅 5 行新增。",
        },
        {
            "num": 4,
            "name": "Git推送",
            "status": "success",
            "duration_ms": 21000,
            "result": (
                "commit 39c1826「每日早报 2026-12-06」；22 端口 SSH 报 access rights 失败（与 11-26 同形态），"
                "改用官方 443 备用通道推送成功（e074e09..39c1826），git rev-parse 与 ls-remote 均为 39c18265b0afd6ad968ed1766b6426287cf2232e。"
            ),
        },
        {
            "num": 5,
            "name": "发送邮件",
            "status": "failed",
            "duration_ms": 42000,
            "result": (
                "双通道全挂：connector-status 明示 qq-mail unavailable，ToolSearch 用精确名 mcp__qq-mail__SendMessage 检索"
                "回落为 agent-mail（BUG-006 第 10 次复发的「索引未装载」形态）；"
                "以只读探针 mcp__agent-mail__GetMe 验证，返回「Agent 邮箱尚未开通」+ _agentmail_meta.status＝not_bound，"
                "属服务未开通、非 OAuth 过期，无人值守时段无自愈路径 → 不再重试，未发送。"
                "底稿 .workbuddy/outbox/mail-2026-12-06-morning_briefing.html（10 818 字符／65 行／maxline 468）待人工补发。"
            ),
            "source": "未发送（qq-mail 不可用 + agent-mail not_bound）",
            "outputs": [{"label": "邮件内容", "body": MAIL_BODY}],
        },
    ],
    "summary_stats": {
        "total_steps": 5,
        "success_steps": 4,
        "failed_steps": 1,
        "total_duration_ms": 519600,
        "email_sent": False,
        "git_pushed": True,
    },
    "notes": (
        "延迟 582 分钟 > 360，按 BUG-003 建议 ⑬ 在 _meta.updated 与邮件头部显式标注「延迟交付＋真实生成时点」，updateTime 仍固定 09:00。"
        "危害分级：周日全市场休市、全天无行情，延迟危害为 0（非交易日条款，第四次生效）。"
        "12-05（周六）三条线（早报/午后巡检/晚间巡检）全部零产出，logs 目录无 2026-12-05-* 文件。"
        "outbox 底稿命名带任务类型，符合 BUG-029。"
    ),
}

os.makedirs(os.path.dirname(LOG), exist_ok=True)
open(LOG, "w", encoding="utf-8", newline="\n").write(json.dumps(log, ensure_ascii=False, indent=2) + "\n")

m = json.load(open(MAN, encoding="utf-8"))
m["logs"] = [x for x in m["logs"] if not (x["date"] == DATE and x["type"] == "morning_briefing")]
m["logs"].insert(0, {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": "周日早报延迟 582 分钟（全市场休市、危害 0）：价格沿用 12-04 收盘，hero 818.1、AU9999 806.3；JSON/manifest/git 成功，邮件双通道全挂（email_sent=false，底稿已落 outbox）。",
})
open(MAN, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("log written", LOG)
print("logs entries", len(m["logs"]), "head", m["logs"][0])
