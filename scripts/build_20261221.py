# -*- coding: utf-8 -*-
"""构建 2026-12-21（周一）早报 JSON。纯 f-string，禁 % 格式化；产物级门禁 assert。
周一正常开盘：伦敦金/AU9999/中间价全部为 12-21 实时或当日值；
图表常规日更丢 11-21、补 12-21，events 索引 -1。"""
import json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = json.load(open(os.path.join(BASE, "daily", "2026-12-20.json"), encoding="utf-8"))
QRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "q_20261221.txt"), encoding="utf-8").read()
KRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "k_xau_20261221.txt"), encoding="utf-8").read()


def parse(prefix):
    m = re.search(r'var hq_str_%s="([^"]*)"' % prefix, QRAW)
    assert m, "quote missing " + prefix
    return m.group(1).split(",")


qx = parse("hf_XAU")
qa = parse("gds_AU9999")
qt = parse("gds_AUTD")
qu = parse("USDCNY")
qc = parse("fx_susdcnh")
qd = parse("DINIW")
for arr in (qx, qa, qt):
    assert arr[12] == "2026-12-21", arr[12]

XAU = float(qx[0]); XAU_PREV = float(qx[7]); XAU_OPEN = float(qx[8])
XAU_HIGH = float(qx[4]); XAU_LOW = float(qx[5]); XQ_TIME = qx[6]
assert XQ_TIME == "11:05:00", XQ_TIME

mk = re.search(r'var _XAU=\(\[(.*)\]\);', KRAW, re.S)
KARR = json.loads("[" + mk.group(1) + "]")
KD = {r["date"]: r for r in KARR}
k21 = KD["2026-12-21"]; k18 = KD["2026-12-18"]
assert abs(float(k18["close"]) - XAU_PREV) < 1e-6
assert abs(float(k21["high"]) - XAU_HIGH) < 1e-6 and abs(float(k21["low"]) - XAU_LOW) < 1e-6
assert abs(float(k21["open"]) - XAU_OPEN) < 1e-6

AU = float(qa[0]); AU_PREV = float(qa[7]); AU_OPEN = float(qa[8])
AU_HIGH = float(qa[4]); AU_LOW = float(qa[5]); AQ_TIME = qa[6]
assert AQ_TIME == "11:06:00", AQ_TIME
TD = float(qt[0]); TD_PREV = float(qt[7]); TQ_TIME = qt[6]

RATE = 6.7083       # 12-21 中间价（12-18 为 6.7060，调贬 23 基点）
FXP = 6.7060
CNY_ON = float(qu[1])   # 6.7052 在岸即期 11:05
CNH = float(qc[1])      # 6.7104 离岸 11:06
DXY = float(qd[1])      # 106.3438
X18_CLOSE = 3658.02
AU18_CLOSE = 792.82
TD18_CLOSE = 792.68
X18_HIGH = 3712.34
X16_LOW = 3613.44
X18_LOW = 3627.87
DATE = "2026-12-21"
NOW = os.environ.get("NOW", "2026-12-21 11:12")
assert NOW.startswith("2026-12-21 ")


def cny(usd, r=None):
    return usd * (r if r else RATE) / 31.1035


def y(usd):
    return int(round(cny(usd)))


def pair(a, b):
    return f"{a}-{b} 美元（约 {y(a)}-{y(b)} 元/克）"


p_buy1 = pair(3613, 3628)
p_buy2 = pair(3570, 3585)
p_sell1 = pair(3680, 3690)
p_sell2 = pair(3710, 3720)
p_stop = pair(3595, 3600)
assert p_buy1 == "3613-3628 美元（约 779-782 元/克）", p_buy1
assert p_buy2 == "3570-3585 美元（约 770-773 元/克）", p_buy2
assert p_sell1 == "3680-3690 美元（约 794-796 元/克）", p_sell1
assert p_sell2 == "3710-3720 美元（约 800-802 元/克）", p_sell2
assert p_stop == "3595-3600 美元（约 775-776 元/克）", p_stop

HERO = cny(XAU)
HERO_PREV = cny(XAU_PREV, FXP)
HERO_CHG = (HERO / HERO_PREV - 1) * 100
XAU_CHG = (XAU / XAU_PREV - 1) * 100
AU_CHG = (AU / AU_PREV - 1) * 100
TD_CHG = (TD / TD_PREV - 1) * 100
FX_CHG = (RATE / FXP - 1) * 100
AMP = (XAU_HIGH - XAU_LOW) / XAU_PREV * 100
HI_PCT = (XAU_HIGH / XAU_PREV - 1) * 100
OPEN_GAP = XAU_OPEN - XAU_PREV
XAU_DIFF = XAU - XAU_PREV
AU_DIFF = AU - AU_PREV
ON_CNY = cny(XAU, CNY_ON)
CNH_CNY = cny(XAU, CNH)
ON_DISC = HERO - ON_CNY
CNH_DISC = CNH_CNY - HERO
HERO_PP = abs(HERO_CHG - XAU_CHG)
AU_DISC = AU - HERO
AU_OVER = AU * 31.1035 / RATE - XAU

assert round(HERO, 1) == 786.9, HERO
assert round(HERO_PREV, 1) == 788.7, HERO_PREV
assert round(HERO_CHG, 2) == -0.22, HERO_CHG
assert round(XAU_CHG, 2) == -0.26, XAU_CHG
assert round(AU_CHG, 2) == -0.61, AU_CHG
assert round(TD_CHG, 2) == -0.57, TD_CHG
assert round(FX_CHG, 2) == 0.03, FX_CHG
assert round((RATE - FXP) * 10000) == 23
assert round(AMP, 2) == 1.23, AMP
assert round(HI_PCT, 2) == 0.87, HI_PCT
assert round(OPEN_GAP, 2) == 2.17, OPEN_GAP
assert round(XAU_DIFF, 2) == -9.42, XAU_DIFF
assert round(AU_DIFF, 2) == -4.8, AU_DIFF
assert round(ON_DISC, 1) == 0.4, ON_DISC
assert round(CNH_DISC, 1) == 0.2, CNH_DISC
assert round(HERO_PP, 2) == 0.03, HERO_PP
assert round(AU_DISC, 1) == 1.1, AU_DISC
assert round(AU_OVER, 1) == 5.1, AU_OVER
assert 3640 < XAU < 3660 and 3640 < XAU_PREV < 3670
assert 787 < AU < 790 and 792 < AU_PREV < 793.5
assert abs(CNY_ON - 6.7052) < 1e-6 and abs(CNH - 6.7104) < 1e-6
assert 106.2 < DXY < 106.5
assert abs(ON_CNY - HERO) < 0.6 and abs(CNH_CNY - HERO) < 0.6

for usd, exp in [(3613, 779), (3628, 782), (3570, 770), (3585, 773),
                 (3680, 794), (3690, 796), (3710, 800), (3720, 802),
                 (3595, 775), (3600, 776), (3700, 798), (3747, 808),
                 (3613.44, 779), (3627.87, 782), (3712.34, 801)]:
    assert y(usd) == exp, (usd, y(usd), cny(usd), exp)

hero_note = (
    f"实际以银行挂牌为准。口径三层：①今天周一正常开盘——国际现货盘 06:00 重开、上金所 09:00 开盘、中间价 09:15 已发布；"
    f"伦敦金今开 {XAU_OPEN:.2f}、早盘冲高 {XAU_HIGH:.2f} 后回落，{XQ_TIME[:5]} 报 {XAU:.2f}；昨收基准是 12-18 纽约收盘 "
    f"{XAU_PREV:.2f}（按 12-18 中间价 {FXP:.4f} 折算 {HERO_PREV:.1f} 元/克），以今天中间价 {RATE:.4f} 折算报 {HERO:.1f}，"
    f"{HERO_CHG:.2f}% 就是这么来的。②汇率：中间价 {RATE:.4f} 比 12-18 的 {FXP:.4f} 调贬 23 个基点（{FX_CHG:+.2f}%），"
    f"人民币走弱使 hero 的 {HERO_CHG:.2f}% 比伦敦金本身的 {XAU_CHG:.2f}% 少跌 {HERO_PP:.2f} 个百分点。③按中间价折算 "
    f"{HERO:.1f}，比按在岸即期 {CNY_ON:.4f} 折算的 {ON_CNY:.1f} 高约 {ON_DISC:.1f} 元/克，比按离岸 {CNH:.4f} 折算的 "
    f"{CNH_CNY:.1f} 低约 {CNH_DISC:.1f} 元/克——中间价与即期已并轨，折算差只有几毛，不像月初差 4-5 元。"
)

advice = (
    f"亚市冲高 {XAU_HIGH:.1f} 后倒跌回 {XAU:.1f}（{XAU_CHG:.2f}%）。买：{p_buy1} 试仓、{p_buy2} 加仓；"
    f"卖：{p_sell1} 减仓、{p_sell2} 止盈，跌破 {p_stop} 止损。仅供参考。"
)
assert 175 <= len(advice) <= 200, len(advice)
for token in ("3613-3628", "3570-3585", "3680-3690", "3710-3720", "3595-3600"):
    assert token in advice, token

# ---- 图表滚动：常规日更，丢 11-21，补 12-21，events 索引 -1 ----
labels = PREV["chart"]["labels"][1:] + ["12-21"]
vals = list(PREV["chart"]["values"][1:])
assert len(vals) == 29 and len(labels) == 30
assert labels[0] == "11-22" and labels[-2] == "12-20" and labels[-1] == "12-21"
assert vals[0] == 3534.6 and vals[-1] == 3658.02, (vals[0], vals[-1])
values = vals + [round(XAU, 2)]
assert len(labels) == len(values) == 30
assert values[24] == 3658.0 and values[25] == 3694.65 and values[26] == 3658.02
assert values[27] == 3658.02 and values[28] == 3658.02 and values[29] == 3648.6, values[-4:]

events = []
for e in PREV["chart"]["events"]:
    ni = e["index"] - 1
    if ni < 0:
        continue
    events.append({"index": ni, "date": e["date"], "text": e["text"]})
assert len(events) == 29 and events[0]["index"] == 0 and events[-1]["index"] == 28
assert events[-1]["date"] == "12-20"

events.append({
    "index": 29,
    "date": "12-21",
    "text": (
        f"12-21 周一 06:00 国际现货盘重开，今开 {XAU_OPEN:.2f}（较 12-18 纽约收盘 {XAU_PREV:.2f} 高开 {OPEN_GAP:.2f} 美元），"
        f"亚市早盘冲高 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%）、随后一路回落至 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（{XAU_DIFF:+.2f}／"
        f"{XAU_CHG:+.2f}%），日内振幅 {AMP:.2f}%。驱动：①美元早盘小幅回落后重新站稳 106.3 附近（上周收 106.29，周线八连涨、"
        "创 2023 年 7 月以来最长），CME 定价 1 月 27 日加息 25bp 概率 83.8%、3 月累计 50bp 58.1%，10 年期美债 4.98%；"
        "②周末红海升级——胡塞 12-20 晚称袭击沙特天然气公司、吉达港、吉赞港（含海上平台）与利雅得东西输油管线 5 号泵站，"
        "油价涨破 81/88 美元，但只带来开盘脉冲：油价涨→通胀预期难降→反而强化加息定价，金价 10 点后把涨幅全部回吐，"
        "典型的「油涨金弱」；③机构（中金财富期货、国投期货、光大期货）一致称高利率＋高美元下震荡偏弱，光大称像在「耐心」"
        f"等加息利空落地，本周看 12-23 21:30 PCE。国内：Au99.99 日盘 09:00 开 792.00、09:01 冲高 796.00 后回落，{AQ_TIME} "
        f"报 {AU:.2f}（{AU_CHG:+.2f}%，基准 12-18 日盘收 {AU18_CLOSE:.2f}；12-18 夜盘 792.00 归属今日），黄金 T+D {TD:.2f}"
        f"（{TD_CHG:+.2f}%，昨结 {TD_PREV:.2f}）；中间价 {RATE:.4f}（调贬 23 基点），12 月 LPR 1 年期 3.0%、5 年期以上 3.5% "
        "均不变。注：本点为 11:05 盘中实时价，次日早报按收盘回填。"
    ),
})
assert len(events) == 30
assert [e["index"] for e in events] == list(range(30))
for e in events:
    assert labels[e["index"]] == e["date"], (e["index"], e["date"], labels[e["index"]])

brief = {
    "_meta": {
        "updated": (
            f"{NOW} CST（周一正常开盘：伦敦金 06:00 重开、上金所 09:00 开盘，价格为 11:05-11:06 盘中实时口径；"
            "标称 09:00 触发、实际约 11:03 触发，延迟约 123 分钟（<360 分钟，未触发票延迟标注）；"
            f"伦敦金 {XAU:.2f}（{XAU_CHG:.2f}%）、hero {HERO:.1f}（{HERO_CHG:.2f}%）、AU9999 {AU:.1f}（{AU_CHG:.2f}%）、"
            f"中间价 {RATE:.4f}（调贬 23 基点）；updateTime 固定 09:00）"
        ),
        "dataSources": [
            {"name": "新浪财经 伦敦金日K与外汇行情", "url": "https://finance.sina.com.cn"},
            {"name": "上海黄金交易所", "url": "https://www.sge.com.cn"},
            {"name": "中国外汇交易中心", "url": "https://www.chinamoney.org.cn"},
            {"name": "汇通网", "url": "https://gold.fx678.com"},
            {"name": "环球网（央视新闻）", "url": "https://mil.huanqiu.com"},
            {"name": "新华财经（中国金融信息网）", "url": "https://www.cnfin.com"},
            {"name": "东方财富网", "url": "https://finance.eastmoney.com"},
            {"name": "同花顺财经", "url": "https://www.10jqka.com.cn"},
            {"name": "中国人民银行", "url": "https://www.pbc.gov.cn"},
        ],
    },
    "date": DATE,
    "weekday": "周一",
    "title": "今日金价早报",
    "updateTime": "09:00",
    "prices": [
        {
            "label": "招行积存金买入价",
            "value": f"{HERO:.1f}",
            "unit": "¥/克",
            "change": round(HERO_CHG, 2),
            "hero": True,
            "source": (
                f"估算：伦敦金×中间价÷31.1035（{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}）。周一 06:00 国际盘重开，"
                f"今开 {XAU_OPEN:.2f}、高 {XAU_HIGH:.2f}、低 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（{XAU_CHG:.2f}%），"
                "为盘中实时口径、非收盘价"
            ),
            "note": hero_note,
        },
        {
            "label": "上海金 AU9999",
            "value": f"{AU:.1f}",
            "unit": "¥/克",
            "change": round(AU_CHG, 2),
            "source": (
                f"上海黄金交易所：12-21 交易日的夜盘段为 12-18 20:00 至 12-19 02:30（开 799.00／高 799.00／低 783.00／收 "
                f"792.00，夜盘归属 12-21 周一）；今日日盘 09:00 开 792.00、09:01 冲高 796.00 后一路回落，{AQ_TIME} 报 {AU:.2f}"
                f"（SGE 官方分时 11:04 报 788.16），较 12-18 日盘收盘 {AU18_CLOSE:.2f} 跌 {abs(AU_DIFF):.2f}／{AU_CHG:.2f}%；"
                f"12-18 日盘收 {AU18_CLOSE:.2f}（-0.58%，对 12-17 的 797.47）。黄金 T+D {TQ_TIME} 报 {TD:.2f}（昨结 {TD_PREV:.2f}，"
                f"{TD_CHG:.2f}%；12-18 日盘收 {TD18_CLOSE:.2f}）。交叉：AU9999 {AU:.2f} 比按伦敦金 {XAU:.2f}×中间价 {RATE:.4f} "
                f"折算的 {HERO:.1f} 高约 {AU_DISC:.1f} 元/克（折外盘约 {AU * 31.1035 / RATE:.1f} 美元，比 {XQ_TIME[:5]} 报价高约 "
                f"{AU_OVER:.1f} 美元），内盘略偏强、属日内价差；夜盘低点 783.00 大致对应外盘 12-18 美盘低点 3627.87。"
            ),
        },
        {
            "label": "美元汇率",
            "value": f"{RATE:.2f}",
            "unit": "USD/CNY",
            "change": round(FX_CHG, 2),
            "source": (
                f"中国外汇交易中心 12-21 中间价 {RATE:.4f}（较 12-18 的 {FXP:.4f} 调贬 23 个基点，人民币小幅走弱；中新网、"
                f"中国经济网、新华网三源一致）；12-21 在岸即期 11:05 报 {CNY_ON:.4f}（开 6.7056、高 6.7081、低 6.7039）、"
                f"离岸 {CNH:.4f}（11:06）。涨跌幅 {FX_CHG:+.2f}%＝{RATE:.4f}／{FXP:.4f}-1：人民币贬值会抬高以人民币计价的"
                f"黄金折算价，方向上与金价相反，所以 hero 的 {HERO_CHG:.2f}% 比伦敦金本身的 {XAU_CHG:.2f}% 少跌 "
                f"{HERO_PP:.2f} 个百分点。"
            ),
        },
        {
            "label": "伦敦金 XAUUSD",
            "value": f"{XAU:.1f}",
            "unit": "$/盎司",
            "change": round(XAU_CHG, 2),
            "source": (
                f"新浪财经 hf_XAU 与伦敦金日 K：12-21 周一 06:00 国际现货盘重开，今开 {XAU_OPEN:.2f}（较 12-18 纽约收盘 "
                f"{XAU_PREV:.2f} 高开 {OPEN_GAP:.2f} 美元）、亚市早盘冲高 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%）、随后单边回落至 "
                f"{XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（跌 {abs(XAU_DIFF):.2f} 美元／{XAU_CHG:.2f}%），日内振幅 {AMP:.2f}%；"
                "新浪伦敦金日 K 12-21 实时栏同步显示开 3660.19／高 3689.74／低 3644.81。昨收基准 3658.02（12-18 纽约收盘，"
                "-0.99%，周线两连阴 -1.92%）。交叉源：汇通网 09:42 报 3680 附近（+0.3%）、金投网分时 3648.33（-0.25%），"
                "时点不同不矛盾。旁证：美元指数 106.34（日内微跌，上周收 106.29、周线八连涨创 2023 年 7 月以来最长，汇通"
                "口径上周收 106.47）、10 年期美债 4.98%、2 年期 4.81%、现货白银一度触及 43.38（日内 +1.2%）、WTI 81 美元"
                "附近／布伦特 88 美元上方（今日亚市）。本周关键：12-23 21:30 美国 11 月 PCE 与三季度 GDP 终值。"
            ),
        },
    ],
    "news": [
        {
            "tag": "美元与加息",
            "tagType": "fed",
            "title": "亚市冲高 3689.7 后倒跌回 3648.6：1 月加息概率 83.8%，强美元与鹰派仍是主锚",
            "explain": (
                "12-21 周一 06:00 国际盘重开，金价高开 3660.19、早盘一度冲高 3689.74（+0.87%）→ 但美元只是早盘小幅回落后"
                "又重新站稳 106.3 附近（上周收 106.29，周线八连涨、创 2023 年 7 月以来最长）→ CME 定价 1 月 27 日加息 "
                "25bp 概率 83.8%、维持不变仅 16.2%，到 3 月累计加息 50bp 概率 58.1% → 10 年期美债 4.98%、2 年期 4.81%，"
                "无息黄金的持有成本居高不下 → 冲高没有欧美盘接力，金价回落到 3648.60（-0.26%），日内高低点 3689.74／"
                "3644.81；中金财富期货、国投期货口径一致：高利率＋高美元下黄金震荡偏弱，本周看 12-23 PCE。"
            ),
            "source": "汇通网",
            "url": "https://gold.fx678.com/content/202612210942319069.shtml",
        },
        {
            "tag": "地缘与油价",
            "tagType": "geo",
            "title": "胡塞周末连袭沙特吉达港、吉赞港与输油泵站，油价涨破 81/88 美元，金价却没跟涨",
            "explain": (
                "12-19 晚胡塞武装警告沙特吉达港及红海沿岸所有港口都将成为打击目标 → 12-20 晚声明实施三次行动：沙特天然气"
                "公司与吉达港、吉赞港（含海上平台）、利雅得东西输油管线 5 号泵站，沙特主导多国联军证实吉赞海上平台遇袭 "
                "→ 油价应声走高：WTI 站上 81 美元、布伦特站上 88 美元（上周 WTI 周涨约 5.3%、布油约 6.2%）→ 但金价只在"
                "高开时象征性冲了一下就回落，呈现「油涨金弱」：油价涨→通胀预期难降→反而强化加息定价，避险资金又被美元"
                "吸走 → 对普通投资者：紧缩周期里地缘消息对金价的拉升常常只有几小时，别拿新闻标题去追多。"
            ),
            "source": "环球网（央视新闻）",
            "url": "https://mil.huanqiu.com/article/4UVrhAHQuIh",
        },
        {
            "tag": "本周日历",
            "tagType": "data",
            "title": "圣诞周只有 3 个半交易日：周三 21:30 美国 11 月 PCE＋三季度 GDP 终值同发，核心预期 3.3%",
            "explain": (
                "本周因圣诞缩短：12-22 美国 12 月谘商会消费者信心、里士满联储制造业指数 → 12-23 21:30 美国 11 月 PCE"
                "（预期同比 3.7%、前值 3.8%）与核心 PCE（预期 3.3%、与前值持平，野村等机构预测中值 3.4%）＋三季度 GDP "
                "终值（预期 4.3%）＋耐用品订单＋新屋销售同发 → 12-24 美股提前收市（北京时间 12-25 02:00，CME 贵金属 "
                "02:45 结束）、12-25 圣诞休市，成交变薄、波动被放大 → 三种剧本：核心高于 3.3%→加息定价强化，先考验 "
                "3613；明显低于 3.3%→才有机会收复 3680-3700；接近预期→3613-3690 磨到元旦。"
            ),
            "source": "新华财经（中国金融信息网）",
            "url": "https://www.cnfin.com/dz-lb/detail/20261221/4511628_1.html",
        },
        {
            "tag": "机构观点",
            "tagType": "data",
            "title": "机构看金市 12-21：光大喊「耐心等加息利空落地」，StoneX 说可能先跌破 3453 洗盘",
            "explain": (
                "中金财富期货：美元强是金价弱的主因，但美元指数定价已超过利差隐含水平，要等 AI 基建类滞胀特征兑现才会转向 "
                "→ 国投期货：美伊谈判停滞、多位官员放鹰，强美元＋美债收益率压制下贵金属弱势难逆转 → 光大期货：市场已初步"
                "定价未来两次加息，缺乏新利空催化，黄金更像在「耐心」等加息利空落地，不急于抄底但追空风险也大 → StoneX："
                "可能再创一个低于 3453 的低点、洗掉低位多头止损，之后更可能漫长横盘 → 分歧极大：FxPro 看 3200-3300，道富"
                "看 2027 年初 3500-4000、下半年 65% 概率反弹到 4500-5000，EverBank 看 2027 下半年回到 5000 附近。"
            ),
            "source": "东方财富网",
            "url": "https://finance.eastmoney.com/a/202612213960073914.html",
        },
        {
            "tag": "国内数据",
            "tagType": "data",
            "title": "12 月 LPR 按兵不动：1 年期 3.0%、5 年期以上 3.5%，均与上月持平",
            "explain": (
                "12-21 09:00 央行授权全国银行间同业拆借中心公布 12 月 LPR：1 年期 3.0%、5 年期以上 3.5%，均与上月持平 "
                "→ 国内贷款定价没动，中美利差劣势没变 → 同一天中间价 6.7083 调贬 23 个基点，在岸即期 6.7052、离岸 "
                "6.7104，人民币对美元小幅走弱 → 对金价的影响是间接的：人民币弱一点，按中间价折算的积存金（786.9）会比"
                "按即期折算的（786.6）略高，但只差 0.4 元/克，不是主要矛盾。"
            ),
            "source": "中国人民银行",
            "url": "https://www.pbc.gov.cn/zhengcehuobisi/125207/125213/125440/3876551/2026122108221324472/index.html",
        },
    ],
    "trend": {
        "short": (
            f"周一亚市冲高 {XAU_HIGH:.2f} 后倒跌回 {XAU:.2f}（{XAU_CHG:.2f}%），3680-3690 未站稳；3613-3628 双底带仍是关键，"
            "PCE 前弱势震荡"
        ),
        "shortVal": -1,
        "mid": "偏空：1 月加息概率 83.8%、3 月累计 50bp 58.1%，美元周线八连涨创 2023 年 7 月以来最长、10 年美债 4.98%，实际利率压估值",
        "midVal": -1,
        "long": "偏多：利率已在限制性区间、2027 年加息空间有限，央行连续 25 个月增持、三季度全球央行净购金同比增超四成，道富看 2027 下半年修复",
        "longVal": 1,
        "action": "watch",
        "advice": advice,
    },
    "plan": {
        "buy": {
            "trigger": (
                f"现在 {XAU:.1f} 在 3613-3628 这道两周双底带上方，别追早盘的冲高：等回踩 {p_buy1} 且 1 小时不再创新低，先拿"
                f"三分之一仓位试——12-16 低点 {X16_LOW:.2f}、12-18 低点 {X18_LOW:.2f} 都在这条带上，两次砸到都被买回来；若"
                f"直接跌破 3600，退到 {p_buy2} 等企稳再加，那是 12-02 低点 3576 一带。只有站回 3680 美元（约 {y(3680)} 元/克）"
                "上方，反弹才谈得上升级，否则别追。"
            ),
            "price": "3613-3628 美元/盎司 先试；3570-3585 美元/盎司 加仓",
            "reason": "1 月加息概率 83.8%、美元八连涨、10 年美债 4.98% 还压着，3680 没收复前反弹都是反抽，等前低带不破再买，成本低一档。",
        },
        "sell": {
            "trigger": (
                f"手上还有的，别等深跌：反抽到 {p_sell1} 先减一半——3680 是短线强弱分水岭、3690 是今天早盘冲高的高点，今天"
                f"冲到 {XAU_HIGH:.2f} 就掉头了；若还能冲到 {p_sell2} 再减一档——那是上周五反抽顶 {X18_HIGH:.2f} 一带；如果连"
                f"反抽都没有、直接跌破 {p_stop} 并收在下方，说明 3613 双底也守不住，别扛了，止损离场下看 3550 一带。"
            ),
            "price": "3680-3690 美元/盎司 减仓；3710-3720 美元/盎司 止盈；跌破 3595-3600 美元/盎司 止损",
            "reason": "全球央行同步收紧、美元八连涨还没拐头，12-23 PCE 是下一刀，鹰派没松口前反抽就是减仓窗口。",
        },
        "note": (
            f"价位按 12-21 中间价 {RATE:.4f} 折算（积存金口径同此，实际以银行挂牌为准）。今天周一正常开盘：伦敦金 06:00 "
            "重开、上金所 09:00 开盘、中间价 09:15 已发布；本周圣诞缩短交易：12-22 美国 12 月消费者信心，12-23 21:30 美国 "
            "11 月 PCE＋三季度 GDP 终值，12-24 美股提前收市、12-25 圣诞休市。假期流动性薄、跳空风险大，别重仓过夜。"
            "以上仅供参考，不构成投资建议。"
        ),
    },
    "teach": {
        "title": "为什么亚盘冲高总容易回落？——黄金一天里三个时段的定价权",
        "body": (
            "<ol><li>黄金一天分三段：亚盘（北京时间 06:00-15:30，东京、上海、香港为主，实物买盘和短线资金多、成交量最小）、"
            "欧盘（15:00-21:00，伦敦定盘与机构调仓）、美盘（21:00-次日 05:00，纽约 COMEX 期货与美国数据登场，定价权最大）。</li>"
            f"<li>所以亚盘的急拉常常只是「流动性薄＋实物买盘＋算法追价」，缺少美盘机构接力就容易被反向交易打回：今天 06:00 "
            f"高开 {XAU_OPEN:.2f}、早盘冲到 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%），{XQ_TIME[:5]} 已回到 {XAU:.2f}（{XAU_CHG:.2f}%）；"
            f"上周五 12-18 也是亚盘冲到 {X18_HIGH:.2f}，美盘却砸到 {X18_LOW:.2f}。</li>"
            "<li>看盘提示：亚盘创出的高点先别当成日内高点，要等欧盘 16:00 后和美盘 21:30 后（尤其有数据时）确认；买卖价位"
            "尽量挂在欧美盘更活跃的时段执行，亚盘的假突破概率明显更高。</li></ol>"
        ),
        "source": "新浪财经 hf_XAU 12-21 与 12-18 行情、金投网 12-21、中金在线 12-21",
    },
    "knowledge": [
        {
            "cat": "口径",
            "title": "周一三处重新对表：hero 的 -0.22% 比伦敦金 -0.26% 少跌 0.03 个百分点，是汇率帮的忙",
            "summary": "今天三处基准全换新：伦敦金对 12-18 收盘 3658.02、AU9999 对 12-18 日盘收盘 792.82、中间价对 12-18 的 6.7060 调贬 23 基点；hero 用今天中间价折算 786.9。",
            "detail": (
                f"①伦敦金：今开 {XAU_OPEN:.2f}，早盘冲高 {XAU_HIGH:.2f} 后回落，{XQ_TIME[:5]} 报 {XAU:.2f}，对 12-18 纽约收盘 "
                f"{XAU_PREV:.2f} 为 {XAU_CHG:.2f}%（{XAU_DIFF:+.2f} 美元）；②AU9999：12-18 夜盘（归属 12-21）收 792.00，今天"
                f"日盘 09:00 开 792.00、09:01 冲高 796.00 后回落到 {AQ_TIME[:5]} 的 {AU:.2f}，基准是 12-18 日盘收盘 "
                f"{AU18_CLOSE:.2f}，{AU_CHG:.2f}%；黄金 T+D {TD:.2f}（昨结 {TD_PREV:.2f}，{TD_CHG:.2f}%）；③中间价 {RATE:.4f}"
                f"（12-18 为 {FXP:.4f}，调贬 23 基点、{FX_CHG:+.2f}%），在岸即期 {CNY_ON:.4f}、离岸 {CNH:.4f}。"
                f"hero＝{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}，对 12-18 折算的 {HERO_PREV:.1f} 为 {HERO_CHG:.2f}%：比伦敦金"
                f"本身的 {XAU_CHG:.2f}% 少跌 {HERO_PP:.2f} 个百分点，因为人民币贬值 {FX_CHG:.2f}% 抬高了人民币折算价。折算差：按"
                f"中间价 {HERO:.1f} 比按在岸 {CNY_ON:.4f} 的 {ON_CNY:.1f} 高 {ON_DISC:.1f} 元/克、比按离岸 {CNH:.4f} 的 "
                f"{CNH_CNY:.1f} 低 {CNH_DISC:.1f} 元/克。"
            ),
            "source": "新浪财经 hf_XAU/gds_AU9999/gds_AUTD 11:05-11:06 快照、上海黄金交易所分时、中国外汇交易中心",
        },
        {
            "cat": "概念",
            "title": "1 月加息 83.8% 与 3 月累计 50bp 58.1%：两个概率问的不是同一件事",
            "summary": "CME 今天给的是「1 月 27 日加 25bp 83.8%、维持 16.2%」和「到 3 月会议结束累计加 50bp 58.1%、累计 25bp 37%、不变 5%」，口径不同，不能直接相减。",
            "detail": (
                "①第一个数是「1 月 27 日这一次加不加」：加息 25bp 83.8%、按兵不动 16.2%；②第二个数是「到 3 月会议结束时一共加了"
                "多少」：累计 50bp 58.1%、累计 25bp 37%、一次不加 5%——58.1% 这条路径要求 1 月和 3 月两次都加；③所以别拿 83.8% "
                "减 58.1% 说「市场预期降了 25 个百分点」，那是两个不同的问题；正确读法是「1 月大概率加（83.8%），而 3 月会议后"
                "累计加满 50bp 的概率是 58.1%，即两次都加仍是主流预期」；④与 12-20 早报的 83%-85% 是同一口径（1 月加 25bp），"
                "可以比：一周下来基本没变，鹰派定价没有松动。"
            ),
            "source": "同花顺财经 12-21、腾讯新闻（中国银行保险报）12-21、汇通网 12-21",
        },
        {
            "cat": "配置",
            "title": "央行连买 25 个月、ETF 年内净流入 410 亿美元，为什么还托不住价格？",
            "summary": "央行购金和 ETF 是「慢变量」，短期定价权在期货与利率交易员手里；亚洲实物买盘又正处在季节性低谷。",
            "detail": (
                "今天的盘面分析给了三组数：中国央行已连续 25 个月增持黄金，全球央行三季度净购金量同比增长超过四成；2026 年全球"
                "黄金 ETF 仍净流入约 410 亿美元；中国消费者前三季度购买创纪录的 1286 吨。但上周亚洲主要市场实物需求低迷（价格"
                "波动＋季节性假期抑制了中国和日本的购买），金价照样跌。为什么：①央行购金是战略性、按季度/年度节奏的配置，慢而稳，"
                "托得住长期底部，但不会在急跌时接飞刀；②ETF 申赎与期货持仓是快变量，对利率预期最敏感，短期定价权在它们手里；"
                "③2026 年整年回调并没有让战略持有者离场——这正好解释了为什么长期判断偏多、短期判断仍偏空：慢变量决定底部，"
                "快变量决定节奏。"
            ),
            "source": "汇通网 12-21、新浪财经（汇通财经）12-21、中金在线 12-21",
        },
    ],
    "chart": {
        "labels": labels,
        "values": values,
        "events": events,
        "source": (
            "伦敦金 XAUUSD 日线收盘（新浪财经 hf_XAU 日 K 与实时报价为主，媒体口径交叉校验）。12-12、12-13 周末休市沿用 "
            "12-11 尾盘 3729.70；12-15 早报盘中快照 3693.99 已按纽约收盘回填为 3703.32；12-16（3658.00）、12-17（3694.65）"
            "两期早报缺跑，按官方收盘补录；12-18 早报 22:16 快照 3639.23 已按纽约收盘回填为 3658.02；12-19、12-20 周末休市"
            f"沿用 12-18 收盘 3658.02；12-21 为 {XQ_TIME[:5]} 盘中实时价 {XAU:.2f}（次日早报按收盘回填）。常规日更滚动："
            "丢 11-21，补 12-21，events 索引 -1。"
        ),
    },
}

raw = json.dumps(brief, ensure_ascii=False, indent=2)
assert "%%" not in raw, "产物含双百分号"
assert "\ufffd" not in raw
assert "`" not in raw
assert "**" not in raw

OUT = os.path.join(BASE, "daily", "2026-12-21.json")
assert not os.path.exists(OUT), "daily 文件已存在，幂等中止"
open(OUT, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", OUT)
print("chars", len(raw))
print("advice", len(advice))
print("NOW", NOW, "| HERO", round(HERO, 2), "| HERO_CHG", round(HERO_CHG, 3), "| XAU", XAU, "| XAU_CHG", round(XAU_CHG, 3))
print("AU_CHG", round(AU_CHG, 3), "| FX_CHG", round(FX_CHG, 3), "| AMP", round(AMP, 3), "| ON_DISC", round(ON_DISC, 2), "| CNH_DISC", round(CNH_DISC, 2), "| AU_DISC", round(AU_DISC, 2), "| AU_OVER", round(AU_OVER, 2))
