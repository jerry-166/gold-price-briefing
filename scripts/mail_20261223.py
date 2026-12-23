# -*- coding: utf-8 -*-
"""生成 12-23 早报邮件 HTML。纯 f-string，禁 % 格式化。"""
import json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(BASE, "daily", "2026-12-23.json"), encoding="utf-8"))
OUT = os.path.join(BASE, ".workbuddy", "outbox", "mail-2026-12-23-morning_briefing.html")
NOW = os.environ["NOW"]          # 由 bash `date "+%Y-%m-%d %H:%M"` 传入，不估算
assert NOW.startswith("2026-12-23 ")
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
assert hero == 776.7 and p0["value"] == "776.7", p0["value"]
assert p1["value"] == "778.6" and p2["value"] == "6.71" and p3["value"] == "3601.5"
assert round((3601.47 * 6.7081 / 31.1035) / (3599.32 * 6.7060 / 31.1035) * 100 - 100, 2) == 0.09
assert round((3601.47 / 3599.32 - 1) * 100, 2) == 0.06
assert round((778.55 / 778.27 - 1) * 100, 2) == 0.04
assert round((6.7081 / 6.7060 - 1) * 100, 2) == 0.03
assert "3601.5" in b["trigger"] and "770-773" in b["trigger"] and "761-766" in b["trigger"]

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><body style="margin:0;padding:0;background:#f5f6f8">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f5f6f8;padding:18px 0">
    <tr><td align="center">
      <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="background:#ffffff;border:1px solid #e5e8ee;border-radius:8px">
        <tr><td style="padding:22px 26px 14px 26px;border-bottom:1px solid #eceff3">
          <div style="font-size:19px;font-weight:700;color:#1f2328;line-height:1.5">今日金价早报 · 2026 年 12 月 23 日 周三</div>
          <div style="margin-top:6px;font-size:12px;color:#6b7280;line-height:1.6">生成于 {HHMM} CST（标称 09:00 触发、实际约 09:20，延迟约 20 分钟）。周三正常开盘：伦敦金在 3600 上方弱反抽，09:20 报 3601.47 美元（+0.06%）；积存金 776.7 元/克（+0.09%）；AU9999 778.6（+0.04%）；中间价 6.7081、调贬 21 基点。</div>
          <div style="margin-top:10px;padding:9px 12px;background:#fff6f0;border-left:3px solid #e8a87c;font-size:12px;color:#8a4b1f;line-height:1.75"><b>今天要留意</b>：12-22 金价三连跌、失守 3600，盘中最低 3567.83（11-27 以来最低），纽约收盘 3599.32（-0.54%）；<b>昨天早报 10:43 报的 3613.94 美元（hero 779.2 元/克）是盘中快照，按收盘 3599.32 折算 hero 应为 776.0</b>，别拿昨天的 779.2 直接减今天的 776.7。今晚 21:30 美国 11 月 PCE（整体预期 3.7%、核心 3.3%-3.4%）＋三季度 GDP 终值是短线生死线，1 月加息概率 83%-85%。</div>
        </td></tr>
        <tr><td style="padding:16px 26px 6px 26px">
          <div style="font-size:13px;font-weight:700;color:#1f2328;margin-bottom:8px">一、金价快照</div>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
          {price_rows}
          </table>
          <p style="margin:10px 0 0 0;font-size:12px;color:#6b7280;line-height:1.7">积存金为估算值（伦敦金 3601.47 × 中间价 6.7081 ÷ 31.1035 = {hero:.1f} 元/克），实际以银行挂牌为准。涨跌幅基准：伦敦金对 12-22 纽约收盘 3599.32；AU9999 的 778.6 是 09:20:35 实时价，基准是 12-22 日盘收盘 778.27；中间价 6.7081 对 12-22 的 6.7060 调贬 21 个基点（+0.03%，人民币小幅贬值），使积存金的 +0.09% 比伦敦金本身的 +0.06% 多涨 0.03 个百分点。按中间价折算 776.7，与在岸即期 6.7079 折算的 776.7 几乎一致，比离岸 6.7114 折算的 777.1 低约 0.4 元/克。</p>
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
          <p style="margin:0;font-size:11px;color:#9aa3af;line-height:1.7">数据来源：新浪财经 hf_XAU 与伦敦金日 K、上海黄金交易所、中国外汇交易中心、汇通网、金十数据、华尔街见闻、东方财富网、新浪财经、金投网。本邮件仅供信息参考，不构成投资建议。</p>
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
assert "776.7" in html and "3601.47" in html and "3599.32" in html
assert "779.2" in html

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8", newline="\n").write(html)
lines = html.split("\n")
print("written", OUT)
print("chars", len(html), "lines", len(lines), "maxline", max(len(x) for x in lines))
print("width attr", html.count('width="100%"'), "| pct", html.count("%%"), "| NOW", NOW)
