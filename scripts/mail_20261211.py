# -*- coding: utf-8 -*-
"""生成 12-11 早报邮件 HTML（纯 f-string，禁 % 格式化）。"""
import json, os
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, "daily", "2026-12-11.json"), encoding="utf-8"))
OUT = os.path.join(BASE, ".workbuddy", "outbox", "mail-2026-12-11-morning_briefing.html")

UP = "#c0392b"
DOWN = "#1e8449"


def arrow(ch):
    if ch > 0:
        return "▲", UP
    if ch < 0:
        return "▼", DOWN
    return "—", "#6b7280"


rows = []
for p in d["prices"]:
    sym, col = arrow(p["change"])
    pct = f"{p['change']:+.2f}%" if p["change"] else "0.00%"
    rows.append(
        f'<tr><td style="padding:8px 10px;border-bottom:1px solid #eceff3;'
        f'color:#1f2328;font-size:14px">{p["label"]}</td>'
        f'<td style="padding:8px 10px;border-bottom:1px solid #eceff3;color:#1f2328;'
        f'font-size:15px;font-weight:700;text-align:right">{p["value"]}'
        f'<span style="font-size:11px;color:#6b7280;font-weight:400"> {p["unit"]}</span></td>'
        f'<td style="padding:8px 10px;border-bottom:1px solid #eceff3;color:{col};'
        f'font-size:13px;text-align:right;white-space:nowrap">{sym} {pct}</td></tr>'
    )
price_rows = "\n          ".join(rows)

news_blocks = []
for n in d["news"]:
    news_blocks.append(
        f'<p style="margin:0 0 6px 0;font-size:14px;font-weight:700;color:#1f2328;line-height:1.55">'
        f'<span style="display:inline-block;padding:1px 6px;margin-right:6px;border-radius:3px;'
        f'background:#f1f5f9;color:#475569;font-size:11px;font-weight:400">{n["tag"]}</span>'
        f'{n["title"]}</p>\n'
        f'        <p style="margin:0 0 16px 0;font-size:13px;color:#374151;line-height:1.75">'
        f'{n["explain"]}</p>'
    )
news_html = "\n        ".join(news_blocks)

t = d["trend"]
label = {"hold": "持有", "buy": "买入", "watch": "观望"}[t["action"]]


def trend_row(name, text):
    return (
        f'<tr><td style="padding:6px 10px;font-size:13px;color:#6b7280;white-space:nowrap;'
        f'vertical-align:top">{name}</td><td style="padding:6px 10px;font-size:13px;'
        f'color:#1f2328;line-height:1.7">{text}</td></tr>'
    )


b, s = d["plan"]["buy"], d["plan"]["sell"]
NOW = datetime.now().strftime("%H:%M")

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><body style="margin:0;padding:0;background:#f5f6f8">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f5f6f8;padding:18px 0">
    <tr><td align="center">
      <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="background:#ffffff;border:1px solid #e5e8ee;border-radius:8px">
        <tr><td style="padding:22px 26px 14px 26px;border-bottom:1px solid #eceff3">
          <div style="font-size:19px;font-weight:700;color:#1f2328;line-height:1.5">今日金价早报 · 2026 年 12 月 11 日 周五</div>
          <div style="margin-top:6px;font-size:12px;color:#6b7280;line-height:1.6">生成于 {NOW} CST。11 月 CPI 核心同比反升到 2.9%，降息幻想被打掉，金价一夜跌 3.91% 砸穿 3700、最低 3681.68；今晨亚市继续下探 3641 后被欧盘拉起近 90 美元，现报 3731.4（+1.32%）。</div>
          <div style="margin-top:10px;padding:9px 12px;background:#fff8f0;border-left:3px solid #f0b27a;font-size:12px;color:#8a5a2b;line-height:1.7"><b>延迟交付说明</b>：本期标称 09:00，实际生成于 {NOW}，延迟约 11 小时。此时国内已收盘、外盘已走完一整天，所以价格是晚间实时口径——AU9999 表内 800.5 为夜盘读数（夜盘归属 12-14），官方 12-11 日盘收盘跌 2.59%（789.99），两个数都对，详见下文说明。</div>
        </td></tr>
        <tr><td style="padding:16px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">一、金价快照</div>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
          {price_rows}
          </table>
          <p style="margin:10px 0 0 0;font-size:12px;color:#6b7280;line-height:1.7">积存金为估算值（伦敦金 3731.40 × 中间价 6.7088 ÷ 31.1035 = 804.8 元/克），实际以银行挂牌为准。涨跌幅基准是 12-10 纽约真实收盘 3682.70（折算 793.9 元/克）。<b>注意</b>：昨天早报的 810.5 是 12-10 上午 10:12 的快照（对应 3759.68），当天收盘实际砸到 3682.70，别拿 810.5 减今天的 804.8，那样会误得 -0.7%，真实是涨 1.38%。</p>
        </td></tr>
        <tr><td style="padding:14px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:10px">二、昨夜今晨大事</div>
        {news_html}
        </td></tr>
        <tr><td style="padding:6px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">三、趋势判断（当前建议：{label}）</div>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#fafbfc;border:1px solid #eef1f5;border-radius:6px">
          {trend_row("短期", t["short"])}
          {trend_row("中期", t["mid"])}
          {trend_row("长期", t["long"])}
          </table>
        </td></tr>
        <tr><td style="padding:14px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">四、买卖时机</div>
          <p style="margin:0 0 8px 0;font-size:13px;color:#1f2328;line-height:1.75"><span style="color:{UP};font-weight:700">买入</span>　{b["trigger"]}</p>
          <p style="margin:0 0 4px 0;font-size:12px;color:#6b7280;line-height:1.7">参考价位：{b["price"]}</p>
          <p style="margin:0 0 12px 0;font-size:12px;color:#6b7280;line-height:1.7">理由：{b["reason"]}</p>
          <p style="margin:0 0 8px 0;font-size:13px;color:#1f2328;line-height:1.75"><span style="color:{DOWN};font-weight:700">卖出</span>　{s["trigger"]}</p>
          <p style="margin:0 0 4px 0;font-size:12px;color:#6b7280;line-height:1.7">参考价位：{s["price"]}</p>
          <p style="margin:0 0 12px 0;font-size:12px;color:#6b7280;line-height:1.7">理由：{s["reason"]}</p>
          <p style="margin:0;padding:10px 12px;background:#fff8f0;border-left:3px solid #f0b27a;font-size:12px;color:#8a5a2b;line-height:1.7">{d["plan"]["note"]}</p>
        </td></tr>
        <tr><td style="padding:14px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">五、今日学一招：{d["teach"]["title"]}</div>
          <div style="font-size:13px;color:#374151;line-height:1.8">{d["teach"]["body"]}</div>
        </td></tr>
        <tr><td style="padding:16px 26px 22px 26px;border-top:1px solid #eceff3">
          <p style="margin:0 0 6px 0;font-size:12px;color:#6b7280;line-height:1.7">完整版（含 30 日走势图、知识点、买卖计划）：<a href="https://jerry-166.github.io/gold-price-briefing/" style="color:#2563eb;text-decoration:none">jerry-166.github.io/gold-price-briefing</a></p>
          <p style="margin:0;font-size:11px;color:#9aa3af;line-height:1.7">数据来源：新浪财经 hf_XAU、上海黄金交易所延时行情、中国外汇交易中心、中国金融信息网、金十数据、证券之星。本邮件仅供信息参考，不构成投资建议。</p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body></html>
"""

assert "%%" not in html, "字面双百分号"
assert "\ufffd" not in html, "U+FFFD"
assert 'width="100%"' in html
assert "width:100%" not in html, "CSS 百分比宽度（BUG-017 高发点）"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8", newline="\n").write(html)
lines = html.split("\n")
print("written", OUT)
print("chars", len(html), "lines", len(lines), "maxline", max(len(x) for x in lines))
print("width attr", html.count('width="100%"'), "| pct", html.count("%%"))
