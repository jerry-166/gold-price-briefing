# -*- coding: utf-8 -*-
"""生成 2027-01-01 早报邮件 HTML。纯 f-string，禁 % 格式化。"""
import json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, "daily", "2027-01-01.json"), encoding="utf-8"))
OUT = os.path.join(BASE, ".workbuddy", "outbox", "mail-2027-01-01-morning_briefing.html")
NOW = os.environ["NOW"]
assert NOW.startswith("2027-01-01 ")
HHMM = NOW.split(" ")[1]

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
p0, p1, p2, p3 = d["prices"]
hero = float(p0["value"])
assert hero == 770.4 and p0["value"] == "770.4", p0["value"]
assert p1["value"] == "768.4" and p2["value"] == "6.70" and p3["value"] == "3577.0"
assert round((3577.028 * 6.6988 / 31.1035) / (3526.396 * 6.6998 / 31.1035) * 100 - 100, 2) == 1.42
assert round((3577.028 / 3526.396 - 1) * 100, 2) == 1.44
assert round((768.36 / 765.53 - 1) * 100, 2) == 0.37
assert round((6.6988 / 6.6998 - 1) * 100, 2) == -0.01
assert "3550-3560" in b["trigger"] and "765-767" in b["trigger"] and "756-759" in b["trigger"]
assert "774-777" in s["trigger"] and "784-788" in s["trigger"] and "746-749" in s["trigger"]

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><body style="margin:0;padding:0;background:#f5f6f8">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f5f6f8;padding:18px 0">
    <tr><td align="center">
      <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="background:#ffffff;border:1px solid #e5e8ee;border-radius:8px">
        <tr><td style="padding:22px 26px 14px 26px;border-bottom:1px solid #eceff3">
          <div style="font-size:19px;font-weight:700;color:#1f2328;line-height:1.5">今日金价早报 · 2027 年 1 月 1 日 周五 · 元旦</div>
          <div style="margin-top:6px;font-size:12px;color:#6b7280;line-height:1.6">生成于 {HHMM} CST（标称 09:00 触发、实际约 10:04，延迟约 64 分钟，未超 360 分钟）。元旦休市：伦敦金、COMEX、上金所与外汇交易中心全休，下面四个价格与涨跌幅<b>整体沿用 12-31 收盘口径</b>，不是今天的新行情。</div>
          <div style="margin-top:10px;padding:9px 12px;background:#fff6f0;border-left:3px solid #e8a87c;font-size:12px;color:#8a4b1f;line-height:1.75"><b>元旦三件事</b>：①12-31 收官日走出深 V——伦敦金早盘探 3509.10（五周低位），纽约尾盘收 <b>3577.03（+1.44%）</b>，全年跌 17.18%、2013 年以来最差，12 月月线四连阴；②12-31 早报 10:25 报的 3534.74（积存金 761.3）是盘中快照，收盘回填后按 6.6988 折算应是 <b>770.4</b>，<b>别拿 761.3 直接减 770.4</b>（会误算成 +1.20%），正确基准是 12-30 收盘折算的 759.6，759.6→770.4 为 +1.42%；③1-4 周一复市，留意跳空：美伊局势没定、美元 107.44、10 年期美债 5.20% 仍压顶。</div>
        </td></tr>
        <tr><td style="padding:16px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">一、金价快照（沿用 12-31 收盘）</div>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
          {price_rows}
          </table>
          <p style="margin:10px 0 0 0;font-size:12px;color:#6b7280;line-height:1.7">积存金为估算值（伦敦金 3577.03 × 中间价 6.6988 ÷ 31.1035 = {hero:.1f} 元/克），实际以银行挂牌为准。涨跌幅基准：伦敦金对 12-30 纽约收盘 3526.40（+1.44%）；AU9999 的 768.4 是 12-31 上金所日盘收盘 768.36，基准 12-30 日盘收盘 765.53（+0.37%）；中间价 6.6988 对 12-30 的 6.6998 调升 10 个基点（人民币升值约 0.015%），使积存金的 +1.42% 比伦敦金本身的 +1.44% 少约 0.02 个百分点。按中间价折算 770.39，比按 12-31 在岸收盘 6.6688 折算的 766.94 高约 3.45 元/克（中间价与即期价差，不是算错）；AU9999 按中间价反推约 3567.6 美元，比伦敦金低 9.4 美元，内盘略贴水。12-31 晚无夜盘、今天元旦休市，1-4 复市。</p>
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
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">四、买卖时机（元旦休市，先照此计划等 1-4 复市）</div>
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
          <p style="margin:0;font-size:11px;color:#9aa3af;line-height:1.7">数据来源：新浪财经 hf_XAU 与伦敦金日 K、上海黄金交易所、中国外汇交易中心、金投网、东方财富网、中国经济网、证券时报网、第一财经、新华网。本邮件仅供信息参考，不构成投资建议。</p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body></html>
"""

assert "%%" not in html, "字面双百分号"
assert "\ufffd" not in html, "U+FFFD"
assert 'width="100%"' in html
assert "width:100%" not in html, "CSS 百分比宽度"
assert re.search(r"\d:\d[xX?~]", html) is None, "HH:MM 掩码"
assert "770.4" in html and "3577.03" in html and "3526.40" in html and "761.3" in html
assert "768.4" in html and "768.36" in html and "6.6988" in html

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8", newline="\n").write(html)
lines = html.split("\n")
print("written", OUT)
print("chars", len(html), "lines", len(lines), "maxline", max(len(x) for x in lines))
print("width attr", html.count('width="100%"'), "| pct", html.count("%%"), "| NOW", NOW)
