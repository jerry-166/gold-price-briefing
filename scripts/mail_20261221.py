# -*- coding: utf-8 -*-
"""生成 12-21 早报邮件 HTML。纯 f-string，禁 % 格式化。"""
import json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, "daily", "2026-12-21.json"), encoding="utf-8"))
OUT = os.path.join(BASE, ".workbuddy", "outbox", "mail-2026-12-21-morning_briefing.html")
NOW = os.environ.get("NOW", "2026-12-21 11:14")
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
assert hero == 786.9 and p0["value"] == "786.9", p0["value"]
assert p1["value"] == "788.0" and p2["value"] == "6.71" and p3["value"] == "3648.6"
assert round((3648.6 * 6.7083 / 31.1035) / (3658.02 * 6.7060 / 31.1035) * 100 - 100, 2) == -0.22, hero
assert round((788.0 / 792.82 - 1) * 100, 2) == -0.61
assert round((3648.6 / 3658.02 - 1) * 100, 2) == -0.26
assert round((6.7083 / 6.7060 - 1) * 100, 2) == 0.03

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><body style="margin:0;padding:0;background:#f5f6f8">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f5f6f8;padding:18px 0">
    <tr><td align="center">
      <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="background:#ffffff;border:1px solid #e5e8ee;border-radius:8px">
        <tr><td style="padding:22px 26px 14px 26px;border-bottom:1px solid #eceff3">
          <div style="font-size:19px;font-weight:700;color:#1f2328;line-height:1.5">今日金价早报 · 2026 年 12 月 21 日 周一</div>
          <div style="margin-top:6px;font-size:12px;color:#6b7280;line-height:1.6">生成于 {HHMM} CST（标称 09:00 触发、实际约 11:03，延迟约 123 分钟）。周一正常开盘：伦敦金早盘冲高 3689.74 后倒跌回 3648.60（-0.26%）；积存金 786.9 元/克（-0.22%）；AU9999 788.0（-0.61%）；中间价 6.7083、调贬 23 基点。</div>
          <div style="margin-top:10px;padding:9px 12px;background:#fff6f0;border-left:3px solid #e8a87c;font-size:12px;color:#8a4b1f;line-height:1.75"><b>今天要留意</b>：早盘 06:00 高开 3660.19、一度冲到 3689.74（+0.87%），但美元重新站稳 106.3 附近、1 月加息概率 83.8%，10 点后涨幅全部回吐——典型的「亚盘冲高、欧美未接力」。周末红海升级（胡塞袭沙特吉达港、吉赞港与输油泵站）只带来开盘脉冲，油价涨破 81/88 美元反而强化了加息定价（油涨金弱）。周三 21:30 美国 11 月 PCE 是圣诞前最后一刀，核心预期 3.3%。</div>
        </td></tr>
        <tr><td style="padding:16px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">一、金价快照</div>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
          {price_rows}
          </table>
          <p style="margin:10px 0 0 0;font-size:12px;color:#6b7280;line-height:1.7">积存金为估算值（伦敦金 3648.60 × 中间价 6.7083 ÷ 31.1035 = {hero:.1f} 元/克），实际以银行挂牌为准。涨跌幅基准：伦敦金对 12-18 纽约收盘 3658.02；AU9999 的 788.0 是 12-21 日盘 11:06 实时价（12-18 夜盘 792.00 归属今日），基准是 12-18 日盘收盘 792.82；中间价 6.7083 对 12-18 的 6.7060 调贬 23 个基点（+0.03%）。人民币小幅走弱，使积存金的 -0.22% 比伦敦金本身的 -0.26% 少跌 0.03 个百分点；按中间价折算比按在岸即期 6.7052 折算的 786.6 高 0.4 元/克，与离岸 6.7104 折算的 787.2 只差 0.2 元/克，中间价与即期已基本并轨。</p>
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
          <p style="margin:0;font-size:11px;color:#9aa3af;line-height:1.7">数据来源：新浪财经 hf_XAU 与伦敦金日 K、上海黄金交易所、中国外汇交易中心、汇通网、环球网（央视新闻）、新华财经、东方财富网、同花顺财经、中国人民银行。本邮件仅供信息参考，不构成投资建议。</p>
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
assert "786.9" in html and "3648.60" in html

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8", newline="\n").write(html)
lines = html.split("\n")
print("written", OUT)
print("chars", len(html), "lines", len(lines), "maxline", max(len(x) for x in lines))
print("width attr", html.count('width="100%"'), "| pct", html.count("%%"), "| NOW", NOW)
