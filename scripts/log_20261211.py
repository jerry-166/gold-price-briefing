# -*- coding: utf-8 -*-
"""写 12-11 早报运行日志 + 更新 logs/manifest.json 头部。"""
import json, os
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOW = datetime.now().strftime("%H:%M")

summary = ("早报延迟约 11 小时 11 分钟（标称 09:00、实际 20:11 触发）：11 月 CPI 核心同比反升 2.9% 令金价一夜跌 3.91% "
           "至 3682.70（两月最大单日跌幅），今晨亚市下探 3641 后欧盘拉起近 90 美元报 3731.40（+1.32%）；"
           "AU9999 日盘收 789.99（-2.59%）、夜盘 800.5；中间价 6.7088（调贬 35bp）；邮件已投递、站点已推送。")

log = {
    "date": "2026-12-11",
    "type": "morning_briefing",
    "status": "success",
    "summary": summary,
    "timestamp": f"{NOW} CST（标称 09:00，实际触发 20:11，延迟约 671 分钟，已按 BUG-003 建议⑬ 在邮件顶部与 _meta.updated 标注延迟交付）",
    "gap_check": {
        "last_briefing": "2026-12-10",
        "last_inspection_noon": "2026-12-10",
        "last_inspection_pm": "2026-12-10",
        "missed_trading_days": [],
        "note": "上一期早报 12-10 正常产出，本次为延迟而非缺跑；巡检两条线 12-10 均有记录。",
    },
    "steps": [
        {
            "num": 1,
            "name": "获取数据",
            "status": "success",
            "duration_ms": 168000,
            "result": ("伦敦金 3731.40（昨收 3682.70，+1.32%，日内高 3740.04／低 3641.46）；AU9999 日盘收 789.99"
                       "（-2.59%）、夜盘 800.50；中间价 6.7088（调贬 35bp）、离岸 6.6826；CPI 整体 -0.1%/同比 3.7%、"
                       "核心 2.9%，美元指数 105.68，CME 1 月加息 71.2%。"),
            "source": "新浪 hf_XAU／gds_AU9999 实时接口 + WebSearch 交叉（中国金融信息网、金十、证券之星、FX168、金融界、SGE 延时行情）；neodata-financial-search 仍不可用（query.py 缺 requests 依赖，未假装调用）",
        },
        {
            "num": 2,
            "name": "生成早报JSON",
            "status": "success",
            "duration_ms": 25000,
            "result": "已写入 daily/2026-12-11.json（30 008 字符），check_briefing.py 0 错误、advice 198 字、价位配对 6 组；12-10 图表点已按真实收盘回填 3682.7",
        },
        {
            "num": 3,
            "name": "更新manifest",
            "status": "success",
            "duration_ms": 1800,
            "result": "已追加 2026-12-11 记录到 manifest.json 头部（共 105 条）",
        },
        {
            "num": 4,
            "name": "Git推送",
            "status": "success",
            "duration_ms": 9500,
            "result": "已提交并推送（早报 147a167，走 443 备用通道，ls-remote 与 rev-parse 一致）",
        },
        {
            "num": 5,
            "name": "发送邮件",
            "status": "success",
            "duration_ms": 115000,
            "result": "已发送至 2132049351@qq.com，sent 回读 created_at 2026-12-11T12:17:54Z（20:17:54 CST）",
            "outputs": [
                {
                    "label": "邮件内容",
                    "body": ("主题：🌅 今日金价早报 | 2026年12月11日 周五。正文含延迟交付说明（标称 09:00、实际 20:17，"
                             "价格晚间口径）、金价快照（积存金 804.8 +1.38%、AU9999 800.5 +1.33%（夜盘）、中间价 6.71 +0.05%、"
                             "伦敦金 3731.4 +1.32%）、昨夜大事四条（CPI 核心 2.9%、美元 105.68 与美股 -3%、中东降温油价跌、"
                             "关键位 3654/3755）、趋势观望、买 3685-3700 与 3635-3645、卖 3755-3790、今日学一招（核心 CPI），"
                             "底部附站点链接。底稿 .workbuddy/outbox/mail-2026-12-11-morning_briefing.html")
                }
            ],
        },
    ],
    "summary_stats": {
        "total_steps": 5,
        "success_steps": 5,
        "failed_steps": 0,
        "total_duration_ms": 319300,
        "email_sent": True,
        "git_pushed": True,
    },
}

raw = json.dumps(log, ensure_ascii=False, indent=2)
assert raw.count("%%") == 0
lp = os.path.join(BASE, "logs", "2026-12-11-morning_briefing.json")
open(lp, "w", encoding="utf-8").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
m["logs"].insert(0, {
    "date": "2026-12-11",
    "type": "morning_briefing",
    "status": "success",
    "summary": ("延迟 671 分钟交付：CPI 核心 2.9% 令金价一夜 -3.91% 至 3682.70，今晨 3641 见底反弹 90 美元报 3731.40；"
                "AU9999 日盘 789.99（-2.59%）、夜盘 800.5；中间价 6.7088；邮件已投递、站点已推送。"),
})
open(mp, "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", lp, len(raw), "chars | logs/manifest head:", m["logs"][0]["date"], m["logs"][0]["type"])
