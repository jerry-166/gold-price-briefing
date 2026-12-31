# -*- coding: utf-8 -*-
"""构建 2026-12-31（周四）早报 JSON。纯 f-string；产物级门禁 assert。
跨期补跑：上一期 12-23，中间缺 12-24/25/28/29/30 五个交易日（周末 12-26/27 非必跑）。
图表滚 8 天（丢 11-24..12-01，补 12-24..12-31），events 索引 -8；
12-23 盘中快照 3601.47 按纽约收盘 3624.21 回填。"""
import json, os, re
from decimal import Decimal, ROUND_HALF_UP

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = json.load(open(os.path.join(BASE, "daily", "2026-12-23.json"), encoding="utf-8"))
QRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "q_20261231.txt"), encoding="utf-8").read()
KRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "k_xau_20261231.txt"), encoding="utf-8").read()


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
    assert arr[12] == "2026-12-31", arr[12]

XAU = float(qx[0]); XAU_PREV = float(qx[7]); XAU_OPEN = float(qx[8])
XAU_HIGH = float(qx[4]); XAU_LOW = float(qx[5]); XQ_TIME = qx[6]
assert XQ_TIME == "10:25:00", XQ_TIME

mk = re.search(r'var _xau=\(\[(.*)\]\);', KRAW, re.S)
KARR = json.loads("[" + mk.group(1) + "]")
KD = {r["date"]: r for r in KARR}
k23 = KD["2026-12-23"]; k24 = KD["2026-12-24"]; k28 = KD["2026-12-28"]
k29 = KD["2026-12-29"]; k30 = KD["2026-12-30"]
assert abs(float(k23["close"]) - 3624.21) < 1e-6
assert abs(float(k24["close"]) - 3636.758) < 1e-6
assert abs(float(k28["close"]) - 3594.452) < 1e-6
assert abs(float(k29["close"]) - 3543.092) < 1e-6
assert abs(float(k30["close"]) - 3526.396) < 1e-6
assert abs(float(k30["close"]) - XAU_PREV) < 0.01
assert "2026-12-25" not in KD and "2026-12-26" not in KD and "2026-12-27" not in KD

AU = float(qa[0]); AU_PREV = float(qa[7]); AU_OPEN = float(qa[8])
AU_HIGH = float(qa[4]); AU_LOW = float(qa[5]); AQ_TIME = qa[6]
assert AQ_TIME == "10:25:08", AQ_TIME
assert abs(AU_PREV - 765.53) < 1e-6 and abs(AU_OPEN - 760.10) < 1e-6
TD = float(qt[0]); TD_PREV = float(qt[7]); TD_OPEN = float(qt[8])
TD_HIGH = float(qt[4]); TD_LOW = float(qt[5]); TQ_TIME = qt[6]
assert abs(TD_PREV - 765.61) < 1e-6

RATE = 6.6988       # 12-31 中间价（12-30 为 6.6998，调升 10 基点）
FXP = 6.6998
CNY_ON = float(qu[2])   # 10:24 在岸即期最新 6.6660
CNH = float(qc[1])      # 10:25 离岸 6.6666
DXY = float(qd[1])      # 107.0506
X23_SNAP = 3601.47
X23_CLOSE = 3624.21
X23_OPEN = 3603.39
X23_HIGH = 3625.991
X23_LOW = 3568.009
X24_CLOSE = 3636.758
X25_CLOSE = 3636.758   # 圣诞休市沿用
X28_CLOSE = 3594.452
X29_CLOSE = 3543.092
X30_CLOSE = 3526.396
X30_LOW = 3513.474
X30_HIGH = 3572.874
X30_OPEN = 3546.567
X29_OPEN = 3590.816; X29_HIGH = 3623.951; X29_LOW = 3537.409
X28_OPEN = 3637.829; X28_HIGH = 3643.071; X28_LOW = 3581.531
X24_OPEN = 3624.004; X24_HIGH = 3662.637; X24_LOW = 3606.472
X18_CLOSE = 3658.02
AU23_CLOSE = 785.59 - 6.19  # 仅用于 12-24 事件不写 12-23 收盘
AU24 = 785.59; AU25 = 782.25; AU28 = 775.94; AU29 = 778.90; AU30 = 765.53
DATE = "2026-12-31"
NOW = os.environ.get("NOW", "2026-12-31 10:27")
assert NOW.startswith("2026-12-31 ")


def f1(v):
    return str(Decimal(str(round(v, 2))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def cny(usd, r=None):
    return usd * (r if r else RATE) / 31.1035


def y(usd):
    return int(round(cny(usd)))


def pair(a, b):
    return f"{a}-{b} 美元（约 {y(a)}-{y(b)} 元/克）"


p_buy1 = pair(3500, 3515)
p_buy2 = pair(3450, 3470)
p_sell1 = pair(3560, 3572)
p_sell2 = pair(3595, 3610)
p_stop = pair(3420, 3430)
assert p_buy1 == "3500-3515 美元（约 754-757 元/克）", p_buy1
assert p_buy2 == "3450-3470 美元（约 743-747 元/克）", p_buy2
assert p_sell1 == "3560-3572 美元（约 767-769 元/克）", p_sell1
assert p_sell2 == "3595-3610 美元（约 774-777 元/克）", p_sell2
assert p_stop == "3420-3430 美元（约 737-739 元/克）", p_stop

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
HERO_PP = HERO_CHG - XAU_CHG
AU_DISC = AU - HERO
AU_OVER = AU * 31.1035 / RATE - XAU
AU_ONSHORE = AU - ON_CNY

# 12-23 回填核算
X23_CHG = (X23_CLOSE / 3599.32 - 1) * 100
X23_DIFF = X23_CLOSE - 3599.32
X23_AMP = (X23_HIGH - X23_LOW) / 3599.32 * 100
X23_SNAP_DIFF = X23_CLOSE - X23_SNAP
X23_SNAP_CNY = X23_SNAP_DIFF * 6.7081 / 31.1035
X23_HERO_CLOSE = cny(X23_CLOSE, 6.7081)
X23_HERO_SNAP = cny(X23_SNAP, 6.7081)
NAIVE_CHG = (HERO / 776.7 - 1) * 100
CUM_CHG = (HERO / X23_HERO_CLOSE - 1) * 100
CUM_XAU = (XAU / X23_CLOSE - 1) * 100
CUM_RATE = (RATE / 6.7081 - 1) * 100
CUM_PP = CUM_CHG - CUM_XAU
# 12-24..12-30 各日涨跌
D24 = (X24_CLOSE / X23_CLOSE - 1) * 100
D28 = (X28_CLOSE / X24_CLOSE - 1) * 100
D29 = (X29_CLOSE / X28_CLOSE - 1) * 100
D30 = (X30_CLOSE / X29_CLOSE - 1) * 100
W24 = (X24_CLOSE / X18_CLOSE - 1) * 100
D30_AMP = (X30_HIGH - X30_LOW) / X29_CLOSE * 100
D29_AMP = (X29_HIGH - X29_LOW) / X28_CLOSE * 100
D28_AMP = (X28_HIGH - X28_LOW) / X24_CLOSE * 100
D24_AMP = (X24_HIGH - X24_LOW) / X23_CLOSE * 100
YTD = (X30_CLOSE / 5594.82 - 1) * 100

assert round(HERO, 1) == 761.3, HERO
assert round(HERO_PREV, 1) == 759.6, HERO_PREV
assert round(HERO_CHG, 2) == 0.22, HERO_CHG
assert round(XAU_CHG, 2) == 0.24, XAU_CHG
assert round(AU_CHG, 2) == -0.60, AU_CHG
assert round(TD_CHG, 2) == -0.73, TD_CHG
assert round(FX_CHG, 2) == -0.01, FX_CHG
assert round(AMP, 2) == 0.78, AMP
assert round(HI_PCT, 2) == 0.28, HI_PCT
assert round(OPEN_GAP, 2) == -0.62, OPEN_GAP
assert round(XAU_DIFF, 2) == 8.34, XAU_DIFF
assert round(AU_DIFF, 2) == -4.56, AU_DIFF
assert round(ON_DISC, 1) == 3.7, ON_DISC
assert round(abs(CNH_DISC), 1) == 3.7, CNH_DISC
assert round(HERO_PP, 2) == -0.01, HERO_PP
assert round(AU_DISC, 1) == -0.3, AU_DISC
assert round(AU_OVER, 1) == -1.4, AU_OVER
assert round(AU_ONSHORE, 1) == 3.4, AU_ONSHORE
assert round(X23_CHG, 2) == 0.69, X23_CHG
assert round(X23_DIFF, 2) == 24.89, X23_DIFF
assert round(X23_AMP, 2) == 1.61, X23_AMP
assert round(X23_SNAP_DIFF, 2) == 22.74, X23_SNAP_DIFF
assert round(X23_SNAP_CNY, 1) == 4.9, X23_SNAP_CNY
assert round(X23_HERO_CLOSE, 1) == 781.6, X23_HERO_CLOSE
assert round(X23_HERO_SNAP, 1) == 776.7, X23_HERO_SNAP
assert round(NAIVE_CHG, 2) == -1.99, NAIVE_CHG
assert round(CUM_CHG, 2) == -2.60, CUM_CHG
assert round(CUM_XAU, 2) == -2.47, CUM_XAU
assert round(CUM_RATE, 2) == -0.14, CUM_RATE
assert round(CUM_PP, 2) == -0.14, CUM_PP
assert round(D24, 2) == 0.35, D24
assert round(D28, 2) == -1.16, D28
assert round(D29, 2) == -1.43, D29
assert round(D30, 2) == -0.47, D30
assert round(W24, 2) == -0.58, W24
assert round(D30_AMP, 2) == 1.68, D30_AMP
assert round(D29_AMP, 2) == 2.41, D29_AMP
assert round(D28_AMP, 2) == 1.69, D28_AMP
assert round(D24_AMP, 2) == 1.55, D24_AMP
assert 3530 < XAU < 3540 and 3520 < XAU_PREV < 3535
assert 758 < AU < 763 and 764 < AU_PREV < 767
assert abs(CNY_ON - 6.6660) < 1e-6 and abs(CNH - 6.6666) < 1e-6
assert abs(DXY - 107.0506) < 1e-6
assert abs(ON_DISC) < 4.5 and abs(CNH_DISC) < 4.5

# 全部出现过的美元价位/区间统一用同一组变量复核（防 BUG-043）
for usd, exp in [(3500, 754), (3515, 757), (3450, 743), (3470, 747),
                 (3560, 767), (3572, 769), (3595, 774), (3610, 777),
                 (3420, 737), (3430, 739), (3534.74, 761), (3526.40, 759),
                 (3509.10, 756), (3513.47, 757), (3550, 765), (3546, 764),
                 (3624.21, 781), (3636.76, 783), (3594.45, 774), (3543.09, 763),
                 (3426, 738)]:
    assert y(usd) == exp, (usd, y(usd), cny(usd), exp)

hero_note = (
    f"实际以银行挂牌为准。口径四层：①上一期早报停在 12-23（09:20 快照 {X23_SNAP:.2f}、hero 776.7），此后 12-24、12-25、12-28、"
    f"12-29、12-30 五期缺跑；12-23 实际纽约收盘 {X23_CLOSE:.2f}（+0.69%，对 12-22 收盘 3599.32），按 12-23 中间价 6.7081 折算 "
    f"hero 应为 {X23_HERO_CLOSE:.1f}，别拿 776.7 直接减今天的 {HERO:.1f}（会误算成 {NAIVE_CHG:.2f}%）；按收盘口径 {X23_HERO_CLOSE:.1f}→"
    f"{HERO:.1f} 累计 {CUM_CHG:.2f}%（伦敦金 {X23_CLOSE:.2f}→{XAU:.2f} 为 {CUM_XAU:.2f}%，中间价从 6.7081 到 {RATE:.4f} 人民币升值 "
    f"{abs(CUM_RATE):.2f}% 再拖 {abs(CUM_PP):.2f} 个百分点）。②今天 hero 以 12-30 收盘 {XAU_PREV:.2f} 为昨收、按今天中间价 {RATE:.4f} "
    f"折算 {HERO:.1f}，较按 12-30 中间价 {FXP:.4f} 折算的 {HERO_PREV:.1f} 涨 {HERO_CHG:.2f}%，伦敦金本身 +{XAU_CHG:.2f}%。"
    f"③汇率：中间价 {RATE:.4f} 比 12-30 的 {FXP:.4f} 调升 10 个基点（人民币升值 {abs(FX_CHG):.2f}%），使 hero 的 +{HERO_CHG:.2f}% "
    f"比伦敦金 +{XAU_CHG:.2f}% 少 0.01 个百分点。④按中间价折算 {HERO:.1f}，比按在岸即期 {CNY_ON:.4f} 折算的 {ON_CNY:.1f} 高约 "
    f"{ON_DISC:.1f} 元/克（中间价与即期价差），不是数据错误。"
)

advice = (
    f"今 {XAU:.1f}（+{XAU_CHG:.2f}%）弱反弹。买：{p_buy1} 试、{p_buy2} 加；"
    f"卖：{p_sell1} 减、{p_sell2} 止盈，破 {p_stop} 止损。年末薄市，别重仓跨年。"
)
assert 170 <= len(advice) <= 200, len(advice)
for token in ("3500-3515", "3450-3470", "3560-3572", "3595-3610", "3420-3430"):
    assert token in advice, token

# ---- 图表滚动：跨 8 天，丢 11-24..12-01 共 8 点，补 12-24..12-31 共 8 点；events 索引 -8 ----
labels = PREV["chart"]["labels"][8:] + ["12-24", "12-25", "12-26", "12-27", "12-28", "12-29", "12-30", "12-31"]
old_vals = list(PREV["chart"]["values"][8:])
assert len(labels) == 30 and len(old_vals) == 22
assert labels[0] == "12-02" and labels[-9] == "12-23" and labels[-8] == "12-24" and labels[-1] == "12-31"
assert old_vals[0] == 3660.6 and old_vals[-1] == 3601.47, (old_vals[0], old_vals[-1])
assert old_vals[-2] == 3599.32 and old_vals[-3] == 3618.68
old_vals[-1] = round(X23_CLOSE, 2)  # 12-23 快照回填为真实收盘 3624.21
new_vals = [round(X24_CLOSE, 2), round(X25_CLOSE, 2), round(X25_CLOSE, 2), round(X25_CLOSE, 2),
            round(X28_CLOSE, 2), round(X29_CLOSE, 2), round(X30_CLOSE, 2), round(XAU, 2)]
values = old_vals + new_vals
assert len(values) == 30
assert values[-9] == 3624.21 and values[-8] == 3636.76 and values[-7] == 3636.76 and values[-6] == 3636.76
assert values[-5] == 3636.76 and values[-4] == 3594.45 and values[-3] == 3543.09 and values[-2] == 3526.4 and values[-1] == 3534.74

events = []
for e in PREV["chart"]["events"]:
    ni = e["index"] - 8
    if ni < 0:
        continue
    if e["date"] == "12-23":
        events.append({
            "index": ni,
            "date": "12-23",
            "text": (
                f"12-23 周三探底回升收 {X23_CLOSE:.2f}（+{X23_CHG:.2f}%）：06:00 重开今开 {X23_OPEN:.2f}，亚市围绕 3600 拉锯，"
                f"欧洲盘前一度探 {X23_LOW:.2f}，美国 11 月 PCE 公布（整体同比 3.8%、核心 3.4% 高于预期 3.3%）后先抑后扬，"
                f"纽约收盘 {X23_CLOSE:.2f}（较 12-22 收盘 3599.32 涨 {X23_DIFF:.2f} 美元／+{X23_CHG:.2f}%），最高 {X23_HIGH:.2f}，"
                f"日内振幅 {X23_AMP:.2f}%。驱动：核心 PCE 3.4% 虽强化 1 月加息 85% 的预期，但 3568 一线两次被买回、空头回补推动反弹；"
                "10 年期美债收益率约 5.04%、美元指数回落至 106 附近。注：12-23 早报 09:20 报 3601.47（hero 776.7）为盘中快照，已按"
                f"纽约收盘回填为 {X23_CLOSE:.2f}（差 {X23_SNAP_DIFF:.2f} 美元≈{X23_SNAP_CNY:.1f} 元/克，按 12-23 中间价 6.7081 折算 "
                f"hero 应为 {X23_HERO_CLOSE:.1f}）。"
            ),
        })
    else:
        events.append({"index": ni, "date": e["date"], "text": e["text"]})
assert len(events) == 22 and events[0]["index"] == 0 and events[0]["date"] == "12-02" and events[-1]["date"] == "12-23"
assert events[-1]["index"] == 21

events.extend([
    {
        "index": 22, "date": "12-24",
        "text": (
            f"12-24 周四平安夜小幅收涨、周线三连阴：今开 {X24_OPEN:.2f}，美元走弱带动盘中冲高 {X24_HIGH:.2f}，随后回落，纽约收盘 "
            f"{X24_CLOSE:.2f}（+{X24_CLOSE - X23_CLOSE:.2f}／+{D24:.2f}%），最低 {X24_LOW:.2f}，日内振幅 {D24_AMP:.2f}%；美股提前 3 小时"
            "收市、12-25 圣诞休市，交投清淡。本周（12-21～12-25）收 3636.76，较 12-18 收盘 3658.02 跌 0.58%（连续第三周收阴），周内低"
            " 3567.83（12-22）；核心 PCE 3.4%、10 年期美债 5.03%-5.04%、1 月加息 85% 压制反弹。国内：Au99.99 日盘收 785.59。"
        ),
    },
    {
        "index": 23, "date": "12-25",
        "text": (
            "12-25 周五圣诞节：欧美主要市场全天休市，现货黄金报价停在 12-24 纽约收盘 3636.76 一线（媒体口径 3634.34-3636.99，取"
            "新浪日 K 3636.76，与 12-24 同值、不造波动）；国内上金所照常交易，Au99.99 日盘收 782.25（-3.34／-0.43%）。本周周线三连阴"
            "（-0.58%）。"
        ),
    },
    {
        "index": 24, "date": "12-26",
        "text": (
            "12-26 周六休市（国际现货盘 12-26 06:00 起停至 12-28 06:00 重开，上金所与外汇交易中心周末全停）：金价停在 12-24 纽约收盘"
            " 3636.76，与 12-25 同值、不造波动。12-26 无早报（周末非交易日，不计入缺跑）。"
        ),
    },
    {
        "index": 25, "date": "12-27",
        "text": (
            "12-27 周日休市：金价仍停在 12-24 纽约收盘 3636.76，与 12-26 同值、不造波动。下周焦点：12-28 外盘复牌与上金所开盘、12-31 "
            "凌晨 3:00 美联储 12 月会议纪要、12-31 21:30 美国初请失业金人数；CME 1 月加息 25bp 概率约 85%。"
        ),
    },
    {
        "index": 26, "date": "12-28",
        "text": (
            f"12-28 周一地缘避险失灵、金价收跌 {abs(D28):.2f}%：06:00 重开今开 {X28_OPEN:.2f}，盘中高 {X28_HIGH:.2f}；美军当日凌晨空袭"
            "古巴哈瓦那军事设施、古巴宣布对美断交，但资金涌向美元（美元指数 +0.32% 收 106.40），金价反一路走低至 3581.53，纽约收盘 "
            f"{X28_CLOSE:.2f}（{X28_CLOSE - X24_CLOSE:+.2f}／{D28:.2f}%），日内振幅 {D28_AMP:.2f}%；10 年期美债约 5.07%、1 月加息 85%；"
            "WTI 2 月合约 79.89（-1.29%）、布伦特 2 月合约 90.15（-0.72%），现货银 -2.03% 收 41.88，COMEX 2 月期金 3607（-1.09%）。"
            "国内：Au99.99 日盘收 775.94（-0.81%，开 783.00／高 785.50／低 773.10），Au(T+D) 775.70（-0.72%）。"
        ),
    },
    {
        "index": 27, "date": "12-29",
        "text": (
            f"12-29 周二续跌 {abs(D29):.2f}%：今开 {X29_OPEN:.2f}，高 {X29_HIGH:.2f}，美盘跌至 {X29_LOW:.2f}，纽约收盘 {X29_CLOSE:.2f}"
            f"（{X29_CLOSE - X28_CLOSE:+.2f}／{D29:.2f}%），日内振幅 {D29_AMP:.2f}%；美股三大指数收跌、科技七巨头全线下挫（纳指 -0.61%）；"
            "10 年期美债收益率 +4.26bp 到 5.066%、美元指数 +0.35% 收 106.80，CME 1 月加息 25bp 概率 85%、3 月累计 50bp 概率 62.4%；"
            "WTI 2 月合约 78.93（-1.20%）、布伦特 2 月合约 89.37（-0.87%）。国内：Au99.99 日盘收 778.90（+0.38%，开 775.50／高 779.50／"
            "低 772.00），日盘未反映美盘跳水，跌势留到夜盘。"
        ),
    },
    {
        "index": 28, "date": "12-30",
        "text": (
            f"12-30 周三鹰派纪要砸出五周低、收跌 {abs(D30):.2f}%：今开 {X30_OPEN:.2f}，高 {X30_HIGH:.2f}，美联储 12 月会议纪要（北京时间"
            " 12-31 03:00 公布）显示几乎所有官员认为 2027 年进一步加息合适、两位称必要时可超 25 个基点，美元指数升破 107、10 年期美债"
            f" 5.06%，金价最低砸到 {X30_LOW:.2f}（11-25 以来最低），纽约收盘 {X30_CLOSE:.2f}（{X30_CLOSE - X29_CLOSE:+.2f}／{D30:.2f}%），"
            "日内振幅 1.68%；CME 1 月加息 25bp 概率 85%；WTI 2 月合约 76.36（-3.26%）、布伦特 2 月合约 87.03（-2.62%），EIA 原油库存"
            " +496 万桶；SPDR 黄金 ETF 减 1.14 吨至 1034.362 吨。国内：Au99.99 日盘收 765.53（-1.72%，开 773.10／高 776.80／低 760.00），"
            "Au(T+D) 765.61（-1.27%）。"
        ),
    },
    {
        "index": 29, "date": "12-31",
        "text": (
            f"12-31 周四收官日探底回升：今开 {XAU_OPEN:.2f}（较 12-30 收盘 {XAU_PREV:.2f} 低开 0.62 美元），亚市早盘下探 {XAU_LOW:.2f} 后"
            f"拉回，高 {XAU_HIGH:.2f}，{XQ_TIME} 报 {XAU:.2f}（{XAU_DIFF:+.2f}／+{XAU_CHG:.2f}%），日内振幅 {AMP:.2f}%；美元指数 107.05 "
            "近 22 个月高位、10 年期美债 5.06%、CME 1 月加息 25bp 概率 85% 仍压顶。国内：中间价 6.6988（调升 10 基点、人民币升值），"
            "在岸 6.6660、离岸 6.6666；Au99.99 夜盘（12-30 20:00 起归属 12-31）开 760.10、低 753.60、高 765.00，日盘 10:25 报 760.97"
            f"（{AU_DIFF:+.2f}／{AU_CHG:.2f}%，基准 12-30 日盘收 {AU_PREV:.2f}），T+D 760.00（{TD_CHG:.2f}%）。注：本点为 10:25 盘中实时价，"
            "下期按收盘回填；元旦 1-1 全球主要市场休市。"
        ),
    },
])
assert len(events) == 30
assert [e["index"] for e in events] == list(range(30))
for e in events:
    assert labels[e["index"]] == e["date"], (e["index"], e["date"], labels[e["index"]])

news = [
    {
        "tag": "美联储",
        "tagType": "fed",
        "title": "美联储 12 月纪要放鹰：几乎全体官员认为 2027 年还要加息，两位称必要时可单次超 25 个基点",
        "explain": (
            "北京时间 12-31 03:00 公布的美联储 12 月会议纪要：几乎所有官员认为，如果经济符合预期，2027 年进一步上调利率目标区间是合适的；"
            "两位官员认为若通胀回落没有可信进展，单次加息超过 25 个基点也可能合理；多位官员上调中性利率估计 → 市场定价 CME 1 月加息 25bp "
            "概率 85%、3 月累计 50bp 概率 62.4% → 10 年期美债收益率守在 5.06%、美元指数升破 107 近 22 个月高位 → 无息黄金持有成本上升，"
            "12-30 现货金最低 3513.57（11-25 以来最低）、收 3526.40（-0.47%）。"
        ),
        "source": "金投网（12-31）、东方财富网（12-31）",
        "url": "https://www.cngold.org/c/2026-12-31/c10979360.html",
    },
    {
        "tag": "金价",
        "tagType": "data",
        "title": "金价五周低点 3513.57、年内跌超 18% 创 2013 年以来最差，今天亚市 3509 深 V 拉回 3534.7",
        "explain": (
            "12-30 现货黄金跌 0.47% 收 3526.40，盘中最低 3513.57 刷新五周低位；今年以来累跌约 18%，较 1 月纪录高位 5594.82 回撤约 37%，"
            "月线四连阴，将创 2013 年以来最大年度跌幅 → 12-31 亚市开 3526.11，早盘下探 3508.85/3509.10 后资金承接拉回，10:25 报 3534.74"
            "（+0.24%），但日 K 三连阴、5 日与 10 日均线向下 → 上方 3550、3560-3572 是反抽阻力，下方 3500 整数关与 3426 前低是关键；"
            "今晚 21:30 美国初请失业金人数，跨年薄市防插针。"
        ),
        "source": "金投网（12-31）、新浪财经 hf_XAU（10:25）",
        "url": "https://www.cngold.org/c/2026-12-31/c10979297.html",
    },
    {
        "tag": "地缘",
        "tagType": "geo",
        "title": "美军空袭古巴、古巴宣布断交，金价却跌 1.14% 收 3593.04——避险买盘去了美元",
        "explain": (
            "12-28 凌晨美军空袭古巴哈瓦那军事设施，古巴当日宣布与美国断交 → 美股三大指数收跌、油价走低、加密货币下跌 → 按理该买黄金避险，"
            "但美元指数 +0.32% 收 106.40、10 年期美债约 5.07%，资金涌向美元和美债 → 现货金反跌 1.14% 收 3593.04（盘中 3581），现货银"
            " -2.03% → 同一周伊朗革命卫队称霍尔木兹两艘油轮爆炸也没托起金价 → 对小白：避险不是黄金的万能钥匙，强美元＋高利率时它先被卖。"
        ),
        "source": "东方财富网（12-29）、上海证券报",
        "url": "https://finance.eastmoney.com/a/202612293966367431.html",
    },
    {
        "tag": "汇率",
        "tagType": "fx",
        "title": "人民币中间价 6.6988 调升 10 基点、在岸升到 6.6660，美元指数 107 近 22 个月高位",
        "explain": (
            "12-31 人民币对美元中间价报 6.6988，较 12-30 的 6.6998 调升 10 个基点（人民币升值 0.01%）→ 在岸即期 10:24 报 6.6660、离岸"
            " 10:25 报 6.6666，年末结汇需求让在岸明显强于中间价 → 同时美元指数 10:25 报 107.05，隔夜升破 107 触及 22 个月高位 → 人民币"
            "升值会压低人民币计价金价：今天 hero 761.3 比按在岸 6.6660 折算的 757.6 高约 3.7 元/克，涨幅 +0.22% 也比伦敦金 +0.24% 少 0.01 "
            "个百分点。"
        ),
        "source": "中国经济网（12-31）、新浪财经实时汇率",
        "url": "https://finance.ce.cn/fe/gdxw/202612/t20261231_3348519.shtml",
    },
    {
        "tag": "国内市场",
        "tagType": "data",
        "title": "国内金价补跌：Au99.99 12-30 收 765.53（-1.72%），今天早盘 760.97（-0.60%）；SPDR 再减 1.14 吨",
        "explain": (
            "12-28 至 12-30 上金所 Au99.99 日盘收盘：775.94（-0.81%）→ 778.90（+0.38%）→ 765.53（-1.72%，开 773.10／高 776.80／低 760.00，"
            "成交 11,572.78 千克）→ 12-31 早盘 10:25 报 760.97（较 12-30 收盘 -0.60%，夜盘最低 753.60），黄金 T+D 760.00（-0.73%）→ "
            "全球最大黄金 ETF SPDR 12-30 减 1.14 吨至 1034.362 吨，12-29 也减持 → 内盘基本跟随外盘补跌，按中间价折算与 hero 761.3 接近"
            "平水（低 0.3 元/克），没有出现明显溢价。"
        ),
        "source": "上海黄金交易所、东方财富网（12-31）",
        "url": "https://wap.eastmoney.com/a/202612313968835858.html",
    },
    {
        "tag": "中国经济",
        "tagType": "data",
        "title": "中国 12 月官方制造业 PMI 50.1 重回扩张，为 4 月以来首次；非制造业 50.2",
        "explain": (
            "国家统计局 12-31 09:30 发布：12 月制造业 PMI 50.1%（比上月升 0.9 个百分点，4 月以来首次回到 50 上方），新订单 50.8% 下半年"
            "首次回到临界点以上，生产 51.7%，高技术制造业 52.5% → 非制造业商务活动 50.2%（+0.7），综合 PMI 产出 50.7%（+1.0），三大"
            "指数均回到扩张区间 → 对金价：中国经济企稳利好实物与消费需求，但短期被美联储鹰派与强美元盖过，国内金饰消费要等春节旺季验证。"
        ),
        "source": "光明日报（12-31 发布数据）",
        "url": "https://epaper.gmw.cn/gmrb/html/content/202601/01/content_3802.html",
    },
]

brief = {
    "_meta": {
        "updated": (
            f"{NOW} CST（跨期补跑：上一期 12-23，缺 12-24、12-25、12-28、12-29、12-30 五期；周四正常开盘，价格为 10:25 盘中实时口径；"
            f"标称 09:00 触发、实际约 10:25 触发，延迟约 85 分钟（<360 分钟，未触发延迟标注）；伦敦金 {XAU:.2f}（+{XAU_CHG:.2f}%）、"
            f"hero {HERO:.1f}（+{HERO_CHG:.2f}%）、AU9999 {AU:.2f}（{AU_CHG:.2f}%）、中间价 {RATE:.4f}（调升 10 基点）；"
            "updateTime 固定 09:00）"
        ),
        "dataSources": [
            {"name": "新浪财经 伦敦金日K与外汇行情", "url": "https://finance.sina.com.cn"},
            {"name": "上海黄金交易所", "url": "https://www.sge.com.cn"},
            {"name": "中国外汇交易中心", "url": "https://www.chinamoney.com.cn"},
            {"name": "金投网", "url": "https://www.cngold.org"},
            {"name": "东方财富网", "url": "https://finance.eastmoney.com"},
            {"name": "中国经济网", "url": "https://finance.ce.cn"},
            {"name": "光明日报", "url": "https://epaper.gmw.cn"},
        ],
    },
    "date": DATE,
    "weekday": "周四",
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
                f"估算：伦敦金×中间价÷31.1035（{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}）。周四国际盘延续，今开 {XAU_OPEN:.2f}、"
                f"高 {XAU_HIGH:.2f}、低 {XAU_LOW:.2f}，{XQ_TIME} 报 {XAU:.2f}（+{XAU_CHG:.2f}%），为盘中实时口径、非收盘价；昨收基准 "
                f"{XAU_PREV:.2f}＝12-30 纽约收盘；上一期 12-23 的 {X23_SNAP:.2f} 已按收盘 {X23_CLOSE:.2f} 回填"
            ),
            "note": hero_note,
        },
        {
            "label": "上海金 AU9999",
            "value": f1(AU),
            "unit": "¥/克",
            "change": round(AU_CHG, 2),
            "source": (
                f"上海黄金交易所：12-31 交易日夜盘段自 12-30 20:00 起（新浪今开 {AU_OPEN:.2f}），夜盘最低 {AU_LOW:.2f}、最高 "
                f"{AU_HIGH:.2f}；今天日盘 09:00 开盘后 {AQ_TIME} 报 {AU:.2f}，较 12-30 日盘收盘 {AU_PREV:.2f} 跌 {abs(AU_DIFF):.2f}／"
                f"{AU_CHG:.2f}%；12-30 日盘收 {AU_PREV:.2f}（-1.72%，对 12-29 的 {AU29:.2f}；开 773.10／高 776.80／低 760.00，加权均价 "
                "764.90，成交 11,572.78 千克，SGE 官方 Dailyhq）。黄金 T+D 10:25:08 报 760.00（昨结 765.61，-0.73%；日内 754.01-764.50）。"
                f"12-24 至 12-30 日盘收盘：{AU24:.2f} → {AU25:.2f}（-0.43%）→ {AU28:.2f}（-0.81%）→ {AU29:.2f}（+0.38%）→ {AU30:.2f}"
                f"（-1.72%）。交叉：AU9999 {AU:.2f} 与按伦敦金 {XAU:.2f}×中间价 {RATE:.4f} 折算的 {HERO:.1f} 基本平水（低约 "
                f"{abs(AU_DISC):.1f} 元/克）；按在岸即期 {CNY_ON:.4f} 折算伦敦金为 {ON_CNY:.1f}，AU9999 较之高约 {AU_ONSHORE:.1f} 元/克"
                "（即期与中间价口径差，非套利）。"
            ),
        },
        {
            "label": "美元汇率",
            "value": f"{RATE:.2f}",
            "unit": "USD/CNY",
            "change": round(FX_CHG, 2),
            "source": (
                f"中国外汇交易中心 12-31 中间价 {RATE:.4f}（较 12-30 的 {FXP:.4f} 调升 10 个基点，人民币小幅升值；中国经济网、中国新闻网、"
                f"中宏网三源一致）；12-31 在岸即期 10:24 报 {CNY_ON:.4f}、离岸 10:25 报 {CNH:.4f}、美元指数 10:25 报 {DXY:.2f}（12-30 收"
                f"约 106.99，隔夜升破 107 触及 22 个月高位）。涨跌幅 {FX_CHG:.2f}%＝{RATE:.4f}／{FXP:.4f}-1：人民币升值会小幅压低以人民币"
                f"计价的黄金折算价，所以 hero 的 +{HERO_CHG:.2f}% 比伦敦金本身的 +{XAU_CHG:.2f}% 少 0.01 个百分点。"
            ),
        },
        {
            "label": "伦敦金 XAUUSD",
            "value": f1(XAU),
            "unit": "$/盎司",
            "change": round(XAU_CHG, 2),
            "source": (
                f"新浪财经 hf_XAU 与伦敦金日 K：12-31 周四今开 {XAU_OPEN:.2f}（较 12-30 纽约收盘 {XAU_PREV:.2f} 低开 0.62 美元），早盘"
                f"下探 {XAU_LOW:.2f} 后拉高 {XAU_HIGH:.2f}，{XQ_TIME} 报 {XAU:.2f}（涨 {XAU_DIFF:.2f} 美元／+{XAU_CHG:.2f}%），日内振幅 "
                f"{AMP:.2f}%，为盘中实时口径、非收盘价。12-24 至 12-30：12-24 收 {X24_CLOSE:.2f}（+{D24:.2f}%，高 3662.64）；12-25 圣诞"
                "休市沿用；12-26、12-27 周末沿用；12-28 收 3594.45（-1.16%，古巴地缘避险失灵）；12-29 收 3543.09（-1.43%）；12-30 收 "
                "3526.40（-0.47%，盘中低 3513.47 创 11-25 以来新低，鹰派纪要）。12-23 早报快照 3601.47 已按收盘 3624.21（+0.69%）回填。"
                "交叉源：金投网 12-31 亚市报 3530 附近、10:2x 报 3534.25，时点不同不矛盾。旁证：COMEX 2 月期金 12-30 收 3537.00（-0.76%）；"
                "现货白银 10:25 报 40.51（12-30 收 40.469，-1.69%）；美元指数 107.05；10 年期美债 5.06%。今晚 21:30 美国初请失业金人数。"
            ),
        },
    ],
    "news": news,
    "trend": {
        "short": (
            f"12-30 收 {X30_CLOSE:.2f}（{D30:.2f}%）创五周低 {X30_LOW:.2f}，今亚市探 {XAU_LOW:.2f} 后拉回 {XAU:.2f}（+{XAU_CHG:.2f}%）；"
            "日 K 三连阴、5/10 日均线向下，3536-3550 是第一道阻力，站不上 3560 仍只是超跌反抽，3500-3510 是眼下支撑"
        ),
        "shortVal": -1,
        "mid": (
            "偏空：美联储 12 月纪要几乎全体认为 2027 年还要加息、两位称必要时可超 25 个基点，CME 1 月加息 85%、3 月累计 50bp 62.4%，"
            "10 年美债 5.06%、美元 107 近 22 个月高位；要等加息终点信号"
        ),
        "midVal": -1,
        "long": (
            "偏多：今年金价跌约 18%、较 1 月纪录 5594.82 回撤约 37%，创 2013 年以来最大年跌幅、月线四连阴；央行购金、去美元化与财政"
            "赤字托底，但拐点要等美联储紧缩结束"
        ),
        "longVal": 1,
        "action": "watch",
        "advice": advice,
    },
    "plan": {
        "buy": {
            "trigger": (
                f"现在 {XAU:.1f} 刚在 3500 上方弱反弹，别追：等回踩 {p_buy1} 且 1 小时不再创新低，先拿三分之一仓位试——3509.10 是今天"
                "早盘刚探出的低点、3513.47 是 12-30 低点，3500 是整数关；若直接跌破 3500，退到 "
                f"{p_buy2} 等企稳再加，那是 3426 前低上方的第二道支撑。反弹只有站回 3560 美元（约 {y(3560)} 元/克）上方才算修复，"
                "否则都只是超跌反抽。"
            ),
            "price": "3500-3515 美元/盎司 先试；3450-3470 美元/盎司 加仓",
            "reason": "纪要偏鹰、美元 107、10 年美债 5.06% 仍压着，日 K 三连阴；等前低附近不破再买，成本低一档。",
        },
        "sell": {
            "trigger": (
                f"手上有的别死扛：反弹到 {p_sell1} 先减一半——3572.87 是 12-30 盘中高点、3550 是整数关；若还能冲到 {p_sell2} 再减一档"
                "——3594.45 是 12-28 收盘、3600 是心理关口；如果连反抽都没有、直接跌破 "
                f"{p_stop} 并收在下方，说明 3426 前低失守，止损离场。"
            ),
            "price": "3560-3572 美元/盎司 减仓；3595-3610 美元/盎司 止盈；跌破 3420-3430 美元/盎司 止损",
            "reason": "反弹就是减仓窗口；跌破 3430 意味着 3426 前低不保，下一档看 3400。",
        },
        "note": (
            f"价位按 12-31 中间价 {RATE:.4f} 折算（积存金口径同此，实际以银行挂牌为准）；按在岸即期 {CNY_ON:.4f} 折算整体低约 "
            f"{ON_DISC:.1f} 元/克。今天周四 12-31 是 2026 年最后一个交易日，明晨元旦全球主要市场休市、今晚无夜盘，流动性薄、跳空风险大，"
            "别重仓跨年；今晚 21:30 美国初请失业金人数。上一期早报停在 12-23，中间缺 5 个交易日，别拿 776.7 直接减 761.3。以上仅供参考，"
            "不构成投资建议。"
        ),
    },
    "teach": {
        "title": "美联储嘴里的「中性利率」，为什么一上调金价就跌？",
        "body": (
            "<ol><li>中性利率（r*）是既不刺激也不抑制经济的“理论利率”：政策利率高于它算紧、低于它算松。它看不见摸不着，只能靠"
            "官员估算，却是判断还要加多少次息的那把尺子。</li>"
            "<li>12-31 凌晨公布的美联储 12 月纪要：多位官员上调了对中性利率的估计（金投网梳理为 3.4%），认为当前 4.00%-4.25% 可能还"
            "没紧到能压住需求 → 2027 年还要加息，甚至有人提出单次超 25 个基点 → 10 年期美债 5.06%、美元 107 → 12-30 金价跌到五周"
            "低点 3513.57、收 3526.40。</li>"
            "<li>对金价的意思：中性利率上修＝未来降息空间变小、实际利率更高，持有不生息的黄金更不划算。所以别只看“今年已跌 18%”"
            "就抄底，先等加息终点确认。</li></ol>"
        ),
        "source": "金投网 12-31、东方财富网 12-31、华尔街见闻 12-31",
    },
    "knowledge": [
        {
            "cat": "缺口与口径",
            "title": "上一期停在 12-23：中间缺 5 个交易日，别拿 776.7 直接减 761.3",
            "summary": (
                "12-24、12-25、12-28、12-29、12-30 五期早报缺跑；12-23 早报的 3601.47（hero 776.7）是盘中快照，实际收盘 3624.21"
                "（按 6.7081 折算 hero 781.6）；正确累计口径是 781.6→761.3、-2.60%（伦敦金 -2.47%＋人民币升值 0.14%）。"
            ),
            "detail": (
                "①缺口：上一期 daily 文件是 12-23，此后 12-24（周四）、12-25（周五，国际圣诞休市但上金所交易）、12-28（周一）、"
                "12-29（周二）、12-30（周三）五个交易日没有任何早报，12-26/27 周末非必跑 → 本期 12-31 为跨期补跑；②12-23 真实"
                "收盘 3624.21（+0.69%，盘中先探 3568.01 后因 PCE 落地空头回补反弹），12-23 早报 09:20 的 3601.47 是快照，差 22.74 "
                "美元≈4.9 元/克，按 12-23 中间价 6.7081 折算 hero 应为 781.6（不是 776.7）；③因此拿 776.7 减 761.3 会误算成 -1.99%，"
                "正确是 781.6→761.3 累计 -2.60%：伦敦金 3624.21→3534.74 为 -2.47%，中间价 6.7081→6.6988 人民币升值 0.14% 再拖 0.14 "
                "个百分点；④图表已补 12-24 至 12-31 八个点（12-25 圣诞与 12-26/27 周末沿用 3636.76），丢 11-24 至 12-01 八个点，"
                "events 索引整体 -8，12-23 点回填为 3624.21。"
            ),
            "source": "新浪财经伦敦金日 K、每日经济新闻 12-25、中国网 12-30、每日经济新闻周报 12-29",
        },
        {
            "cat": "主线",
            "title": "鹰派纪要＋强美元＋高实际利率：金价五周低、全年跌约 18%，但 3500 有承接",
            "summary": (
                "12-30 美联储纪要几乎全体认为 2027 年还要加息，美元升破 107、10 年美债 5.06%，金价最低 3513.47、收 3526.40；"
                "全年跌约 18%、较 1 月 5594.82 回撤约 37%，2013 年以来最差；今天亚市 3509 探底后拉回 3534.7。"
            ),
            "detail": (
                "①纪要：12 月会议加息 25bp 至 4.00%-4.25%，纪要称几乎所有官员认为 2027 年进一步加息合适，两位称通胀不回落时单次"
                "超 25bp 也可能合理，多位上调中性利率估计（媒体梳理 3.4%），2027 年底利率预测中值 4.6%（9 月为 4.1%）；②定价：CME "
                "1 月加息 25bp 概率 85%、3 月累计 50bp 概率 62.4%，10 年期美债 5.06%、美元指数 107 附近（22 个月高位）；③价格：12-28 "
                "跌 1.16%（古巴地缘避险失灵）→ 12-29 跌 1.43% → 12-30 跌 0.47% 收 3526.40，12-30 盘中低 3513.47 为 11-25 以来最低；"
                "12-31 亚市开 3526.11、探 3508.85 后拉回 3534.7；④资金：SPDR 黄金 ETF 12-30 减 1.14 吨至 1034.362 吨；⑤观点：ING 预计"
                " 2027 年均价 4200、Q4 约 4500，高盛 4650，摩根大通均价 4100，摩根士丹利 5250、瑞银 5000，分歧全在美联储有多鹰。"
            ),
            "source": "金投网 12-31、东方财富 12-31、中国报道 12-30、每日经济新闻 12-29",
        },
        {
            "cat": "国内",
            "title": "人民币中间价 6.6988、在岸 6.6660：国内金价补跌到 760 附近，内外价差怎么看",
            "summary": (
                "12-30 Au99.99 收 765.53（-1.72%），12-31 早盘 760.97（-0.60%）；中间价调升 10 基点至 6.6988，在岸升到 6.6660，"
                "hero 761.3 比按在岸折算的 757.6 高约 3.7 元/克；12 月官方制造业 PMI 50.1 重回扩张。"
            ),
            "detail": (
                "①上金所 Au99.99：12-24 收 785.59 → 12-25 782.25 → 12-28 775.94 → 12-29 778.90 → 12-30 765.53（-1.72%，开 773.10／"
                "高 776.80／低 760.00，加权均价 764.90，成交 11,572.78 千克）；12-31 夜盘（12-30 20:00 起）开 760.10、低 753.60、高"
                " 765.00，日盘 10:25 报 760.97（-0.60%，基准 12-30 日盘收 765.53）；②汇率：12-31 中间价 6.6988（+10 基点，人民币升值"
                " 0.01%），在岸 6.6660、离岸 6.6666，年末结汇让即期明显强于中间价；③价差：hero 用中间价折算 761.3，按在岸 6.6660 折算"
                "伦敦金为 757.6，高约 3.7 元/克，属口径差不套利；AU9999 760.97 与 hero 761.3 基本平水（低 0.3 元/克），较按在岸折算高"
                "约 3.4 元/克；④中国 12 月官方制造业 PMI 50.1（+0.9，4 月以来首次扩张），新订单 50.8，非制造业 50.2，综合 50.7。"
            ),
            "source": "上海黄金交易所、中国外汇交易中心、中国经济网 12-31、光明日报 12-31",
        },
    ],
    "chart": {
        "labels": labels,
        "values": values,
        "events": events,
        "source": (
            "伦敦金 XAUUSD 日线收盘（新浪财经 hf_XAU 日 K 与实时报价为主，媒体口径交叉校验）。12-23 早报 09:20 快照 3601.47 已按"
            "纽约收盘回填 3624.21（+0.69%）；12-24 收 3636.76（+0.35%，媒体另有 3634.34/3636.99 口径，取新浪日 K）；12-25 圣诞"
            "休市与 12-26、12-27 周末沿用 3636.76；12-28 收 3594.45（-1.16%）；12-29 收 3543.09（-1.43%）；12-30 收 3526.40"
            "（-0.47%，盘中低 3513.47 创 11-25 以来新低）；12-31 为 10:25 盘中实时价 3534.74（+0.24%，次日按收盘回填）。跨期补跑"
            "滚动：丢 11-24 至 12-01 八个点、补 12-24 至 12-31 八个点，events 索引整体 -8；12-19/20 等旧周末点仍在窗口内与周五同值。"
        ),
    },
}

# 二次校验：同一档美元区间在各字段的 ¥ 串必须一致（BUG-043）
alltext = "".join([advice, brief["plan"]["buy"]["trigger"], brief["plan"]["buy"]["price"],
                   brief["plan"]["sell"]["trigger"], brief["plan"]["sell"]["price"], brief["plan"]["note"]])
for tok in (p_buy1, p_buy2, p_sell1, p_sell2, p_stop):
    assert tok in alltext, tok
assert alltext.count("3500-3515 美元（约 754-757 元/克）") >= 2
assert alltext.count("3450-3470 美元（约 743-747 元/克）") >= 2
assert alltext.count("3560-3572 美元（约 767-769 元/克）") >= 2
assert alltext.count("3595-3610 美元（约 774-777 元/克）") >= 2
assert alltext.count("3420-3430 美元（约 737-739 元/克）") >= 2

raw = json.dumps(brief, ensure_ascii=False, indent=2)
assert "%%" not in raw, "产物含双百分号"
assert "\ufffd" not in raw
assert "`" not in raw
assert "**" not in raw
# 解析后字符串不得含 ASCII 直引号
def walk(o):
    if isinstance(o, str):
        assert '"' not in o, o[:80]
    elif isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(brief)

OUT = os.path.join(BASE, "daily", "2026-12-31.json")
assert not os.path.exists(OUT), "daily 文件已存在，幂等中止"
open(OUT, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", OUT)
print("chars", len(raw))
print("advice", len(advice))
print("NOW", NOW, "| HERO", round(HERO, 2), "| HERO_CHG", round(HERO_CHG, 3), "| XAU", XAU, "| XAU_CHG", round(XAU_CHG, 3))
print("AU_CHG", round(AU_CHG, 3), "| TD_CHG", round(TD_CHG, 3), "| FX_CHG", round(FX_CHG, 3), "| AMP", round(AMP, 3),
      "| AU_DISC", round(AU_DISC, 2), "| AU_OVER", round(AU_OVER, 2), "| HERO_PP", round(HERO_PP, 3))
print("ON_DISC", round(ON_DISC, 2), "| CNH_DISC", round(CNH_DISC, 2), "| AU_ONSHORE", round(AU_ONSHORE, 2))
print("X23_CHG", round(X23_CHG, 2), "| SNAP_DIFF", round(X23_SNAP_DIFF, 2), "| SNAP_CNY", round(X23_SNAP_CNY, 2),
      "| X23_HERO", round(X23_HERO_CLOSE, 2), "| CUM", round(CUM_CHG, 2), round(CUM_XAU, 2), round(CUM_RATE, 2), round(CUM_PP, 2))
print("D24/28/29/30", round(D24, 2), round(D28, 2), round(D29, 2), round(D30, 2), "| W24", round(W24, 2))
