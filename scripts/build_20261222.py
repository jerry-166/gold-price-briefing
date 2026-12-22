# -*- coding: utf-8 -*-
"""构建 2026-12-22（周二）早报 JSON。纯 f-string；产物级门禁 assert。
周二正常开盘：伦敦金/AU9999/中间价全部为 12-22 实时或当日值；
图表常规日更：丢 11-22、补 12-22；并把 12-21 的盘中快照 3648.60 按纽约收盘回填为 3618.68。"""
import json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = json.load(open(os.path.join(BASE, "daily", "2026-12-21.json"), encoding="utf-8"))
QRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "q_20261222.txt"), encoding="utf-8").read()
KRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "k_xau_20261222.txt"), encoding="utf-8").read()


def parse(prefix):
    m = re.search(r'var hq_str_%s="([^"]*)"' % prefix, QRAW)
    assert m, "quote missing " + prefix
    return m.group(1).split(",")


qx = parse("hf_XAU")
qa = parse("gds_AU9999")
qt = parse("gds_AUTD")
qu = parse("fx_susdcny")
qc = parse("fx_susdcnh")
qd = parse("DINIW")
for arr in (qx, qa, qt):
    assert arr[12] == "2026-12-22", arr[12]

XAU = float(qx[0]); XAU_PREV = float(qx[7]); XAU_OPEN = float(qx[8])
XAU_HIGH = float(qx[4]); XAU_LOW = float(qx[5]); XQ_TIME = qx[6]
assert XQ_TIME == "10:43:00", XQ_TIME

mk = re.search(r'var _XAU=\(\[(.*)\]\);', KRAW, re.S)
KARR = json.loads("[" + mk.group(1) + "]")
KD = {r["date"]: r for r in KARR}
k21 = KD["2026-12-21"]; k18 = KD["2026-12-18"]; k22 = KD["2026-12-22"]
assert abs(float(k21["close"]) - XAU_PREV) < 1e-6
assert abs(float(k18["close"]) - 3658.02) < 1e-6
assert abs(float(k21["high"]) - 3689.74) < 1e-6 and abs(float(k21["low"]) - 3612.01) < 1e-6
assert abs(float(k21["open"]) - 3660.19) < 1e-6
assert abs(float(k22["high"]) - XAU_HIGH) < 1e-6 and abs(float(k22["low"]) - XAU_LOW) < 1e-6
assert abs(float(k22["open"]) - XAU_OPEN) < 1e-6

AU = float(qa[0]); AU_PREV = float(qa[7]); AU_OPEN = float(qa[8])
AU_HIGH = float(qa[4]); AU_LOW = float(qa[5]); AQ_TIME = qa[6]
assert AQ_TIME == "10:43:11", AQ_TIME
TD = float(qt[0]); TD_PREV = float(qt[7]); TQ_TIME = qt[6]
assert abs(TD_PREV - 789.16) < 1e-6

RATE = 6.7060       # 12-22 中间价（12-21 为 6.7083，调升 23 基点）
FXP = 6.7083
CNY_ON = float(qu[1])   # 6.7067 在岸即期 10:42
CNH = float(qc[1])      # 6.7101 离岸 10:43
DXY = float(qd[1])      # 106.2621
X18_CLOSE = 3658.02
X21_CLOSE = 3618.68
X21_LOW = 3612.01
X21_HIGH = 3689.74
X18_HIGH = 3712.34
AU18_CLOSE = 792.82
AU21_CLOSE = 789.58
TD21_SETTLE = 789.16
X21_SNAPSHOT = 3648.6
DATE = "2026-12-22"
NOW = os.environ.get("NOW", "2026-12-22 10:50")
assert NOW.startswith("2026-12-22 ")


def cny(usd, r=None):
    return usd * (r if r else RATE) / 31.1035


def y(usd):
    return int(round(cny(usd)))


def pair(a, b):
    return f"{a}-{b} 美元（约 {y(a)}-{y(b)} 元/克）"


p_buy1 = pair(3595, 3610)
p_buy2 = pair(3550, 3570)
p_sell1 = pair(3655, 3672)
p_sell2 = pair(3700, 3712)
p_stop = pair(3535, 3545)
assert p_buy1 == "3595-3610 美元（约 775-778 元/克）", p_buy1
assert p_buy2 == "3550-3570 美元（约 765-770 元/克）", p_buy2
assert p_sell1 == "3655-3672 美元（约 788-792 元/克）", p_sell1
assert p_sell2 == "3700-3712 美元（约 798-800 元/克）", p_sell2
assert p_stop == "3535-3545 美元（约 762-764 元/克）", p_stop

HERO = cny(XAU)
# 昨收基准：12-21 纽约收盘 3618.68，按 12-21 中间价 6.7083 折算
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

# 12-21 快照 vs 收盘回填
X21_DIFF = X21_SNAPSHOT - X21_CLOSE
X21_HERO_CLOSE = cny(X21_CLOSE, FXP)
X21_HERO_SNAP = cny(X21_SNAPSHOT, FXP)
X21_HERO_GAP = X21_HERO_SNAP - X21_HERO_CLOSE
X21_CHG = (X21_CLOSE / X18_CLOSE - 1) * 100
X21_AMP = (X21_HIGH - X21_LOW) / X18_CLOSE * 100
AU21_CHG = (AU21_CLOSE / AU18_CLOSE - 1) * 100
X21_DIFF18 = X21_CLOSE - X18_CLOSE

assert round(HERO, 1) == 779.2, HERO
assert round(HERO_PREV, 1) == 780.5, HERO_PREV
assert round(HERO_CHG, 2) == -0.17, HERO_CHG
assert round(XAU_CHG, 2) == -0.13, XAU_CHG
assert round(AU_CHG, 2) == -1.07, AU_CHG
assert round(TD_CHG, 2) == -1.06, TD_CHG
assert round(FX_CHG, 2) == -0.03, FX_CHG
assert round(AMP, 2) == 0.72, AMP
assert round(HI_PCT, 2) == 0.31, HI_PCT
assert round(OPEN_GAP, 2) == 1.46, OPEN_GAP
assert round(XAU_DIFF, 2) == -4.74, XAU_DIFF
assert round(AU_DIFF, 2) == -8.48, AU_DIFF
assert round(ON_DISC, 1) == -0.1, ON_DISC
assert round(CNH_DISC, 1) == 0.5, CNH_DISC
assert round(HERO_PP, 2) == 0.03, HERO_PP
assert round(AU_DISC, 1) == 1.9, AU_DISC
assert round(AU_OVER, 1) == 8.9, AU_OVER
assert round(X21_DIFF, 2) == 29.92, X21_DIFF
assert round(X21_HERO_CLOSE, 1) == 780.5, X21_HERO_CLOSE
assert round(X21_HERO_SNAP, 1) == 786.9, X21_HERO_SNAP
assert round(X21_HERO_GAP, 1) == 6.5, X21_HERO_GAP
assert round(X21_CHG, 2) == -1.08, X21_CHG
assert round(X21_AMP, 2) == 2.12, X21_AMP
assert round(AU21_CHG, 2) == -0.41, AU21_CHG
assert round(X21_DIFF18, 2) == -39.34, X21_DIFF18
assert 3600 < XAU < 3640 and 3610 < XAU_PREV < 3630
assert 780 < AU < 783 and 789 < AU_PREV < 790
assert abs(CNY_ON - 6.7067) < 1e-6 and abs(CNH - 6.7101) < 1e-6
assert 106.2 < DXY < 106.4
assert abs(ON_CNY - HERO) < 0.3 and abs(CNH_CNY - HERO) < 0.8

for usd, exp in [(3595, 775), (3610, 778), (3550, 765), (3570, 770),
                 (3655, 788), (3672, 792), (3700, 798), (3712, 800),
                 (3535, 762), (3545, 764), (3655.0, 788), (3603.77, 777), (3600, 776)]:
    assert y(usd) == exp, (usd, y(usd), cny(usd), exp)

hero_note = (
    f"实际以银行挂牌为准。口径三层：①昨天 12-21 是完整交易日——昨天早报 11:05 报的 786.9 是盘中快照（对应伦敦金 3648.60），"
    f"12-21 实际纽约收盘 {X21_CLOSE:.2f}（{X21_CHG:.2f}%），按 12-21 中间价 {FXP:.4f} 折算应为 {X21_HERO_CLOSE:.1f} 元/克，"
    f"别拿昨天的 786.9 直接减（会误得跌 1 个百分点左右，实际以收盘算是 {X21_HERO_CLOSE:.1f}→{HERO:.1f}）；今天 hero 以 12-21 收盘 "
    f"{X21_CLOSE:.2f} 为昨收基准、按今天中间价 {RATE:.4f} 折算 {HERO:.1f}，{HERO_CHG:.2f}% 就是这么来的。②汇率：中间价 {RATE:.4f} "
    f"比 12-21 的 {FXP:.4f} 调升 23 个基点（人民币升值 {abs(FX_CHG):.2f}%），使 hero 的 {HERO_CHG:.2f}% 比伦敦金本身的 {XAU_CHG:.2f}% "
    f"多跌 {HERO_PP:.2f} 个百分点。③按中间价折算 {HERO:.1f}，比按在岸即期 {CNY_ON:.4f} 折算的 {ON_CNY:.1f} 低约 {abs(ON_DISC):.1f} 元/克，"
    f"比按离岸 {CNH:.4f} 折算的 {CNH_CNY:.1f} 低约 {CNH_DISC:.1f} 元/克——中间价与在岸即期几乎并轨，折算差只有几毛钱。"
)

advice = (
    f"今亚市探 {XAU_LOW:.2f} 后回到 {XAU:.1f}（{XAU_CHG:.2f}%）。买：{p_buy1} 试仓、{p_buy2} 加仓；"
    f"卖：{p_sell1} 减仓、{p_sell2} 止盈，破 {p_stop} 止损。仅供参考。"
)
assert 175 <= len(advice) <= 200, len(advice)
for token in ("3595-3610", "3550-3570", "3655-3672", "3700-3712", "3535-3545"):
    assert token in advice, token

# ---- 图表滚动：常规日更，丢 11-22，补 12-22，events 索引 -1；12-21 点回填为收盘 3618.68 ----
labels = PREV["chart"]["labels"][1:] + ["12-22"]
vals = list(PREV["chart"]["values"][1:])
assert len(vals) == 29 and len(labels) == 30
assert labels[0] == "11-23" and labels[-3] == "12-20" and labels[-2] == "12-21" and labels[-1] == "12-22"
assert vals[0] == 3635.2 and vals[-5] == 3694.65 and vals[-1] == 3648.6, (vals[0], vals[-5], vals[-1])
assert vals[-4] == 3658.02 and vals[-3] == 3658.02 and vals[-2] == 3658.02
vals[-1] = X21_CLOSE
values = vals + [round(XAU, 2)]
assert len(labels) == len(values) == 30
assert values[25] == 3658.02 and values[26] == 3658.02 and values[27] == 3658.02 and values[28] == 3618.68 and values[29] == 3613.94, values[-5:]

events = []
for e in PREV["chart"]["events"]:
    ni = e["index"] - 1
    if ni < 0:
        continue
    if e["date"] == "12-21":
        # 12-21 事件按真实收盘重写（原为 11:05 快照版）
        events.append({
            "index": ni,
            "date": "12-21",
            "text": (
                f"12-21 周一收跌 {abs(X21_CHG):.2f}%：06:00 重开今开 {float(k21['open']):.2f}，亚市早盘冲高 {X21_HIGH:.2f}（+0.87%）后"
                f"单边回落，纽约收盘 {X21_CLOSE:.2f}（{X21_DIFF18:+.2f}／{X21_CHG:.2f}%），日内低 {X21_LOW:.2f} 创近三周低位、振幅 "
                f"{X21_AMP:.2f}%。驱动：①纽约联储主席威廉姆斯称通胀驱动已从供给冲击转为需求冲击、货币政策需更具限制性，克利夫兰"
                "联储主席哈玛克预计 2027 年还有多次加息（两人均为 2027 年票委）→ 10 年期美债 +4.70bp 到 5.029%、2 年期 4.860%；"
                "②美元指数八周连涨后首次收跌 0.14% 报 106.18，但没能托住金价；③CME 1 月加息 25bp 概率 82.7%-83.8%、3 月再加约 "
                "59%；④胡塞与伊朗局势推高油价（WTI 81.68 +0.6%、布伦特 90.55 +1.3%）→ 通胀预期难降 → 加息定价强化，金价不涨反跌。"
                f"国内：Au99.99 日盘收 {AU21_CLOSE:.2f}（{AU21_CHG:.2f}%，对 12-18 日盘收 {AU18_CLOSE:.2f}；开 799.00、高 799.00、"
                f"低 783.00），黄金 T+D 结算 {TD21_SETTLE:.2f}；中间价 {FXP:.4f}（调贬 23 基点）。注：12-21 早报 11:05 报 "
                f"{X21_SNAPSHOT:.2f}（hero 786.9）为盘中快照，本期按纽约收盘回填为 {X21_CLOSE:.2f}（差 {X21_DIFF:.2f} 美元≈"
                f"{X21_HERO_GAP:.1f} 元/克，按收盘折算 hero 应为 {X21_HERO_CLOSE:.1f}）。"
            ),
        })
    else:
        events.append({"index": ni, "date": e["date"], "text": e["text"]})
assert len(events) == 29 and events[0]["index"] == 0 and events[-1]["index"] == 28
assert events[-1]["date"] == "12-21"

events.append({
    "index": 29,
    "date": "12-22",
    "text": (
        f"12-22 周二亚市再探三周低点：06:00 重开今开 {XAU_OPEN:.2f}（较 12-21 收盘 {XAU_PREV:.2f} 高开 {OPEN_GAP:.2f} 美元），"
        f"盘初冲高 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%）后回落，一度跌到 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（{XAU_DIFF:+.2f}／"
        f"{XAU_CHG:+.2f}%），日内振幅 {AMP:.2f}%。驱动：①10 年期美债收益率站上 5%（12-21 收 5.029%）继续压估值，CME 1 月加息 "
        "概率 82.7%-83.8%、3 月再加约 59%；②市场等 12-23 21:30 美国 11 月 PCE（核心预期 3.3%，道明上调到 3.4%）与三季度 GDP "
        "终值（预期 4.3%），数据前不愿重仓；③圣诞周流动性变薄，技术性抛压放大波动；④美元指数 106.26（+0.08%）、在岸人民币 "
        f"6.7067、离岸 6.7101。国内：Au99.99 夜盘（12-21 20:00 起、归属 12-22）开 {AU_OPEN:.2f}，日盘 09:00 续跌，{AQ_TIME} "
        f"报 {AU:.2f}（{AU_CHG:+.2f}%，基准 12-21 日盘收盘 {AU_PREV:.2f}；日内 {AU_LOW:.2f}-{AU_HIGH:.2f}），黄金 T+D {TD:.2f}"
        f"（{TD_CHG:+.2f}%，昨结 {TD_PREV:.2f}），沪金主力 781.22（-1.15%）；中间价 {RATE:.4f}（调升 23 基点，人民币升值）。"
        f"注：本点为 {XQ_TIME[:5]} 盘中实时价，次日早报按收盘回填。"
    ),
})
assert len(events) == 30
assert [e["index"] for e in events] == list(range(30))
for e in events:
    assert labels[e["index"]] == e["date"], (e["index"], e["date"], labels[e["index"]])

brief = {
    "_meta": {
        "updated": (
            f"{NOW} CST（周二正常开盘：伦敦金 06:00 重开、上金所 09:00 开盘，价格为 10:43 盘中实时口径；"
            "标称 09:00 触发、实际约 10:40 触发，延迟约 100 分钟（<360 分钟，未触发延迟标注）；"
            f"伦敦金 {XAU:.2f}（{XAU_CHG:.2f}%）、hero {HERO:.1f}（{HERO_CHG:.2f}%）、AU9999 {AU:.1f}（{AU_CHG:.2f}%）、"
            f"中间价 {RATE:.4f}（调升 23 基点）；updateTime 固定 09:00）"
        ),
        "dataSources": [
            {"name": "新浪财经 伦敦金日K与外汇行情", "url": "https://finance.sina.com.cn"},
            {"name": "上海黄金交易所", "url": "https://www.sge.com.cn"},
            {"name": "中国外汇交易中心", "url": "https://www.chinamoney.com.cn"},
            {"name": "汇通网", "url": "https://gold.fx678.com"},
            {"name": "金十数据", "url": "https://xnews.jin10.com"},
            {"name": "华尔街见闻", "url": "https://wallstreetcn.com"},
            {"name": "东方财富网", "url": "https://finance.eastmoney.com"},
            {"name": "新浪财经", "url": "https://finance.sina.com.cn"},
            {"name": "金投网", "url": "https://www.cngold.org"},
        ],
    },
    "date": DATE,
    "weekday": "周二",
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
                f"估算：伦敦金×中间价÷31.1035（{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}）。周二 06:00 国际盘重开，"
                f"今开 {XAU_OPEN:.2f}、高 {XAU_HIGH:.2f}、低 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（{XAU_CHG:.2f}%），"
                f"为盘中实时口径、非收盘价；昨收基准 {XAU_PREV:.2f}＝12-21 纽约收盘（12-21 早报 11:05 的 {X21_SNAPSHOT:.2f} 为快照，已按收盘回填）"
            ),
            "note": hero_note,
        },
        {
            "label": "上海金 AU9999",
            "value": f"{AU:.1f}",
            "unit": "¥/克",
            "change": round(AU_CHG, 2),
            "source": (
                f"上海黄金交易所：12-22 交易日的夜盘段自 12-21 20:00 起（新浪今开 {AU_OPEN:.2f}），日内高 {AU_HIGH:.2f}／低 "
                f"{AU_LOW:.2f}；今天日盘 09:00 开盘后续跌，{AQ_TIME} 报 {AU:.2f}，较 12-21 日盘收盘 {AU_PREV:.2f} 跌 "
                f"{abs(AU_DIFF):.2f}／{AU_CHG:.2f}%；12-21 日盘收 {AU_PREV:.2f}（{AU21_CHG:.2f}%，对 12-18 的 {AU18_CLOSE:.2f}；"
                f"开 799.00／高 799.00／低 783.00，SGE 官方 Dailyhq）。黄金 T+D {TQ_TIME} 报 {TD:.2f}（昨结 {TD_PREV:.2f}，"
                f"{TD_CHG:.2f}%；日内 778.68-791.00）。沪金主力 781.22（-1.15%，金投网 10:20）。交叉：AU9999 {AU:.2f} 比按"
                f"伦敦金 {XAU:.2f}×中间价 {RATE:.4f} 折算的 {HERO:.1f} 高约 {AU_DISC:.1f} 元/克（折外盘约 {AU * 31.1035 / RATE:.1f} "
                f"美元，比 {XQ_TIME[:5]} 报价高约 {AU_OVER:.1f} 美元），内盘仍小幅升水。"
            ),
        },
        {
            "label": "美元汇率",
            "value": f"{RATE:.2f}",
            "unit": "USD/CNY",
            "change": round(FX_CHG, 2),
            "source": (
                f"中国外汇交易中心 12-22 中间价 {RATE:.4f}（较 12-21 的 {FXP:.4f} 调升 23 个基点，人民币小幅升值；中新网、"
                f"中国经济网、中宏网三源一致）；12-22 在岸即期 10:42 报 {CNY_ON:.4f}、离岸 10:43 报 {CNH:.4f}、美元指数 106.26"
                f"（10:43，12-21 收 106.18）。涨跌幅 {FX_CHG:+.2f}%＝{RATE:.4f}／{FXP:.4f}-1：人民币升值会压低以人民币计价的"
                f"黄金折算价，所以 hero 的 {HERO_CHG:.2f}% 比伦敦金本身的 {XAU_CHG:.2f}% 多跌 {HERO_PP:.2f} 个百分点。"
            ),
        },
        {
            "label": "伦敦金 XAUUSD",
            "value": f"{XAU:.1f}",
            "unit": "$/盎司",
            "change": round(XAU_CHG, 2),
            "source": (
                f"新浪财经 hf_XAU 与伦敦金日 K：12-22 周二 06:00 国际现货盘重开，今开 {XAU_OPEN:.2f}（较 12-21 纽约收盘 "
                f"{XAU_PREV:.2f} 高开 {OPEN_GAP:.2f} 美元），盘初冲高 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%）后回落至 {XAU_LOW:.2f}，"
                f"{XQ_TIME} 报 {XAU:.2f}（跌 {abs(XAU_DIFF):.2f} 美元／{XAU_CHG:.2f}%），日内振幅 {AMP:.2f}%；12-21 日 K：开 3660.19"
                f"／高 {X21_HIGH:.2f}／低 {X21_LOW:.2f}／收 {X21_CLOSE:.2f}（{X21_CHG:.2f}%，对 12-18 收盘 {X18_CLOSE:.2f}），12-21 "
                f"早报 11:05 的 {X21_SNAPSHOT:.2f} 为盘中快照、已按收盘回填。交叉源：汇通网 12-22 09:27 报亚市下探三周低点 3600 "
                "附近，金投网 10:20 报 3607.85（-0.27%）、中金在线 09:13 报 3609.96，时点略有差异不矛盾。旁证：COMEX 2 月期金 "
                "12-21 收 3635.9（-1.14%）；美元指数 106.26、10 年期美债 5.029%、2 年期 4.860%；现货白银 12-21 收 42.1（-2.91%）；"
                "WTI 81.68／布伦特 90.55（12-21 收）。下一关：12-23 21:30 美国 11 月 PCE 与三季度 GDP 终值。"
            ),
        },
    ],
    "news": [
        {
            "tag": "美联储",
            "tagType": "fed",
            "title": "鹰派没松口：10 年美债收益率重上 5.03%，1 月加息概率 82.7%-83.8%，金价砸到三周低点",
            "explain": (
                "纽约联储主席威廉姆斯 12-21 讲话：通胀驱动已从供给冲击转为需求冲击，货币政策需要更具限制性 → 克利夫兰联储主席"
                "哈玛克称 2027 年还会有多次加息（两人都是 2027 年 FOMC 票委） → 市场把 1 月 27 日加息 25bp 的概率定在 "
                "82.7%-83.8%、3 月再加一次约 59% → 10 年期美债收益率 +4.70bp 到 5.029%、2 年期 4.860%，无息黄金的持有机会"
                "成本抬升 → 12-21 现货黄金盘中探 3612 附近（近三周低）、收 3618.68，较 12-18 收盘 3658.02 跌 1.08%；今晨亚市"
                "继续下探 3603.77 后回到 3613.9。"
            ),
            "source": "汇通网（12-22 09:27）",
            "url": "https://gold.fx678.com/content/202612220927249060.shtml",
        },
        {
            "tag": "地缘与油价",
            "tagType": "geo",
            "title": "伊朗称两艘油轮在霍尔木兹海峡触雷，油价涨超 1%，金价却没躲过去——油涨反而压金",
            "explain": (
                "12-22 凌晨伊朗革命卫队称两艘油轮在霍尔木兹海峡触雷爆炸，21 日伊军称击毁一架美军 MQM-170 无人机、并袭击科威特"
                "萨利姆基地的爱国者系统 → 市场担心供应中断，WTI 收 81.68（+0.6%）、布伦特收 90.55（+1.3%） → 但这次避险没抬"
                "金价：油价涨 → 通胀预期难降 → 加息定价更强 → 美元与美债收益率被推高 → 金价反而承压，年末流动性薄时黄金还被"
                "当作「提款机」 → 对小白：别看到中东打仗就以为黄金必涨，紧缩周期里这条链经常走反。"
            ),
            "source": "东方财富网（21 世纪经济报道）",
            "url": "https://finance.eastmoney.com/a/202612223960754948.html",
        },
        {
            "tag": "本周日历",
            "tagType": "data",
            "title": "周三 21:30 美联储最看重的通胀指标：11 月核心 PCE 预期 3.3%，道明上调到 3.4%",
            "explain": (
                "北京时间 12-23 21:30 美国商务部同时公布 11 月 PCE 物价指数与三季度 GDP 终值 → 市场预期整体 PCE 同比 3.7%"
                "（前值 3.8%）、核心 3.3%（与 10 月持平、环比 0.2%），Q3 GDP 终值 4.3% → 但道明证券因 PPI 分项偏强，把核心 PCE "
                "上调到同比 3.4%、环比 0.24%，彭博经济研究也预计 3.4% → 这是 1 月 27 日议息前最后一份 PCE（12 月 PCE 要等 1 月"
                "议息后才发） → 剧本：核心 ≥3.4% → 加息定价强化、先测 3600/3595；明显低于 3.3% → 才有机会反抽 3655-3672；接近"
                "预期则 3595-3672 之间磨到圣诞。"
            ),
            "source": "华尔街见闻（本周重磅日程）",
            "url": "https://wallstreetcn.com/articles/3788523",
        },
        {
            "tag": "美元与美债",
            "tagType": "fx",
            "title": "美元八周连涨后首次收跌（106.18），可金价没反弹：10 年美债 5.029% 才是主角",
            "explain": (
                "12-21 美元指数收跌 0.14% 报 106.18，是八周连涨以来的第一次回落，今晨亚盘 106.26 又微涨 → 原因是投资者在美元"
                "大涨后获利了结，并且仍在等 PCE → 但 10 年期美债收益率反而涨 4.70bp 到 5.029%、2 年期 4.860% → 黄金是零息资产，"
                "长端收益率一升，持有成本就升，这解释了为什么「美元跌、黄金也跌」 → 看金价要盯三件套：10 年美债收益率、美元"
                "指数、CME 加息概率，缺一个容易看错。"
            ),
            "source": "金十数据（12-22 全球财经早餐）",
            "url": "https://xnews.jin10.com/details/238062",
        },
        {
            "tag": "机构观点",
            "tagType": "data",
            "title": "高盛 2027 年底目标 4650 美元仍看多，StoneX 却说可能先跌破 3453",
            "explain": (
                "12-21 机构分歧很大：光大期货认为市场已初步定价明年两次加息、缺乏新利空催化，黄金在「耐心」等加息利空落地，"
                "不急于抄底但追空性价比也在下降 → StoneX 的 Pavilonis 认为金价可能再创一个低于 3453 的低点「洗掉」低位多头"
                "止损，之后进入漫长横盘 → 高盛因美联储更鹰派，把 2027 年底目标由 5400 一路下调至 4650，但维持中长期看多，"
                "预计 2028 年央行月均仍购金约 60 吨 → EverBank 看 2027 下半年重回 5000，摩根大通看明年下半年均价 4500-4600 → "
                "Kitco 周度调查（12-18）：华尔街分析师仅 23% 看涨、31% 看跌、46% 观望。"
            ),
            "source": "新浪财经、东方财富网",
            "url": "https://finance.sina.com.cn/roll/2026-12-21/doc-inkevxva8689754.shtml",
        },
        {
            "tag": "国内市场",
            "tagType": "data",
            "title": "内盘补跌 1%+：沪金主力 781.22（-1.15%）、黄金 T+D 780.81（-1.06%）、黄金9999 781.10（-1.07%）",
            "explain": (
                "12-22 上午国内贵金属跟着外盘 12-21 尾盘的下跌补跌：黄金 T+D 10:43 报 780.81（昨结 789.16，-1.06%，日内 "
                "778.68-791.00）、黄金9999 报 781.10（基准 12-21 日盘收盘 789.58，-1.07%，日内 779.00-793.00）、沪金主力 "
                "781.22（-1.15%） → 折成外盘口径约 3622.9 美元，仍比伦敦金 3613.9 高约 8.9 美元（内盘升水约 1.9 元/克） → 金投网"
                "口径 SPDR 黄金 ETF 持仓 12-22 报 1037.78 吨（较 12-18 的 1024.96 增约 12.8 吨）——金价创新低而 ETF 持仓回升，"
                "值得继续跟踪。"
            ),
            "source": "金投网",
            "url": "https://www.cngold.org/c/2026-12-22/c10958681.html",
        },
    ],
    "trend": {
        "short": (
            f"12-21 收 {X21_CLOSE:.2f}（{X21_CHG:.2f}%）创三周新低，今天亚市探 {XAU_LOW:.2f} 后回到 {XAU:.1f}（{XAU_CHG:.2f}%）；"
            "3597-3610 是周K支撑带，站不回 3655 就仍是反抽，PCE 前弱势震荡"
        ),
        "shortVal": -1,
        "mid": "偏空：1 月加息概率 82.7%-83.8%、3 月再加约 59%，10 年美债重回 5.029%、美元 106 上方；实际利率压估值，要等核心 PCE 降温或 3 月议息后才松动",
        "midVal": -1,
        "long": "偏多：利率已在限制性区间、2027 年加息空间有限；中国央行连续 25 个月增持、高盛仍预计 2028 年央行月均购金约 60 吨，慢变量托底",
        "longVal": 1,
        "action": "watch",
        "advice": advice,
    },
    "plan": {
        "buy": {
            "trigger": (
                f"现在 {XAU:.1f}，就站在 3597-3610 这道周K支撑带上方，别急：等回踩 {p_buy1} 且 1 小时不再创新低，先拿三分之一"
                f"仓位试——今天低点 {XAU_LOW:.2f}、12-21 低点 {X21_LOW:.2f} 都在这一带，汇通给的 3610／3580 与周K支撑 3597 也重合；"
                f"若直接跌破 3590，退到 {p_buy2} 等企稳再加，那是 12-02 低点 3576 一带。只有站回 3655 美元（约 {y(3655)} 元/克）"
                "上方，反弹才谈得上升级，否则别追。"
            ),
            "price": "3595-3610 美元/盎司 先试；3550-3570 美元/盎司 加仓",
            "reason": "10 年美债 5.029%、1 月加息 83.8% 还压着，3655 没收复前反弹都是反抽；等周K支撑带不破再买，成本低一档。",
        },
        "sell": {
            "trigger": (
                f"手上还有的别死扛：反抽到 {p_sell1} 先减一半——3655 是 12-21 失守的前低、3672 是周K多空分水岭；若还能冲到 "
                f"{p_sell2} 再减一档——那是 12-18 亚盘冲高 {X18_HIGH:.2f} 的顶；如果连反抽都没有、直接跌破 {p_stop} 并收在下方，"
                "说明 3538 周K支撑也丢了，别扛了，止损离场下看 3500。"
            ),
            "price": "3655-3672 美元/盎司 减仓；3700-3712 美元/盎司 止盈；跌破 3535-3545 美元/盎司 止损",
            "reason": "加息预期没松、周三 PCE 是下一刀；反抽就是减仓窗口，跌破 3545 意味 12 月初以来的低位平台失守。",
        },
        "note": (
            f"价位按 12-22 中间价 {RATE:.4f} 折算（积存金口径同此，实际以银行挂牌为准）。今天周二正常开盘：伦敦金 06:00 "
            "重开、上金所 09:00 开盘、中间价 09:15 已发布；明天 21:30 美国 11 月 PCE＋三季度 GDP 终值是本周最大变量，12-24 美股"
            "提前收市、12-25 圣诞休市，假期流动性薄、跳空风险大，别重仓过夜。以上仅供参考，不构成投资建议。"
        ),
    },
    "teach": {
        "title": "美联储最看重的通胀指标——核心 PCE 和 CPI 差在哪？",
        "body": (
            "<ol><li>PCE 是商务部经济分析局（BEA）每月公布的「个人消费支出」物价指数，统计全美家庭实际消费的构成，权重随消费"
            "结构动态调整；CPI 由劳工统计局编制，是固定篮子，房租权重更高。</li>"
            "<li>两者都分整体和核心（剔除波动大的食品、能源）。美联储 2012 年起把「PCE 同比 2%」写进官方通胀目标，所以核心 "
            "PCE 才是它真正拿来做决策的那张成绩单——11 月核心 PCE 市场预期同比 3.3%、环比 0.2%，道明证券已经上调到 3.4%。</li>"
            "<li>明天的用法：12-23 21:30 公布，若核心 ≥3.4%（超预期）→ 美债收益率与美元再上冲，1 月加息 83% 的定价更牢，金价"
            "大概率再测 3600/3595；若明显低于 3.3% → 加息定价松动，金价才有机会反抽 3655-3672。数据公布后 30 分钟内波动"
            "最大，别追第一根。</li></ol>"
        ),
        "source": "华尔街见闻 12-21 本周重磅日程、新浪财经（汇通财经）12-22",
    },
    "knowledge": [
        {
            "cat": "口径",
            "title": "昨天早报的 786.9 是 11:05 快照：12-21 真实收盘 3618.68，按收盘折算 hero 应为 780.5",
            "summary": (
                f"12-21 纽约收盘 {X21_CLOSE:.2f}（{X21_CHG:.2f}%），比昨天早报 11:05 的 {X21_SNAPSHOT:.2f} 低 {X21_DIFF:.2f} 美元；"
                f"hero 按 12-21 中间价 {FXP:.4f} 折算 {X21_HERO_CLOSE:.1f} 元/克（昨天报 786.9），今天 {HERO:.1f} 的 {HERO_CHG:.2f}% "
                f"以 {X21_CLOSE:.2f} 为基准，别拿 786.9 直接减。"
            ),
            "detail": (
                f"①昨天（12-21）早报取的是 11:05 的盘中实时价 {X21_SNAPSHOT:.2f}，之后金价单边下行，纽约收盘 {X21_CLOSE:.2f}"
                f"（新浪日 K 与 hf_XAU 昨收一致，媒体口径 3618.86-3619.04）→ 差 {X21_DIFF:.2f} 美元≈{X21_HERO_GAP:.1f} 元/克；"
                f"②按 12-21 中间价 {FXP:.4f} 折算：{X21_CLOSE:.2f}×{FXP:.4f}÷31.1035＝{X21_HERO_CLOSE:.1f}，而昨天早报的 hero 786.9 "
                f"是按 11:05 的 {X21_SNAPSHOT:.2f} 算的——两个数不是同一时点，不能直接相减（786.9−{HERO:.1f}＝{786.9 - HERO:.1f} "
                f"也不代表今天跌了 1%）；③今天 hero {HERO:.1f}（{HERO_CHG:.2f}%）的基准是收盘价 {X21_CLOSE:.2f} ＋ 今天中间价 "
                f"{RATE:.4f}（调升 23 基点、人民币升值 {abs(FX_CHG):.2f}%），所以比伦敦金本身的 {XAU_CHG:.2f}% 多跌 {HERO_PP:.2f} "
                f"个百分点；④图表 12-21 点已按 {X21_CLOSE:.2f} 回填，12-22 点用 10:43 实时价 {XAU:.2f}。"
            ),
            "source": "新浪财经 hf_XAU 与伦敦金日 K、中国外汇交易中心",
        },
        {
            "cat": "逻辑",
            "title": "美元跌、黄金也跌：压着金价的是 10 年美债收益率 5.029%，不是美元",
            "summary": (
                "12-21 美元指数收跌 0.14% 报 106.18（八周连涨后首次回落），金价却收跌 1.08%——同日 10 年期美债收益率 +4.70bp 到 "
                "5.029%、2 年期 4.860%，持有零息黄金的机会成本上升，这才是直接压力。"
            ),
            "detail": (
                "①美元指数与金价通常反向，但真正决定黄金估值的是持有它的机会成本：10 年期美债收益率（名义无风险利率）与实际利率"
                "（TIPS）；②12-21 美元跌 0.14%、金价却跌 1.08%，就是「美元跌」被「美债收益率升」盖过了：威廉姆斯、哈玛克两位 2027 "
                "年票委放鹰 → 加息预期上行 → 2 年、10 年美债收益率同步升到 4.860%、5.029%；③所以看金价要盯三件套：10 年美债收益率、"
                "美元指数、CME 加息概率——三者同向利空时别急着抄底，只有收益率不再上行、美元也走弱时，反弹才更可信；④今天的边界："
                "10Y 还在 5% 上方，PCE 公布前弱势震荡的格局没变。"
            ),
            "source": "金十数据 12-22、汇通网 12-22、光大期货 12-22",
        },
        {
            "cat": "机构",
            "title": "同一天的高盛与 StoneX：一个看 2027 年底 4650，一个说可能先跌破 3453",
            "summary": (
                "高盛因美联储更鹰派把 2027 年底目标从 5400 下调到 4650，但维持中长期看多（2028 年央行月均仍购金约 60 吨）；StoneX "
                "认为可能先下破 3453 洗盘再横盘。分歧的是时间，不是长期方向。"
            ),
            "detail": (
                "①高盛：2027 年底目标由 5400 一路下调到 4650，理由就是本月的鹰派点阵图，但 2028 年全球央行月均约 60 吨的购金假设"
                "没变 → 短空长多；②StoneX 的 Daniel Pavilonis：金价可能再创低于 3453 的低点「洗掉」低位多头止损，之后更可能是漫长"
                "横盘而不是立刻反弹；③EverBank 看 2027 下半年重回 5000，摩根大通看明年下半年均价 4500-4600，瑞银 5000、摩根士丹利"
                " 5250，FxPro 则警告 3200-3300——机构对 2027 年的目标价从 3200 到 5250 都有；④Kitco 12-18 周度调查：华尔街分析师仅"
                " 23% 看涨、31% 看跌、46% 观望；⑤对普通人的用法：这些数字是方向参照不是买入信号，短期仓位还是按 3595/3550 这些技术位"
                "和周三 PCE 的结果来定。"
            ),
            "source": "新浪财经 12-21、东方财富网 12-21",
        },
    ],
    "chart": {
        "labels": labels,
        "values": values,
        "events": events,
        "source": (
            "伦敦金 XAUUSD 日线收盘（新浪财经 hf_XAU 日 K 与实时报价为主，媒体口径交叉校验）。12-19、12-20 周末休市沿用 12-18 "
            f"收盘 3658.02；12-21 早报 11:05 快照 {X21_SNAPSHOT:.2f} 已按纽约收盘回填为 {X21_CLOSE:.2f}（{X21_CHG:.2f}%）；12-22 为 "
            f"{XQ_TIME[:5]} 盘中实时价 {XAU:.2f}（次日早报按收盘回填）。常规日更滚动：丢 11-22，补 12-22，events 索引 -1。"
        ),
    },
}

raw = json.dumps(brief, ensure_ascii=False, indent=2)
assert "%%" not in raw, "产物含双百分号"
assert "\ufffd" not in raw
assert "`" not in raw
assert "**" not in raw

OUT = os.path.join(BASE, "daily", "2026-12-22.json")
assert not os.path.exists(OUT), "daily 文件已存在，幂等中止"
open(OUT, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", OUT)
print("chars", len(raw))
print("advice", len(advice))
print("NOW", NOW, "| HERO", round(HERO, 2), "| HERO_CHG", round(HERO_CHG, 3), "| XAU", XAU, "| XAU_CHG", round(XAU_CHG, 3))
print("AU_CHG", round(AU_CHG, 3), "| TD_CHG", round(TD_CHG, 3), "| FX_CHG", round(FX_CHG, 3), "| AMP", round(AMP, 3),
      "| ON_DISC", round(ON_DISC, 2), "| CNH_DISC", round(CNH_DISC, 2), "| AU_DISC", round(AU_DISC, 2), "| AU_OVER", round(AU_OVER, 2))
print("X21_CHG", round(X21_CHG, 3), "| X21_DIFF", round(X21_DIFF, 2), "| X21_HERO_GAP", round(X21_HERO_GAP, 2), "| HERO_PP", round(HERO_PP, 3))
