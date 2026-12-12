# -*- coding: utf-8 -*-
"""写 2026-12-12 早报运行日志，并在 logs/manifest.json 头部追加。纯 f-string。"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-12"
mail_body = (
    "今日金价早报 · 2026 年 12 月 12 日 周六（生成于 11:40 CST）。"
    "一、金价快照：招行积存金买入价 804.5 元/克（+1.33%，估算）；上海金 AU9999 797.0 元/克（+0.89%，"
    "12-12 02:30 夜盘收盘）；美元汇率 6.71（+0.05%，沿用 12-11 中间价 6.7088）；伦敦金 XAUUSD 3729.7 "
    "美元/盎司（+1.28%，12-11 纽约尾盘收盘）。休市说明：今天周六国际现货盘与上金所全停。"
    "二、昨夜今晨大事：①1 月加息 25bp 概率反升到 82.7%（前值 75.8%），理事库克称至少还应加 2 到 3 次；"
    "②油价暴跌 5.75% 到 77.20 美元创 8 月以来新低（内塔尼亚胡被免职、众议院限制对伊动武、普京提议停火）；"
    "③美元七周连涨后周五回落 0.16% 到 105.506，美股分化；④下周 12-15 中国 11 月社零与工业增加值、"
    "12-16 美国补发两月非农。三、趋势：短 0/中 -1/长 1，建议观望。四、买卖时机：买 3685-3700 美元"
    "（约 795-798 元/克）先试、3635-3650 美元（约 784-787 元/克）加仓；卖 3755-3780 美元（约 810-815 元/克）"
    "止盈、跌破 3625-3635 美元（约 782-784 元/克）减仓。五、今日学一招：金饰涨跌跟的是外盘不是上金所收盘价。"
    "网站：https://jerry-166.github.io/gold-price-briefing/"
)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "success",
    "summary": "周六休市日早报完成：以 12-11 纽约尾盘收盘与夜盘口径出稿，JSON 校验 0 错误，已推送 GitHub 并成功发送邮件",
    "timestamp": "11:41 CST（标称 09:00，实际触发 11:32，延迟约 152 分钟；周六休市、当日无行情，延迟对价格无影响）",
    "steps": [
        {
            "num": 1, "name": "获取数据", "status": "success", "duration_ms": 168000,
            "result": "伦敦金 3729.70（昨收 3682.70，+1.28%，高 3740.04/低 3641.46）、AU9999 日盘 789.99/夜盘 797.00、T+D 夜盘 799.60、中间价 6.7088（沿用 12-11）、COMEX 2 月期金 3753.40、白银 43.83、美元指数 105.506；新闻 4 条均带原始 url",
            "source": "新浪 hf_XAU/gds_AU9999/gds_AUTD 实时接口 + WebSearch 交叉验证（neodata-financial-search 仍因缺 requests 依赖不可用，未假装调用）",
        },
        {
            "num": 2, "name": "生成早报JSON", "status": "success", "duration_ms": 52000,
            "result": "已写入 daily/2026-12-12.json（30 852 字符）；check_briefing.py 0 错误、pairs=9、advice=190 字；图表丢 11-12 补 12-12、12-11 回填纽约尾盘 3729.7",
        },
        {
            "num": 3, "name": "更新manifest", "status": "success", "duration_ms": 2000,
            "result": "已追加记录到 manifest.json（briefings 105→106，头部为 2026-12-12）",
        },
        {
            "num": 4, "name": "Git推送", "status": "success", "duration_ms": 11000,
            "result": "已提交并推送 8e419b8（走 443 备用通道），ls-remote 与 rev-parse 一致",
        },
        {
            "num": 5, "name": "发送邮件", "status": "success", "duration_ms": 58000,
            "result": "已发送至 2132049351@qq.com，sent 回读 created_at 2026-12-12T03:40:52Z（11:40:52 CST）",
            "outputs": [{"label": "邮件内容", "body": mail_body}],
        },
    ],
    "summary_stats": {
        "total_steps": 5, "success_steps": 5, "failed_steps": 0,
        "total_duration_ms": 291000, "email_sent": True, "git_pushed": True,
    },
}

raw = json.dumps(log, ensure_ascii=False, indent=2)
assert "%%" not in raw
out = os.path.join(BASE, "logs", f"{DATE}-morning_briefing.json")
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")

mp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(mp, encoding="utf-8"))
assert m["logs"][0]["date"] != DATE, "logs/manifest 已存在今日记录，幂等中止"
m["logs"].insert(0, {
    "date": DATE, "type": "morning_briefing", "status": "success",
    "summary": "周六休市早报：周五纽约尾盘 3729.7（+1.28%）口径出稿，1 月加息概率升至 82.7%，建议观望；邮件已送达",
})
open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("written", out, "| logs count", len(m["logs"]))
