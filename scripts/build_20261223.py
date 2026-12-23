# -*- coding: utf-8 -*-
"""构建 2026-12-23（周三）早报 JSON。纯 f-string；产物级门禁 assert。
周三正常开盘：伦敦金/AU9999/中间价全部为 12-23 实时或当日值；
图表常规日更：丢 11-23、补 12-23；并把 12-22 的盘中快照 3613.94 按纽约收盘回填为 3599.32。"""
import json, os, re
from decimal import Decimal, ROUND_HALF_UP

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = json.load(open(os.path.join(BASE, "daily", "2026-12-22.json"), encoding="utf-8"))
QRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "q_20261223.txt"), encoding="utf-8").read()
KRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "k_xau_20261223.txt"), encoding="utf-8").read()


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
    assert arr[12] == "2026-12-23", arr[12]

XAU = float(qx[0]); XAU_PREV = float(qx[7]); XAU_OPEN = float(qx[8])
XAU_HIGH = float(qx[4]); XAU_LOW = float(qx[5]); XQ_TIME = qx[6]
assert XQ_TIME == "09:20:00", XQ_TIME

mk = re.search(r'var _XAU=\(\[(.*)\]\);', KRAW, re.S)
KARR = json.loads("[" + mk.group(1) + "]")
KD = {r["date"]: r for r in KARR}
k21 = KD["2026-12-21"]; k18 = KD["2026-12-18"]; k22 = KD["2026-12-22"]
assert abs(float(k22["close"]) - XAU_PREV) < 1e-6
assert abs(float(k21["close"]) - 3618.68) < 1e-6
assert abs(float(k22["high"]) - 3629.84) < 1e-6 and abs(float(k22["low"]) - 3567.83) < 1e-6
assert abs(float(k22["open"]) - 3620.14) < 1e-6
assert abs(float(k18["close"]) - 3658.02) < 1e-6

AU = float(qa[0]); AU_PREV = float(qa[7]); AU_OPEN = float(qa[8])
AU_HIGH = float(qa[4]); AU_LOW = float(qa[5]); AQ_TIME = qa[6]
assert AQ_TIME == "09:20:35", AQ_TIME
TD = float(qt[0]); TD_PREV = float(qt[7]); TD_OPEN = float(qt[8])
TD_HIGH = float(qt[4]); TD_LOW = float(qt[5]); TQ_TIME = qt[6]
assert abs(TD_PREV - 777.98) < 1e-6

RATE = 6.7081       # 12-23 中间价（12-22 为 6.7060，调贬 21 基点）
FXP = 6.7060
CNY_ON = float(qu[2])   # 6.7079 在岸即期最新（qu[1]=6.7065 为昨收/开盘参考位）
CNH = float(qc[1])      # 6.7114 离岸 09:20
DXY = float(qd[1])      # 106.1657
X22_CLOSE = 3599.32
X21_CLOSE = 3618.68
X18_CLOSE = 3658.02
X22_LOW = 3567.83
X22_HIGH = 3629.84
X22_OPEN = 3620.14
X22_SNAPSHOT = 3613.94
AU22_CLOSE = 778.27
AU21_CLOSE = 789.58
AU22_HIGH = 793.00
AU22_LOW = 776.56
AU22_OPEN = 787.49
AU22_WAVG = 780.25
TD22_CLOSE = 777.98
TD22_CHG = -1.47
SHFE22 = 778.32
DATE = "2026-12-23"
NOW = os.environ.get("NOW", "2026-12-23 09:24")
assert NOW.startswith("2026-12-23 ")


def f1(v):
    return str(Decimal(str(round(v, 2))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def cny(usd, r=None):
    return usd * (r if r else RATE) / 31.1035


def y(usd):
    return int(round(cny(usd)))


def pair(a, b):
    return f"{a}-{b} 美元（约 {y(a)}-{y(b)} 元/克）"


p_buy1 = pair(3570, 3585)
p_buy2 = pair(3530, 3550)
p_sell1 = pair(3620, 3640)
p_sell2 = pair(3660, 3680)
p_stop = pair(3510, 3520)
assert p_buy1 == "3570-3585 美元（约 770-773 元/克）", p_buy1
assert p_buy2 == "3530-3550 美元（约 761-766 元/克）", p_buy2
assert p_sell1 == "3620-3640 美元（约 781-785 元/克）", p_sell1
assert p_sell2 == "3660-3680 美元（约 789-794 元/克）", p_sell2
assert p_stop == "3510-3520 美元（约 757-759 元/克）", p_stop

HERO = cny(XAU)
HERO_PREV = cny(XAU_PREV, FXP)      # 12-22 收盘 × 12-22 中间价 6.7060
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
ON_DISC = abs(HERO - ON_CNY)
CNH_DISC = CNH_CNY - HERO
HERO_PP = HERO_CHG - XAU_CHG
AU_DISC = AU - HERO
AU_OVER = AU * 31.1035 / RATE - XAU

# 12-22 回填核算
X22_CHG = (X22_CLOSE / X21_CLOSE - 1) * 100
X22_DIFF21 = X22_CLOSE - X21_CLOSE
X22_AMP = (X22_HIGH - X22_LOW) / X21_CLOSE * 100
X22_SNAP_DIFF = X22_SNAPSHOT - X22_CLOSE
X22_SNAP_CNY = X22_SNAP_DIFF * FXP / 31.1035
X22_HERO_CLOSE = cny(X22_CLOSE, FXP)
X22_HERO_SNAP = cny(X22_SNAPSHOT, FXP)
X22_HERO_GAP = X22_HERO_SNAP - X22_HERO_CLOSE
AU22_CHG = (AU22_CLOSE / AU21_CLOSE - 1) * 100
AU22_DIFF = AU22_CLOSE - AU21_CLOSE
X22_VS18 = (X22_CLOSE / X18_CLOSE - 1) * 100

assert round(HERO, 1) == 776.7, HERO
assert round(HERO_PREV, 1) == 776.0, HERO_PREV
assert round(HERO_CHG, 2) == 0.09, HERO_CHG
assert round(XAU_CHG, 2) == 0.06, XAU_CHG
assert round(AU_CHG, 2) == 0.04, AU_CHG
assert round(TD_CHG, 2) == 0.01, TD_CHG
assert round(FX_CHG, 2) == 0.03, FX_CHG
assert round(AMP, 2) == 0.40, AMP
assert round(HI_PCT, 2) == 0.30, HI_PCT
assert round(OPEN_GAP, 2) == 4.07, OPEN_GAP
assert round(XAU_DIFF, 2) == 2.15, XAU_DIFF
assert round(AU_DIFF, 2) == 0.28, AU_DIFF
assert round(ON_DISC, 2) == 0.02, ON_DISC
assert round(CNH_DISC, 1) == 0.4, CNH_DISC
assert round(HERO_PP, 2) == 0.03, HERO_PP
assert round(AU_DISC, 1) == 1.8, AU_DISC
assert round(AU_OVER, 1) == 8.4, AU_OVER
assert round(X22_CHG, 2) == -0.54, X22_CHG
assert round(X22_DIFF21, 2) == -19.36, X22_DIFF21
assert round(X22_AMP, 2) == 1.71, X22_AMP
assert round(X22_SNAP_DIFF, 2) == 14.62, X22_SNAP_DIFF
assert round(X22_SNAP_CNY, 1) == 3.2, X22_SNAP_CNY
assert round(X22_HERO_CLOSE, 1) == 776.0, X22_HERO_CLOSE
assert round(X22_HERO_SNAP, 1) == 779.2, X22_HERO_SNAP
assert round(X22_HERO_GAP, 1) == 3.2, X22_HERO_GAP
assert round(AU22_CHG, 2) == -1.43, AU22_CHG
assert round(AU22_DIFF, 2) == -11.31, AU22_DIFF
assert round(X22_VS18, 2) == -1.60, X22_VS18
assert 3595 < XAU < 3610 and 3590 < XAU_PREV < 3610
assert 776 < AU < 781 and 774 < AU_PREV < 780
assert abs(CNY_ON - 6.7079) < 1e-6 and abs(CNH - 6.7114) < 1e-6
assert 106.1 < DXY < 106.2
assert abs(ON_DISC) < 0.2 and abs(CNH_DISC) < 0.8

for usd, exp in [(3570, 770), (3585, 773), (3530, 761), (3550, 766),
                 (3620, 781), (3640, 785), (3660, 789), (3680, 794),
                 (3510, 757), (3520, 759), (3560, 768), (3567.83, 769),
                 (3622, 781), (3655, 788), (3660.0, 789), (3568, 770)]:
    assert y(usd) == exp, (usd, y(usd), cny(usd), exp)

hero_note = (
    f"实际以银行挂牌为准。口径三层：①昨天 12-22 是完整交易日——昨天早报 10:43 报的 779.2 是盘中快照（对应伦敦金 {X22_SNAPSHOT:.2f}），"
    f"12-22 盘中最低 {X22_LOW:.2f}、实际纽约收盘 {X22_CLOSE:.2f}（{X22_CHG:.2f}%，对 12-21 收盘 {X21_CLOSE:.2f}），按 12-22 中间价 "
    f"{FXP:.4f} 折算应为 {X22_HERO_CLOSE:.1f} 元/克，别拿昨天的 779.2 直接减（会误算成跌，实际按收盘算是 {X22_HERO_CLOSE:.1f}→{HERO:.1f}、"
    f"涨 {HERO_CHG:.2f}%）；今天 hero 以 12-22 收盘 {X22_CLOSE:.2f} 为昨收基准、按今天中间价 {RATE:.4f} 折算 {HERO:.1f}，{HERO_CHG:.2f}% 就是这么来的。"
    f"②汇率：中间价 {RATE:.4f} 比 12-22 的 {FXP:.4f} 调贬 21 个基点（人民币贬值 {FX_CHG:.2f}%），使 hero 的 +{HERO_CHG:.2f}% 比伦敦金本身的 "
    f"+{XAU_CHG:.2f}% 多涨 {HERO_PP:.2f} 个百分点。③按中间价折算 {HERO:.1f}，与按在岸即期 {CNY_ON:.4f} 折算的 {ON_CNY:.1f} 几乎一致"
    f"（差 {ON_DISC:.2f} 元/克），比按离岸 {CNH:.4f} 折算的 {CNH_CNY:.1f} 低约 {CNH_DISC:.1f} 元/克。"
)

advice = (
    f"今 {XAU:.1f}（+{XAU_CHG:.2f}%）弱反抽。买：{p_buy1} 试、{p_buy2} 加；"
    f"卖：{p_sell1} 减、{p_sell2} 止盈，破 {p_stop} 止损。今晚 PCE，别重仓。"
)
assert 175 <= len(advice) <= 200, len(advice)
for token in ("3570-3585", "3530-3550", "3620-3640", "3660-3680", "3510-3520"):
    assert token in advice, token

# ---- 图表滚动：常规日更，丢 11-23，补 12-23，events 索引 -1；12-22 点回填为收盘 3599.32 ----
labels = PREV["chart"]["labels"][1:] + ["12-23"]
vals = list(PREV["chart"]["values"][1:])
assert len(vals) == 29 and len(labels) == 30
assert labels[0] == "11-24" and labels[-3] == "12-21" and labels[-2] == "12-22" and labels[-1] == "12-23"
assert vals[0] == 3555.8 and vals[23] == 3694.65 and vals[27] == 3618.68 and vals[28] == 3613.94, (vals[0], vals[23], vals[27], vals[28])
assert vals[24] == 3658.02 and vals[25] == 3658.02 and vals[26] == 3658.02
vals[-1] = X22_CLOSE
values = vals + [round(XAU, 2)]
assert len(labels) == len(values) == 30
assert values[24] == 3658.02 and values[25] == 3658.02 and values[26] == 3658.02
assert values[27] == 3618.68 and values[28] == 3599.32 and values[29] == 3601.47, values[-5:]

events = []
for e in PREV["chart"]["events"]:
    ni = e["index"] - 1
    if ni < 0:
        continue
    if e["date"] == "12-22":
        events.append({
            "index": ni,
            "date": "12-22",
            "text": (
                f"12-22 周二三连跌、失守 3600：06:00 重开今开 {X22_OPEN:.2f}（较 12-21 收盘 {X21_CLOSE:.2f} 高开 1.46 美元），盘初冲高 "
                f"{X22_HIGH:.2f}（+0.31%）后回落，美盘一度砸到 {X22_LOW:.2f}（11-27 以来最低、跌破 3600），纽约收盘 {X22_CLOSE:.2f}"
                f"（{X22_DIFF21:+.2f}／{X22_CHG:.2f}%），日内振幅 {X22_AMP:.2f}%。驱动：①胡塞武装称对沙特发动三轮袭击（奥斯曼尼亚天然气"
                "处理厂、利雅得沙特阿美设施、吉赞港），伊朗革命卫队称霍尔木兹海峡四艘油轮遭爆炸起火 → 布伦特 2 月合约盘中破 94、收 93.90"
                "（+3.6%），WTI 2 月合约收 84.34（+3.3%）→ 能源通胀担忧升温 → 加息预期强化；②10 年期美债收益率 5.009%、30 年期 5.409% "
                "六连涨，CME 1 月加息 25bp 概率 83%-85%、3 月再加约 60%；③美元指数收 106.12（-0.05%）仍在 21 个月高位附近；④美国 12 月"
                "消费者信心 92.2（预期 102.0）、众议院通过芯片出口管制法案拖累纳指 -1.08%、费半 -4.57%，但避险没能托住金价。国内：Au99.99 "
                f"日盘收 {AU22_CLOSE:.2f}（{AU22_CHG:.2f}%，对 12-21 日盘收 {AU21_CLOSE:.2f}；开 {AU22_OPEN:.2f}／高 {AU22_HIGH:.2f}／低 "
                f"{AU22_LOW:.2f}），Au(T+D) 收 {TD22_CLOSE:.2f}（{TD22_CHG:.2f}%），沪金主力 {SHFE22:.2f}（-1.52%），金饰周大福 1095"
                f"（-1.44%）集体跌破 1100；中间价 {FXP:.4f}（调升 23 基点）。注：12-22 早报 10:43 报 {X22_SNAPSHOT:.2f}（hero 779.2）为盘中"
                f"快照，已按纽约收盘回填为 {X22_CLOSE:.2f}（差 {X22_SNAP_DIFF:.2f} 美元≈{X22_SNAP_CNY:.1f} 元/克，按收盘折算 hero 应为 "
                f"{X22_HERO_CLOSE:.1f}）。"
            ),
        })
    else:
        events.append({"index": ni, "date": e["date"], "text": e["text"]})
assert len(events) == 29 and events[0]["index"] == 0 and events[-1]["index"] == 28
assert events[-1]["date"] == "12-22"

events.append({
    "index": 29,
    "date": "12-23",
    "text": (
        f"12-23 周三亚市围绕 3600 拉锯：承接 12-22 纽约收盘 {X22_CLOSE:.2f}，06:00 重开今开 {XAU_OPEN:.2f}（高开 {OPEN_GAP:.2f} 美元），"
        f"盘初冲高 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%）后回落，一度探 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（{XAU_DIFF:+.2f}／{XAU_CHG:+.2f}%），"
        "日内振幅 0.40%。焦点全在今晚 21:30：美国 11 月 PCE（整体预期 3.7%、核心 3.3%-3.4%）与三季度实际 GDP 终值同发，CME 1 月加息 "
        "25bp 概率 83%-85%、3 月再加约 60%；10 年期美债 5.009%、30 年期 5.409% 六连涨，美元指数 106.17（+0.05%）。国内：Au99.99 夜盘"
        f"（12-22 20:00 起、归属 12-23）开 {AU_OPEN:.2f}、最低 {AU_LOW:.2f}（对应外盘 {X22_LOW:.2f} 那一波），日盘 09:00 开盘后，{AQ_TIME} "
        f"报 {AU:.2f}（{AU_CHG:+.2f}%，基准 12-22 日盘收盘 {AU_PREV:.2f}；高 {AU_HIGH:.2f}），黄金 T+D {TD:.2f}（{TD_CHG:+.2f}%，昨结 "
        f"{TD_PREV:.2f}），沪金主力 12-22 收 {SHFE22:.2f}（-1.52%）；中间价 {RATE:.4f}（调贬 21 基点，人民币小幅贬值），在岸 "
        f"{CNY_ON:.4f}、离岸 {CNH:.4f}。注：本点为 {XQ_TIME[:5]} 盘中实时价，次日早报按收盘回填。"
    ),
})
assert len(events) == 30
assert [e["index"] for e in events] == list(range(30))
for e in events:
    assert labels[e["index"]] == e["date"], (e["index"], e["date"], labels[e["index"]])

brief = {
    "_meta": {
        "updated": (
            f"{NOW} CST（周三正常开盘：伦敦金 06:00 重开、上金所 09:00 开盘，价格为 09:20 盘中实时口径；"
            "标称 09:00 触发、实际约 09:20 触发，延迟约 20 分钟（<360 分钟，未触发延迟标注）；"
            f"伦敦金 {XAU:.2f}（+{XAU_CHG:.2f}%）、hero {HERO:.1f}（+{HERO_CHG:.2f}%）、AU9999 {AU:.2f}（+{AU_CHG:.2f}%）、"
            f"中间价 {RATE:.4f}（调贬 21 基点）；updateTime 固定 09:00）"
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
    "weekday": "周三",
    "title": "今日金价早报",
    "updateTime": "09:00",
    "prices": [
        {
            "label": "招行积存金买入价",
            "value": f1(HERO),
            "unit": "¥/克",
            "change": round(HERO_CHG, 2),
            "hero": True,
            "source": (
                f"估算：伦敦金×中间价÷31.1035（{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}）。周三国际盘延续，今开 {XAU_OPEN:.2f}、"
                f"高 {XAU_HIGH:.2f}、低 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（+{XAU_CHG:.2f}%），为盘中实时口径、非收盘价；昨收基准 "
                f"{XAU_PREV:.2f}＝12-22 纽约收盘（12-22 早报 10:43 的 {X22_SNAPSHOT:.2f} 为快照，已按收盘回填）"
            ),
            "note": hero_note,
        },
        {
            "label": "上海金 AU9999",
            "value": f1(AU),
            "unit": "¥/克",
            "change": round(AU_CHG, 2),
            "source": (
                f"上海黄金交易所：12-23 交易日夜盘段自 12-22 20:00 起（新浪今开 {AU_OPEN:.2f}），夜盘最低 {AU_LOW:.2f}、最高 "
                f"{AU_HIGH:.2f}；今天日盘 09:00 开盘后 {AQ_TIME} 报 {AU:.2f}，较 12-22 日盘收盘 {AU_PREV:.2f} 涨 {AU_DIFF:.2f}／"
                f"+{AU_CHG:.2f}%；12-22 日盘收 {AU_PREV:.2f}（{AU22_CHG:.2f}%，对 12-21 的 {AU21_CLOSE:.2f}；开 {AU22_OPEN:.2f}／高 "
                f"{AU22_HIGH:.2f}／低 {AU22_LOW:.2f}，加权均价 {AU22_WAVG:.2f}，成交 9,886.06 千克，SGE 官方 Dailyhq）。黄金 T+D {TQ_TIME} "
                f"报 {TD:.2f}（昨结 {TD_PREV:.2f}，+{TD_CHG:.2f}%；日内 {TD_LOW:.2f}-{TD_HIGH:.2f}）。沪金主力 12-22 收 {SHFE22:.2f}"
                f"（-1.52%，同花顺口径）。交叉：AU9999 {AU:.2f} 比按伦敦金 {XAU:.2f}×中间价 {RATE:.4f} 折算的 {HERO:.1f} 高约 "
                f"{AU_DISC:.1f} 元/克（折外盘约 {AU * 31.1035 / RATE:.1f} 美元，比 {XQ_TIME[:5]} 报价高约 {AU_OVER:.1f} 美元），内盘仍小幅升水。"
            ),
        },
        {
            "label": "美元汇率",
            "value": f"{RATE:.2f}",
            "unit": "USD/CNY",
            "change": round(FX_CHG, 2),
            "source": (
                f"中国外汇交易中心 12-23 中间价 {RATE:.4f}（较 12-22 的 {FXP:.4f} 调贬 21 个基点，人民币小幅贬值；证券时报、每日经济"
                f"新闻、金十数据三源一致）；12-23 在岸即期 {CNY_ON:.4f}（03:00 新浪，12-22 收 6.70779）、离岸 09:20 报 {CNH:.4f}、美元指数 "
                f"106.17（09:20，12-22 收 106.12）。涨跌幅 +{FX_CHG:.2f}%＝{RATE:.4f}／{FXP:.4f}-1：人民币贬值会小幅抬高以人民币计价的"
                f"黄金折算价，所以 hero 的 +{HERO_CHG:.2f}% 比伦敦金本身的 +{XAU_CHG:.2f}% 多涨 {HERO_PP:.2f} 个百分点。"
            ),
        },
        {
            "label": "伦敦金 XAUUSD",
            "value": f1(XAU),
            "unit": "$/盎司",
            "change": round(XAU_CHG, 2),
            "source": (
                f"新浪财经 hf_XAU 与伦敦金日 K：12-23 周三今开 {XAU_OPEN:.2f}（较 12-22 纽约收盘 {XAU_PREV:.2f} 高开 {OPEN_GAP:.2f} 美元），"
                f"盘初冲高 {XAU_HIGH:.2f}（{HI_PCT:+.2f}%）后回落至 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（涨 {XAU_DIFF:.2f} 美元／"
                f"+{XAU_CHG:.2f}%），日内振幅 {AMP:.2f}%；12-22 日 K：开 {X22_OPEN:.2f}／高 {X22_HIGH:.2f}／低 {X22_LOW:.2f}／收 "
                f"{X22_CLOSE:.2f}（{X22_DIFF21:+.2f} 美元／{X22_CHG:.2f}%，对 12-21 收盘 {X21_CLOSE:.2f}），盘中跌破 3600、低点 "
                f"{X22_LOW:.2f} 为 11-27 以来最低，日内振幅 {X22_AMP:.2f}%；12-22 早报 10:43 的 {X22_SNAPSHOT:.2f} 为盘中快照、已按收盘"
                "回填。交叉源：汇通网 12-23 07:53 报亚市早盘窄幅震荡于 3605 附近、金投网 08:36 报 3602.82、金投网 09:19 报 3600.42，时点"
                "不同不矛盾。旁证：COMEX 2 月期金 12-22 收 3607.30（-0.8%，汇通）；美元指数 106.17、10 年期美债 5.009%、30 年期 5.409%"
                "（六连涨）；现货白银 12-22 收 41.57（-1.21%）；WTI 2 月合约 84.34（+3.3%）／布伦特 2 月合约 93.90（+3.6%）创近三周新高"
                "（12-22 收）。下一关：今晚 21:30 美国 11 月 PCE 与三季度 GDP 终值。"
            ),
        },
    ],
    "news": [
        {
            "tag": "美联储",
            "tagType": "fed",
            "title": "金价三连跌砸出三周新低 3567.83：今晚 21:30 PCE 是短线生死线，1 月加息概率 83%-85%",
            "explain": (
                "12-22 现货黄金跌 0.54% 收 3599.32，盘中最低 3567.83（11-27 以来最低），连续第三个交易日下跌 → 三条压制：能源涨价推高"
                "通胀担忧、10 年期美债收益率 5.009% 高位、CME 1 月加息 25bp 概率 83%-85%、3 月再加约 60% → 今晚 21:30 美国 11 月 PCE："
                "经济学家预计整体同比回落到 3.7%、核心微升到 3.4%（道明、彭博经济研究看 3.4%，部分机构看 3.3%）→ 剧本：核心 ≥3.4% → "
                "加息定价更牢，金价可能再破 3600 测 3567；明显低于 3.3% → 才有空头回补反弹，上方先看 3620/3660 均线阻力。"
            ),
            "source": "汇通网（12-23 07:53）",
            "url": "https://gold.fx678.com/content/202612230754582061.shtml",
        },
        {
            "tag": "地缘与油价",
            "tagType": "geo",
            "title": "胡塞三轮袭击沙特能源设施＋霍尔木兹四艘油轮起火，油价大涨 3%+ 创近三周新高，反而压金",
            "explain": (
                "12-22 也门胡塞武装称对沙特发动三轮袭击（东部奥斯曼尼亚天然气处理厂、利雅得沙特阿美设施、吉赞港）→ 伊朗革命卫队称"
                "霍尔木兹海峡四艘油轮遭爆炸起火 → 布伦特 2 月合约盘中破 94、收 93.90（+3.6%），WTI 2 月合约收 84.34（+3.3%），创"
                "近三周新高 → 原油是各类产品的主要投入成本 → 通胀担忧升温 → 加息预期更强 → 美债收益率与美元被推高，黄金持有成本上升 "
                "→ 12-22 金价不涨反跌 0.54% → 对小白：这轮中东冲突没给黄金送来避险买盘，油涨反而成了压在金价上的石头。"
            ),
            "source": "华尔街见闻（12-22）",
            "url": "https://wallstreetcn.com/articles/3788702",
        },
        {
            "tag": "美元与美债",
            "tagType": "fx",
            "title": "美元 106.12 高位暂歇、消费者信心骤降至 92.2、纳指跌 1.08%——黄金的避险却失灵了",
            "explain": (
                "12-22 美元指数收跌 0.05% 报 106.12，但年内仍涨约 8%、10 月以来涨 4.6%，有望创 2024 年底以来最佳季度 → 美国 12 月消费者"
                "信心指数骤降至 92.2（预期 102.0、11 月下修至 102.4），就业机会评估转差 → 同日纳指跌 1.08%、费城半导体指数暴跌 "
                "4.57%、英伟达跌 4.6%（众议院通过芯片出口管制法案）→ 按理避险该买黄金，但 10 年期美债收益率维持在 5.009%、30 年期 "
                "5.409% 六连涨 → 「高通胀+加息」的担忧盖过了避险 → 对小白：避险不是黄金的万能钥匙，实际利率不降，股市跌也托不住金价。"
            ),
            "source": "每日经济新闻（陆家嘴财经早餐 12-23）、汇通网",
            "url": "https://news.qq.com/rain/a/20261223A04I0500",
        },
        {
            "tag": "本周日历",
            "tagType": "data",
            "title": "今晚 21:30 是圣诞前最后一份 PCE：整体预期 3.7%、核心 3.3%-3.4%，机构称停止加息前 3600 附近震荡",
            "explain": (
                "北京时间 12-23 21:30 美国商务部同时公布 11 月 PCE 物价指数与三季度实际 GDP 年化终值 → 市场预期整体 PCE 同比 3.7%"
                "（前值 3.8%）、核心 3.3%（10 月 3.3% 为 2023-11 以来最高）；但道明、彭博经济研究等预测核心 3.4% → 多家全球券商预计 "
                "2027 年美联储至少加息两次、最早 1 月 26-27 日会议 → 12-22 金价已跌破 3600，今年累计跌约 17%、较 1 月约 5595 的纪录"
                "高位回撤约 35%，将创 2013 年以来最大年跌幅 → 上证报援引机构：美联储释放停止加息信号前，伦敦金或稳定在 3600 附近，若"
                "加息幅度超预期则进一步下探。"
            ),
            "source": "上海证券报·中国证券网（东方财富转载）",
            "url": "https://forex.eastmoney.com/news/11253,202612223961193855.html",
        },
        {
            "tag": "国内市场",
            "tagType": "data",
            "title": "内盘补跌：Au99.99 收 778.27（-1.43%）、金饰集体跌破 1100 元/克，上金所下调白银 T+D 延期费率",
            "explain": (
                "12-22 上海黄金交易所 Au99.99 日盘收 778.27（-1.43%，开 787.49／高 793.00／低 776.56，加权均价 780.25，成交 9,886.06 "
                "千克）、Au(T+D) 收 777.98（-1.47%），沪金主力 778.32（-1.52%）→ 12-23 早盘小幅修复：09:20 Au99.99 报 778.55"
                "（+0.04%，夜盘最低 770.10 已对应外盘 3567 那一波），T+D 778.03（+0.01%）→ 金饰端：周大福 1095（-1.44%）、周生生 "
                "1093（-1.35%）、老凤祥 1090（-1.71%）、老庙 1087（-2.07%）→ 另外上金所通知拟自 2027-01-01 起把白银延期合约延期补偿"
                "费率由万分之 1.1/日下调至万分之 1/日（降幅约 9.09%）。"
            ),
            "source": "上海黄金交易所、同花顺、陆家嘴财经早餐",
            "url": "https://m.10jqka.com.cn/20261222/c683145365.shtml",
        },
    ],
    "trend": {
        "short": (
            f"12-22 三连跌收 {X22_CLOSE:.2f}（{X22_CHG:.2f}%）破 3600，最低 {X22_LOW:.2f} 创三周新低；今亚市反抽 {XAU_HIGH:.2f} 遇阻回到 "
            f"{XAU:.1f}（+{XAU_CHG:.2f}%）。3560-3568 是刚踩过的支撑，站不回 3620/3660 就仍是弱反抽，今晚 PCE 前窄幅震荡"
        ),
        "shortVal": -1,
        "mid": "偏空：1 月加息概率 83%-85%、3 月再加约 60%，10 年美债 5.009%、30 年 5.409% 六连涨、美元 106 上方；能源涨价强化通胀到加息链条，要等核心 PCE 降温才松动",
        "midVal": -1,
        "long": "偏多：利率已在限制性区间、2027 年加息空间有限；今年金价已跌约 17%、较 1 月纪录高位回撤约 35%，中国央行连续 25 个月增持，慢变量托底",
        "longVal": 1,
        "action": "watch",
        "advice": advice,
    },
    "plan": {
        "buy": {
            "trigger": (
                f"现在 {XAU:.1f} 刚回到 3600 上方，别急着抄：等回踩 {p_buy1} 且 1 小时不再创新低，先拿三分之一仓位试——{X22_LOW:.2f} 是 "
                f"12-22 刚砸出的三周低点，汇通给的 3560 支撑就在下方；若直接跌破 3560，退到 {p_buy2} 等企稳再加，那是 12 月初低位平台的"
                f"上沿。反弹只有站回 3620 美元（约 {y(3620)} 元/克）上方才算修复，否则都只是弱反抽。"
            ),
            "price": "3570-3585 美元/盎司 先试；3530-3550 美元/盎司 加仓",
            "reason": "10 年美债 5.009%、1 月加息 85% 仍压着，3655 失守后 3620/3660 都是阻力；等前低附近不破再买，成本低一档。",
        },
        "sell": {
            "trigger": (
                f"手上的别死扛：反弹到 {p_sell1} 先减一半——3620 是 4 日均线、3640 是 12-22 早盘反抽高位；若还能冲到 {p_sell2} 再减一档"
                f"——3660 是 9 日均线、3680 是 12-21 失守的平台；如果连反抽都没有、直接跌破 {p_stop} 并收在下方，说明 12 月初 3500 一线"
                "平台也丢了，止损离场。"
            ),
            "price": "3620-3640 美元/盎司 减仓；3660-3680 美元/盎司 止盈；跌破 3510-3520 美元/盎司 止损",
            "reason": "今晚 PCE 若核心 ≥3.4% 会再压一档；反弹就是减仓窗口，跌破 3520 意味 12 月初以来的低位平台失守。",
        },
        "note": (
            f"价位按 12-23 中间价 {RATE:.4f} 折算（积存金口径同此，实际以银行挂牌为准）。今天周三正常开盘：伦敦金 06:00 重开、上金所 "
            "09:00 开盘、中间价 09:15 已发布；今晚 21:30 美国 11 月 PCE＋三季度 GDP 终值是本周最大变量，明天 12-24 美股提前收市、"
            "12-25 圣诞休市，假期流动性薄、跳空风险大，别重仓过夜。以上仅供参考，不构成投资建议。"
        ),
    },
    "teach": {
        "title": "油价大涨为什么反而压金价？——黄金怕的是「实际利率」",
        "body": (
            "<ol><li>黄金不生息，持有它的成本就是你放弃的美债利息。10 年期美债收益率（名义无风险利率）越高，拿着黄金越亏机会成本，"
            "金价越难涨。</li>"
            "<li>油价是几乎所有商品和服务的成本。12-22 胡塞袭击沙特能源设施、霍尔木兹四艘油轮起火 → 布伦特 2 月合约涨 3.6% 到 "
            "93.90、WTI 2 月合约涨 3.3% 到 84.34 → 市场担心通胀反弹 → 美联储更不敢停手（CME 1 月加息概率 85%）→ 10 年期美债收益率 "
            "5.009% 高位 → 金价反而跌 0.54% 收 3599.32。</li>"
            "<li>所以「通胀高就买黄金」只在加息预期不升温时成立。看金价先看三件套：10 年美债收益率（尤其 TIPS 实际利率）、美元指数、"
            "CME 加息概率——今晚 21:30 核心 PCE 若 ≥3.4%，就是这套链条的又一次验证；明显低于 3.3%，链条才会松。</li></ol>"
        ),
        "source": "汇通网 12-23、华尔街见闻 12-22、上海证券报 12-22",
    },
    "knowledge": [
        {
            "cat": "口径",
            "title": "昨天早报 10:43 的 3613.94 是快照：12-22 真实收盘 3599.32，按收盘折算 hero 应为 776.0",
            "summary": (
                f"12-22 纽约收盘 {X22_CLOSE:.2f}（{X22_CHG:.2f}%），比昨天早报 10:43 的 {X22_SNAPSHOT:.2f} 低 {X22_SNAP_DIFF:.2f} 美元；"
                f"hero 按 12-22 中间价 {FXP:.4f} 折算 {X22_HERO_CLOSE:.1f} 元/克（昨天报 779.2），今天 {HERO:.1f} 的 +{HERO_CHG:.2f}% 以 "
                f"{X22_CLOSE:.2f} 为基准，别拿 779.2 直接减。"
            ),
            "detail": (
                f"①昨天（12-22）早报取的是 10:43 盘中快照 {X22_SNAPSHOT:.2f}，之后一路走低，最低 {X22_LOW:.2f}（11-27 以来最低），纽约收盘 "
                f"{X22_CLOSE:.2f}（新浪日 K 与 hf_XAU 昨收一致）→ 差 {X22_SNAP_DIFF:.2f} 美元≈{X22_SNAP_CNY:.1f} 元/克；②按 12-22 中间价 "
                f"{FXP:.4f} 折算：{X22_CLOSE:.2f}×{FXP:.4f}÷31.1035＝{X22_HERO_CLOSE:.1f}，而昨天早报的 hero 779.2 是按 10:43 的 "
                f"{X22_SNAPSHOT:.2f} 算的——两个数不是同一时点，不能直接相减（779.2−{HERO:.1f}＝{779.2 - HERO:.1f} 也不代表今天跌了）；"
                f"③今天 hero {HERO:.1f}（+{HERO_CHG:.2f}%）的基准是收盘价 {X22_CLOSE:.2f} ＋ 今天中间价 {RATE:.4f}（调贬 21 基点、人民币"
                f"贬值 {FX_CHG:.2f}%），所以比伦敦金本身的 +{XAU_CHG:.2f}% 多涨 {HERO_PP:.2f} 个百分点；④图表 12-22 点已按 {X22_CLOSE:.2f} "
                f"回填，12-23 点用 09:20 实时价 {XAU:.2f}。"
            ),
            "source": "新浪财经 hf_XAU 与伦敦金日 K、中国外汇交易中心",
        },
        {
            "cat": "逻辑",
            "title": "油涨、股跌、消费者信心骤降，三件「利好黄金」的事同时发生，金价却三连跌",
            "summary": (
                "12-22 油价涨 3%+、纳指跌 1.08%、消费者信心只有 92.2（预期 102.0），黄金却跌 0.54% 收 3599.32——被 10 年美债 5.009% 与 "
                "1 月加息 85% 的预期盖过。"
            ),
            "detail": (
                "①12-22 三件看起来该利多黄金的事全发生了：胡塞袭沙特＋霍尔木兹四艘油轮起火（布伦特 2 月合约 93.90、+3.6%），纳指 -1.08%、"
                "费半 -4.57%，12 月消费者信心 92.2 远低于预期 102.0；②但金价收跌 0.54%，因为油价涨 → 通胀担忧升 → CME 1 月加息 25bp "
                "概率 85%、3 月再加约 60% → 10 年期美债收益率 5.009%、30 年期 5.409% 六连涨 → 无息黄金持有成本上升；③美元指数 106.12 "
                "虽小跌 0.05%，年内仍涨约 8%、10 月以来涨 4.6%；④对普通人的用法：避险事件只能带来短线反抽，真正决定金价方向的是实际"
                "利率——加息预期不松，别把「打仗」当买入理由。"
            ),
            "source": "汇通网 12-23、每日经济新闻 12-23、华尔街见闻 12-22",
        },
        {
            "cat": "机构",
            "title": "今晚 21:30 PCE 的三种剧本：核心 ≥3.4% 再压一档，≤3.3% 才有像样反抽",
            "summary": (
                "11 月核心 PCE 预期 3.3%-3.4%、整体 3.7%；多家券商预计 2027 年至少加息两次、最早 1 月 26-27 日会议；机构认为停止加息"
                "信号出现前伦敦金或在 3600 附近震荡。"
            ),
            "detail": (
                "①日历：北京时间 12-23 21:30 美国商务部同时发 11 月 PCE 与三季度实际 GDP 年化终值，24 日美股提前收市、25 日休市，数据"
                "在薄流动性里容易被放大；②预期分歧：整体同比预期 3.7%（前值 3.8%）；核心 3.3%（10 月 3.3% 为 2023-11 以来最高）是彭博"
                "调查与花旗口径，道明、彭博经济研究看 3.4%，野村中值也偏 3.4%；③金价年内已跌约 17%、较 1 月约 5595 的纪录高位回撤约 "
                "35%，将创 2013 年以来最大年跌幅；④用法：核心 ≥3.4% → 先看 3567.83 前低能否守住；明显低于 3.3% → 才可能反抽 3620-3640；"
                "不要猜数据赌方向，等公布后 30 分钟再动。"
            ),
            "source": "上海证券报 12-22、汇通网 12-23、金十数据 12-23",
        },
    ],
    "chart": {
        "labels": labels,
        "values": values,
        "events": events,
        "source": (
            "伦敦金 XAUUSD 日线收盘（新浪财经 hf_XAU 日 K 与实时报价为主，媒体口径交叉校验）。12-19、12-20 周末休市沿用 12-18 收盘 "
            f"{X18_CLOSE:.2f}；12-21 收 {X21_CLOSE:.2f}（-1.08%）；12-22 早报 10:43 快照 {X22_SNAPSHOT:.2f} 已按纽约收盘回填为 "
            f"{X22_CLOSE:.2f}（{X22_CHG:.2f}%，盘中低 {X22_LOW:.2f} 创三周新低）；12-23 为 09:20 盘中实时价 {XAU:.2f}（次日早报按收盘回填）。"
            "常规日更滚动：丢 11-23，补 12-23，events 索引 -1。"
        ),
    },
}

raw = json.dumps(brief, ensure_ascii=False, indent=2)
assert "%%" not in raw, "产物含双百分号"
assert "\ufffd" not in raw
assert "`" not in raw
assert "**" not in raw

OUT = os.path.join(BASE, "daily", "2026-12-23.json")
assert not os.path.exists(OUT), "daily 文件已存在，幂等中止"
open(OUT, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", OUT)
print("chars", len(raw))
print("advice", len(advice))
print("NOW", NOW, "| HERO", round(HERO, 2), "| HERO_CHG", round(HERO_CHG, 3), "| XAU", XAU, "| XAU_CHG", round(XAU_CHG, 3))
print("AU_CHG", round(AU_CHG, 3), "| TD_CHG", round(TD_CHG, 3), "| FX_CHG", round(FX_CHG, 3), "| AMP", round(AMP, 3),
      "| AU_DISC", round(AU_DISC, 2), "| AU_OVER", round(AU_OVER, 2), "| HERO_PP", round(HERO_PP, 3))
print("X22_CHG", round(X22_CHG, 3), "| X22_SNAP_DIFF", round(X22_SNAP_DIFF, 2), "| X22_SNAP_CNY", round(X22_SNAP_CNY, 2),
      "| X22_HERO_GAP", round(X22_HERO_GAP, 2), "| X22_AMP", round(X22_AMP, 3))
