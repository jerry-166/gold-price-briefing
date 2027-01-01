# -*- coding: utf-8 -*-
"""构建 2027-01-01（周五，元旦）早报 JSON。纯 f-string；产物级门禁 assert。

元旦休市：伦敦金/COMEX/上金所/外汇交易中心全休，价格与涨跌幅整体沿用 12-31 收盘口径。
12-31 早报 10:25 快照 3534.74（hero 761.3）按纽约收盘 3577.03（+1.44%）回填；
chart 常规日更丢 12-02 补 01-01，events 索引 -1。
"""
import json, os, re
from decimal import Decimal, ROUND_HALF_UP

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = json.load(open(os.path.join(BASE, "daily", "2026-12-31.json"), encoding="utf-8"))
QRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "q_20270101.txt"), encoding="utf-8").read()
KRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "k_xau_20270101.txt"), encoding="utf-8").read()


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

# hf_XAU 在元旦凌晨 05:57 仍报 12-31 纽约收盘（字段 12 为行情日期 2027-01-01）
assert qx[12] == "2027-01-01", qx[12]
assert qx[6] == "05:57:00", qx[6]
assert qa[12] == "2026-12-31" and qt[12] == "2026-12-31", (qa[12], qt[12])

mk = re.search(r'var _xau=\(\[(.*)\]\);', KRAW, re.S)
KARR = json.loads("[" + mk.group(1) + "]")
KD = {r["date"]: r for r in KARR}
k25 = KD["2025-12-31"]; k30 = KD["2026-12-30"]; k31 = KD["2026-12-31"]
assert abs(float(k25["close"]) - 4318.85) < 1e-6
assert abs(float(k30["close"]) - 3526.396) < 1e-6
assert abs(float(k31["close"]) - 3577.028) < 1e-6
highs = [(float(r["high"]), r["date"]) for r in KARR if r["date"].startswith("2026")]
lows = [(float(r["low"]), r["date"]) for r in KARR if r["date"].startswith("2026")]
Y_HIGH, Y_HIGH_D = max(highs)
Y_LOW, Y_LOW_D = min(lows)
assert Y_HIGH_D == "2026-01-29" and Y_LOW_D == "2026-11-25", (Y_HIGH_D, Y_LOW_D)
NOV_CLOSE = 3626.59
assert abs(float(KD["2026-11-30"]["close"]) - NOV_CLOSE) < 1e-6

XAU = float(k31["close"]); XAU_PREV = float(k30["close"])
XAU_OPEN = float(k31["open"]); XAU_HIGH = float(k31["high"]); XAU_LOW = float(k31["low"])
assert abs(float(qx[0]) - XAU) < 0.01 and abs(float(qx[7]) - XAU_PREV) < 0.01
assert abs(float(qx[4]) - XAU_HIGH) < 0.01 and abs(float(qx[5]) - XAU_LOW) < 0.01

# 12-31 SGE 官方日盘收盘（Dailyhq: [date, open, close, low, high]）
SGE_RAW = open(os.path.join(BASE, ".workbuddy", "tmp", "sge_au_20270101.json"), encoding="utf-8").read()
assert '["2026-12-31",760.1,768.36,753.6,770.0]' in SGE_RAW
AU = 768.36; AU_PREV = 765.53; AU_OPEN = 760.10; AU_HIGH = 770.00; AU_LOW = 753.60
assert abs(float(qa[0]) - 768.30) < 0.01 and abs(float(qa[7]) - AU_PREV) < 1e-6
TD = float(qt[0]); TD_PREV = float(qt[7]); TD_OPEN = float(qt[8])
TD_HIGH = float(qt[4]); TD_LOW = float(qt[5])
assert abs(TD - 766.50) < 1e-6 and abs(TD_PREV - 765.61) < 1e-6

RATE = 6.6988       # 12-31 中间价（12-30 为 6.6998，调升 10 基点）；元旦休市沿用
FXP = 6.6998
CNY_ON = 6.6688     # 12-31 在岸 16:30 收盘
CNH = 6.6669        # 12-31 离岸收盘
DXY = 107.441       # 12-31 纽约尾盘（+0.41%）
SNAP_1231 = 3534.74  # 12-31 早报 10:25 快照

DATE = "2027-01-01"
NOW = os.environ.get("NOW", "2027-01-01 10:14")
assert NOW.startswith("2027-01-01 ")


def f1(v):
    return str(Decimal(str(round(v, 2))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def cny(usd, r=None):
    return usd * (r if r else RATE) / 31.1035


def y(usd):
    return int(round(cny(usd)))


def pair(a, b):
    return f"{a}-{b} 美元（约 {y(a)}-{y(b)} 元/克）"


p_buy1 = pair(3550, 3560)
p_buy2 = pair(3510, 3525)
p_sell1 = pair(3595, 3610)
p_sell2 = pair(3640, 3660)
p_stop = pair(3465, 3480)
assert p_buy1 == "3550-3560 美元（约 765-767 元/克）", p_buy1
assert p_buy2 == "3510-3525 美元（约 756-759 元/克）", p_buy2
assert p_sell1 == "3595-3610 美元（约 774-777 元/克）", p_sell1
assert p_sell2 == "3640-3660 美元（约 784-788 元/克）", p_sell2
assert p_stop == "3465-3480 美元（约 746-749 元/克）", p_stop

HERO = cny(XAU)
HERO_PREV = cny(XAU_PREV, FXP)
HERO_CHG = (HERO / HERO_PREV - 1) * 100
XAU_CHG = (XAU / XAU_PREV - 1) * 100
AU_CHG = (AU / AU_PREV - 1) * 100
TD_CHG = (TD / TD_PREV - 1) * 100
FX_CHG = (RATE / FXP - 1) * 100
AMP = (XAU_HIGH - XAU_LOW) / XAU_PREV * 100
HI_PCT = (XAU_HIGH / XAU_PREV - 1) * 100
LO_PCT = (XAU_LOW / XAU_PREV - 1) * 100
OPEN_GAP = XAU_OPEN - XAU_PREV
XAU_DIFF = XAU - XAU_PREV
AU_DIFF = AU - AU_PREV
HERO_ON = cny(XAU, CNY_ON)
ON_DISC = HERO - HERO_ON
AU_DISC = AU - HERO
AU_OVER = AU * 31.1035 / RATE - XAU
SNAP_DIFF = XAU - SNAP_1231
SNAP_CNY = SNAP_DIFF * RATE / 31.1035
HERO_SNAP = cny(SNAP_1231)
NAIVE_CHG = (HERO / HERO_SNAP - 1) * 100
YTD = (XAU / 4318.85 - 1) * 100
DD = (XAU / Y_HIGH - 1) * 100
DEC_CHG = (XAU / NOV_CLOSE - 1) * 100

assert round(HERO, 1) == 770.4, HERO
assert round(HERO_PREV, 1) == 759.6, HERO_PREV
assert round(HERO_CHG, 2) == 1.42, HERO_CHG
assert round(XAU_CHG, 2) == 1.44, XAU_CHG
assert round(AU_CHG, 2) == 0.37, AU_CHG
assert round(TD_CHG, 2) == 0.12, TD_CHG
assert round(FX_CHG, 2) == -0.01, FX_CHG
assert round(AMP, 2) == 2.41, AMP
assert round(HI_PCT, 2) == 1.92, HI_PCT
assert round(LO_PCT, 2) == -0.49, LO_PCT
assert round(OPEN_GAP, 2) == -0.62, OPEN_GAP
assert round(XAU_DIFF, 2) == 50.63, XAU_DIFF
assert round(AU_DIFF, 2) == 2.83, AU_DIFF
assert round(ON_DISC, 2) == 3.45, ON_DISC
assert round(AU_DISC, 1) == -2.0, AU_DISC
assert round(AU_OVER, 1) == -9.4, AU_OVER
assert round(SNAP_DIFF, 2) == 42.29, SNAP_DIFF
assert round(SNAP_CNY, 1) == 9.1, SNAP_CNY
assert round(HERO_SNAP, 1) == 761.3, HERO_SNAP
assert round(NAIVE_CHG, 2) == 1.20, NAIVE_CHG
assert round(YTD, 2) == -17.18, YTD
assert round(DD, 1) == -36.1, DD
assert round(DEC_CHG, 2) == -1.37, DEC_CHG
assert 3570 < XAU < 3585 and 3520 < XAU_PREV < 3535
assert 766 < AU < 771 and 764 < AU_PREV < 767
assert abs(DXY - 107.441) < 1e-6

# 全部出现过的美元价位/区间统一复核（防 BUG-043）
for usd, exp in [(3550, 765), (3560, 767), (3510, 756), (3525, 759),
                 (3595, 774), (3610, 777), (3640, 784), (3660, 788),
                 (3465, 746), (3480, 749), (3577.03, 770), (3526.40, 759),
                 (3509.10, 756), (3593.98, 774), (3534.74, 761), (3525.78, 759),
                 (3426, 738), (3610.97, 778), (3646, 785)]:
    assert y(usd) == exp, (usd, y(usd), cny(usd), exp)
assert y(3577.03) == 770 and y(3509.10) == 756 and y(3593.98) == 774

# ---------------- 文案 ----------------
hero_source = (
    f"估算：伦敦金×中间价÷31.1035（{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}）。2027-01-01 元旦：伦敦金、COMEX 全天休市（1-4 亚洲"
    f"时段恢复），按规则沿用 12-31 纽约收盘 {XAU:.2f} 与 12-31 中间价 {RATE:.4f}，涨跌幅 +{HERO_CHG:.2f}% 也是沿用 12-31 的当日"
    f"涨幅、并非今日新行情；12-31 早报 10:25 报的 {SNAP_1231:.2f}（hero {HERO_SNAP:.1f}）是盘中快照，当天实际收 {XAU:.2f}"
    f"（+{XAU_CHG:.2f}%），已按收盘回填，差 {SNAP_DIFF:.2f} 美元≈{SNAP_CNY:.1f} 元/克"
)
hero_note = (
    f"实际以银行挂牌为准。口径四层：①昨日基准：12-31 早报 10:25 快照伦敦金 {SNAP_1231:.2f}（hero {HERO_SNAP:.1f}），当天实际收 "
    f"{XAU:.2f}，按 12-31 中间价 {RATE:.4f} 折算 hero 应为 {HERO:.1f}——别拿 {HERO_SNAP:.1f} 直接减今天的 {HERO:.1f}（会误算成 "
    f"+{NAIVE_CHG:.2f}%）；正确基准是 12-30 收盘 {XAU_PREV:.2f} 按 12-30 中间价 {FXP:.4f} 折算的 {HERO_PREV:.1f}，"
    f"{HERO_PREV:.1f}→{HERO:.1f} 为 +{HERO_CHG:.2f}%。②今天元旦全球主要市场休市，hero 的价格与涨跌幅整体沿用 12-31 收盘口径，"
    f"较 12-30 折算基准 {HERO_PREV:.1f} 涨 {HERO_CHG:.2f}%，伦敦金本身 +{XAU_CHG:.2f}%。③汇率：中间价 {RATE:.4f} 较 12-30 的 "
    f"{FXP:.4f} 调升 10 个基点（人民币升值约 0.015%），使 hero 的 +{HERO_CHG:.2f}% 比伦敦金 +{XAU_CHG:.2f}% 少约 0.02 个百分点；"
    f"今天外汇交易中心休市，中间价同样沿用。④按中间价折算 {HERO:.2f}，比按 12-31 在岸收盘 {CNY_ON:.4f} 折算的 {HERO_ON:.2f} "
    f"高约 {ON_DISC:.2f} 元/克（中间价与即期价差），不是数据错误。"
)
au_source = (
    f"上海黄金交易所：12-31 日盘 Au99.99 今开 {AU_OPEN:.2f}、最高 {AU_HIGH:.2f}、最低 {AU_LOW:.2f}、15:30 收 {AU:.2f}（较 12-30 "
    f"日盘收盘 {AU_PREV:.2f} 涨 {AU_DIFF:.2f}／+{AU_CHG:.2f}%，SGE 官方 Dailyhq，与东方财富、国际金融要情同口径 768.36），走出一"
    f"根深 V——10:25 还报 760.97（-0.60%），午后随外盘拉回翻红；12-31 晚因元旦安排无夜盘（上金所公告 1-1 至 1-3 休市、1-4 起照常"
    f"开市），今天 01-01 没有新成交，表中 {AU:.1f} 与 +{AU_CHG:.2f}% 均为沿用 12-31 日盘收盘口径。黄金 T+D 12-31 收 {TD:.2f}"
    f"（+{TD_CHG:.2f}%，开 {TD_OPEN:.2f}／高 {TD_HIGH:.2f}／低 {TD_LOW:.2f}；新浪 gds_AUTD），上期所沪金主连 769.80（+0.19%）。"
    f"交叉：按 12-31 中间价 {RATE:.4f} 由 {AU:.2f} 反推约 {AU * 31.1035 / RATE:.1f} 美元，比伦敦金 {XAU:.2f} 低约 "
    f"{abs(AU_OVER):.1f} 美元（≈{abs(AU_DISC):.1f} 元/克），内盘略贴水、无溢价。"
)
fx_source = (
    f"中国外汇交易中心 12-31 中间价 {RATE:.4f}（较 12-30 的 {FXP:.4f} 调升 10 个基点；连续三个交易日走高，为 2022-07-11 以来最高；"
    f"中新网、中国经济网、外汇局中间价表三源一致）。今天 2027-01-01 外汇交易中心休市、不发布新中间价，沿用 12-31 的 {RATE:.4f} "
    f"与当日涨跌幅 {FX_CHG:.2f}%（{RATE:.4f}／{FXP:.4f}-1，人民币升值约 0.015%）——人民币升值会小幅压低人民币计价的黄金折算价，"
    f"所以 hero 的 +{HERO_CHG:.2f}% 比伦敦金 +{XAU_CHG:.2f}% 少约 0.02 个百分点。12-31 在岸即期 16:30 收 {CNY_ON:.4f}（较前日涨 "
    f"62 基点）、离岸收 {CNH:.4f}；美元指数 12-31 纽约尾盘收 {DXY:.3f}（+0.41%），2026 年全年涨约 8%、为近十年最佳年份。"
)
xau_source = (
    f"新浪财经 hf_XAU 与伦敦金日 K：12-31 周四今开 {XAU_OPEN:.2f}（较 12-30 收盘 {XAU_PREV:.2f} 低开 {abs(OPEN_GAP):.2f} 美元），"
    f"亚市早盘一度下探 {XAU_LOW:.2f}（五周低位、距 3500 整数关仅 9 美元），午后随油价与贵金属板块拉升，纽约尾盘收 {XAU:.2f}"
    f"（+{XAU_DIFF:.2f}／+{XAU_CHG:.2f}%），最高 {XAU_HIGH:.2f}（+{HI_PCT:.2f}%）、日内振幅 {AMP:.2f}%，收在全天偏上位置。今天 "
    f"2027-01-01 元旦，伦敦金与 COMEX 全天休市（1-4 亚洲时段恢复），沿用 12-31 收盘、不造波动。驱动：特朗普正考虑对伊朗发动新一轮"
    f"军事打击（尚未最终决定）、伊朗外长称已做好战争准备、霍尔木兹海峡附近四艘油轮爆炸 → 布伦特 3 月合约收 90.33（+7.13%）、"
    f"WTI 2 月合约 80.87（+5.91%）→ 贵金属与原油齐涨、空头回补；同日白宫宣布自 2027-01-01 起对进口精炼铜加征 15% 关税（2028 年起 "
    f"30%）→ 伦铜 +4.09%、沪铜主连 +8.18%。压制未松：美元指数 {DXY:.3f}（+0.41%）、10 年期美债 5.20%（+13bp，1999 年以来最高"
    f"年终收盘）、2 年期 4.99%、CME 1 月加息 25bp 概率约 85%。旁证：COMEX 2 月期金 3596.70（+1.79%，新华社结算口径；东方财富盘中"
    f"稿为 3588.9／+1.56%）、COMEX 3 月期银 42.736（+5.34%），现货白银涨约 5%、铂钯盘中涨 7%-12%。年度：2026 年收 {XAU:.2f}，较 "
    f"2025 年收盘 4318.85 跌 {abs(YTD):.2f}%，为 2013 年以来最差；年内最高 {Y_HIGH:.2f}（01-29）、最低 {Y_LOW:.2f}（11-25）；12 月"
    f"月线 {DEC_CHG:.2f}%（对 11 月收盘 {NOV_CLOSE:.2f}）、月线四连阴。"
)

news = [
    {
        "tag": "地缘",
        "tagType": "geo",
        "title": "特朗普考虑再打伊朗、霍尔木兹四艘油轮爆炸：油价一夜涨 7%，金价深 V 收 3577.03",
        "explain": (
            "12-30 晚特朗普在海湖庄园召集国安团队讨论对伊动武，12-31 亲口说“尚未决定”；伊朗外长同日在新年讲话称已做好战争准备；"
            "当晚伊朗革命卫队称霍尔木兹海峡附近四艘油轮爆炸起火 → 布伦特 3 月合约收 90.33（+7.13%）、WTI 2 月合约 80.87（+5.91%），"
            "白银涨约 5%、铂钯盘中涨 7%-12% → 现货金从早盘 3509.10 一路拉到 3593.98、收 3577.03（+1.44%）→ 但要看清：这波是空头回补 "
            "+ 地缘溢价 + 铜关税落地一起推的，美元 107.44、10 年期美债 5.20% 的压制一点没松。"
        ),
        "source": "东方财富网 12-31、新华社 01-01",
        "url": "https://finance.eastmoney.com/news/11233,202612313969514763.html",
    },
    {
        "tag": "美国经济",
        "tagType": "data",
        "title": "初请失业金 18.8 万仍在低位，10 年期美债 5.20% 创 1999 年以来最高年终收盘",
        "explain": (
            "12-31 21:30 美国至 12-26 当周初请失业金 18.8 万（预期 19 万、前值上修至 18.2 万），续请 163.7 万（预期 167.9 万），四周"
            "均值 18.625 万 → 申请人数虽小增但仍在历史低位，说明雇主还在留人、就业市场有韧性 → 这反而强化了 12 月纪要里“2027 年还要"
            "加息”的定价：CME 1 月加息 25bp 概率约 85% → 10 年期美债收益率跳升 13bp 至 5.20%（1999 年以来最高年终收盘）、2 年期 "
            "4.99%（2024-05 以来新高）、美元指数 107.441（+0.41%）→ 无息黄金的持有成本更高，这是压住 2027 年金价的那座山。"
        ),
        "source": "东方财富网 12-31、钜亨网 01-01",
        "url": "https://finance.eastmoney.com/a/202612313969555915.html",
    },
    {
        "tag": "汇率",
        "tagType": "fx",
        "title": "美元 107.44 创近十年最佳年份，人民币中间价 6.6988 三连升、2022 年 7 月以来最高",
        "explain": (
            "12-31 美元指数纽约尾盘收 107.441（+0.41%），2026 年全年涨约 8%，为近十年最佳年度表现；同日人民币中间价报 6.6988、较"
            "前日调升 10 个基点，连续三个交易日走高，为 2022-07-11 以来最高 → 在岸即期 16:30 收 6.6688（+62 基点）、离岸 6.6669，"
            "年末结汇让即期比中间价还强 → 一强一弱两头拉扯：美元强压国际金价，人民币升值又压低以人民币计价的折算价，所以今天 hero "
            "的 +1.42% 比伦敦金 +1.44% 少约 0.02 个百分点。"
        ),
        "source": "新华网 01-01、中国经济网 12-31、新华财经 12-31",
        "url": "https://www.news.cn/world/20270101/41c051d916914f63a7953ef160317c86/c.html",
    },
    {
        "tag": "年度成绩单",
        "tagType": "data",
        "title": "2026 收官：金价跌 17.18% 为 2013 年以来最差，白银跌约四成，油价涨超 40%，铜被关税拉爆",
        "explain": (
            "12-31 收官：现货金收 3577.03，对 2025 年收盘 4318.85 跌 17.18%（2013 年以来最差）、较 1 月 29 日高点 5596.33 回撤 "
            "36.1%；现货白银全年跌约 40%（有记录以来最差）；WTI 全年涨超 40%、布伦特涨超 48%，2021 年以来最大年涨幅；美元指数全年"
            "涨约 8%，美股 12-31 三大指数四连跌收官但全年仍收红（标普 +6.14%、纳指 +5.38%、道指 +3.03%）、标普月线四连黑 → 同一天"
            "白宫宣布对进口精炼铜自 2027-01-01 起加征 15% 关税、2028 年起 30%，伦铜 +4.09%、沪铜主连 +8.18%，把黄金白银也一起带起来。"
        ),
        "source": "中新网 12-30、第一财经 12-31、金投网 12-31、钜亨网 01-01",
        "url": "https://www.yicai.com/news/103516271.html",
    },
    {
        "tag": "机构展望",
        "tagType": "data",
        "title": "2027 年机构目标价集中在 4500-5000，但共识是“上半年筑底、下半年修复”",
        "explain": (
            "各家对 2027 年底的预测：高盛 4650、瑞银与道明 5000、摩根大通 4500-4600、花旗 4500、ING 4500；MKS PAMP 给全年均价 "
            "4300、区间 3300-5000；国内国投期货给底部 3000、反弹目标 4700，并称 3500 下方已具备配置底仓性价比、投机不宜押注抄底 → "
            "逻辑一致：上半年还在加息后半场（12 月纪要指向 2027 年继续加息、CME 1 月 85%）+ 美元 107 高位 → 先震荡筑底；等加息见顶、"
            "通胀回落，下半年才有修复 → 世界黄金协会给双向情景：利率高位且美元再强则较 11 月均价再跌 10%-15%，经济转弱则反弹 "
            "10%-20%。"
        ),
        "source": "证券时报 12-27、中新网 12-30、中国经济网 12-26",
        "url": "https://www.stcn.com/article/detail/4397232.html",
    },
    {
        "tag": "国内市场",
        "tagType": "data",
        "title": "内盘也深 V：Au9999 收 768.36（+0.37%）翻红，上金所元旦休市三天、1-4 复市",
        "explain": (
            "12-31 上金所 Au99.99 开 760.10、早盘 10:25 报 760.97（-0.60%）一度翻绿，午后随外盘拉回，日盘 15:30 收 768.36（+0.37%，"
            "对 12-30 收盘 765.53），日内最低 753.60、最高 770.00；黄金 T+D 766.50（+0.12%）、沪金主连 769.80（+0.19%）→ 12-31 晚"
            "无夜盘（上金所公告元旦 1-1 至 1-3 休市、1-4 起照常开市）→ 今天元旦内盘外盘全休，报价沿用 12-31 收盘、不造波动；按中间价"
            "反推 768.36 约合 3567.6 美元，比伦敦金 3577.03 低 9.4 美元，内盘略贴水；1-4 复市后 Au(T+D) 保证金降至 12%、涨跌停 11%，"
            "杠杆资金会回来，留意跳空。"
        ),
        "source": "上海黄金交易所 12-31、东方财富 01-01",
        "url": "https://finance.eastmoney.com/a/202701013969632335.html",
    },
]

trend = {
    "short": (
        f"12-31 深 V 收 {XAU:.2f}（+{XAU_CHG:.2f}%），最低 {XAU_LOW:.2f}、最高 {XAU_HIGH:.2f}，收复 5 日线 3531 与中轨 3560，"
        "但 3600-3611 未破前只能当超跌反抽；今天元旦休市沿用该收盘，支撑 3560／3530／3509"
    ),
    "shortVal": 0,
    "mid": (
        "偏空：12 月纪要几乎全体认为 2027 年还要加息、两位称必要时可超 25 个基点，CME 1 月加息 85%，10 年期美债 5.20%、美元 "
        "107.44 创近十年最佳年份，油价涨还会推高通胀预期、强化紧缩"
    ),
    "midVal": -1,
    "long": (
        "偏多：2026 年跌 17.18%、自 1 月 5596.33 回撤 36.1%，月线四连阴已把利空打得较充分；央行前三季净购金 675 吨、ETF 前 11 个月"
        "净流入约 400 亿美元，机构目标 4500-5000，但拐点要等加息终点"
    ),
    "longVal": 1,
    "action": "watch",
    "advice": (
        f"元旦休市，价停 {XAU:.0f}（+{XAU_CHG:.2f}%）。买：{p_buy1} 试、{p_buy2} 加；"
        f"卖：{p_sell1} 减、{p_sell2} 止盈，破 {p_stop} 止损。"
    ),
}
ADV_LEN = len(re.sub(r"<[^>]+>", "", trend["advice"]))
assert 170 <= ADV_LEN <= 200, (ADV_LEN, trend["advice"])

plan = {
    "buy": {
        "trigger": (
            f"现在是 {XAU:.0f}，刚在 {XAU_LOW:.2f} 上方深 V 反弹 {XAU_CHG:.2f}%，别追高：等回踩 {p_buy1} 且 1 小时不再创新低，先拿三分"
            f"之一仓位——3560 是 12-31 的中轨、3550 是突破平台，回踩不破才算把反弹坐实；若直接跌破 3550，退到 {p_buy2} 再补一档——"
            f"3509.10 是 12-31 的日内低点兼五周低位、3526 是 S1 支撑。只有站回 3595 上方才算修复，否则都是超跌反抽。"
        ),
        "price": "3550-3560 美元/盎司 先试；3510-3525 美元/盎司 加仓",
        "reason": "纪要偏鹰、美元 107.44 仍压顶，反弹当天别追；等回踩中轨与前低附近、确认不破再买，成本低一档。",
    },
    "sell": {
        "trigger": (
            f"手上有的分两档减：反弹到 {p_sell1} 先减一半——3593.98 是 12-31 的日内高点、3610.97 是 R1 阻力兼 3600 整数关上方第一道"
            f"压力；若还能冲到 {p_sell2} 再减一档——3644.91 是 R2、3650 是 12 月密集成交区。反过来，若 1-4 复市后直接跌破 {p_stop} "
            f"并收在下方，说明 S2 3475 失守、3426 前低不保，止损离场。"
        ),
        "price": "3595-3610 美元/盎司 减仓；3640-3660 美元/盎司 止盈；跌破 3465-3480 美元/盎司 止损",
        "reason": "反弹是减仓窗口；跌破 3480 意味着 3426 前低难保，下一档看 3400。",
    },
    "note": (
        f"价位按 12-31 中间价 {RATE:.4f} 折算（今天元旦汇市休市、中间价沿用 12-31；积存金口径同此，实际以银行挂牌为准）；按 12-31 "
        f"在岸收盘 {CNY_ON:.4f} 折算整体低约 {ON_DISC:.2f} 元/克。12-31 早报的 {HERO_SNAP:.1f} 是 10:25 快照，收盘回填后是 "
        f"{HERO:.1f}，别拿 {HERO_SNAP:.1f} 直接减今天的 {HERO:.1f}。今天全球主要市场休市、1-4 复市，跳空风险大；以上仅供参考，"
        "不构成投资建议。"
    ),
}

teach = {
    "title": "为什么年末最后一天的行情总被放大？——薄市、空头回补、调仓三件事",
    "body": (
        "<ol>"
        "<li>薄市效应：12-31 夹在圣诞与元旦之间，做市商缩表、挂单稀薄，同样一笔买单能把价格推得比平时远——当天伦敦金从 "
        "3509.10 拉到 3593.98，日内振幅 2.41%，白银涨约 5%、铂钯盘中涨 7%-12%，一半是“人少”放大的。</li>"
        "<li>空头回补与调仓：12-30 刚砸到五周低 3513.47，年底前空头要平仓锁利润、机构要做年度调仓和风控，买盘回补又撞上地缘消息"
        "（美伊局势、霍尔木兹油轮爆炸）与铜关税落地，就成了那根深 V。</li>"
        "<li>对小白的意思：薄市里的反弹含金量要打折，先别当“反转”——等 1-4 复市、成交和波动回到正常水平，看能不能站稳 "
        "3595-3610 美元，再决定是加仓还是减仓。</li>"
        "</ol>"
    ),
    "source": "新浪财经 hf_XAU、东方财富网 12-31、金投网 12-31",
}

knowledge = [
    {
        "cat": "缺口与口径",
        "title": "12-31 的 761.3 是 10:25 快照，收盘回填后是 770.4——别直接相减",
        "summary": (
            f"今天元旦休市，价格与涨跌幅整体沿用 12-31 收盘；12-31 伦敦金收 {XAU:.2f}（+{XAU_CHG:.2f}%），早报 10:25 的 "
            f"{SNAP_1231:.2f}（hero {HERO_SNAP:.1f}）是盘中快照，按 6.6988 折算 hero {HERO:.1f}，差 {SNAP_DIFF:.2f} 美元≈"
            f"{SNAP_CNY:.1f} 元/克；正确基准是 12-30 收盘折算的 {HERO_PREV:.1f}，{HERO_PREV:.1f}→{HERO:.1f} 为 +{HERO_CHG:.2f}%。"
        ),
        "detail": (
            f"①12-31 伦敦金今开 {XAU_OPEN:.2f}，亚市早盘探 {XAU_LOW:.2f}（五周低位），10:25 报 {SNAP_1231:.2f}，午后随油价与贵金属"
            f"板块拉升，纽约尾盘收 {XAU:.2f}（+{XAU_CHG:.2f}%），最高 {XAU_HIGH:.2f}、振幅 {AMP:.2f}%——早报的快照比收盘低 "
            f"{SNAP_DIFF:.2f} 美元，折算差 {SNAP_CNY:.1f} 元/克（{HERO_SNAP:.1f}→{HERO:.1f}）；②所以不要拿 12-31 早报的 {HERO_SNAP:.1f} "
            f"直接减今天沿用收盘的 {HERO:.1f}，会误算成 +{NAIVE_CHG:.2f}%；正确基准是 12-30 收盘 {XAU_PREV:.2f} 按 12-30 中间价 "
            f"{FXP:.4f} 折算的 {HERO_PREV:.1f}，{HERO_PREV:.1f}→{HERO:.1f} 为 +{HERO_CHG:.2f}%（伦敦金 +{XAU_CHG:.2f}%，中间价升值 "
            f"0.015% 拖约 0.02 个百分点）；③今天 01-01 元旦，伦敦金、COMEX、上金所与外汇交易中心全休，表中四个价格的 value 与 "
            f"change 全部沿用 12-31 收盘口径，不是今天的新变动；④图表已把 12-31 点由 {SNAP_1231:.2f} 回填为 {XAU:.2f}，并补 01-01 点"
            f"（与 12-31 同值 {XAU:.2f}），丢 12-02 一点、events 索引整体 -1。"
        ),
        "source": "新浪财经伦敦金日 K 与 hf_XAU、上海黄金交易所、中国外汇交易中心",
    },
    {
        "cat": "年度与展望",
        "title": "2026 年黄金跌 17.18%、2013 年以来最差；2027 年机构目标集中在 4500-5000",
        "summary": (
            f"2026 年现货金收 {XAU:.2f}，较 2025 年收盘 4318.85 跌 {abs(YTD):.2f}%，年内高 {Y_HIGH:.2f}（01-29）、低 {Y_LOW:.2f}"
            f"（11-25），自高点回撤 {abs(DD):.1f}%；12 月 {DEC_CHG:.2f}% 月线四连阴；2027 目标：高盛 4650、瑞银与道明 5000、摩根"
            "大通 4500-4600、花旗 4500、MKS 均价 4300。"
        ),
        "detail": (
            f"①年度：2026-12-31 收 {XAU:.2f}，对 2025-12-31 收盘 4318.85 跌 {abs(YTD):.2f}%，为 2013 年以来最差年度表现；1 月 29 日"
            f"盘中最高 {Y_HIGH:.2f}，11 月 25 日最低 {Y_LOW:.2f}，自高点回撤 {abs(DD):.1f}%；月线 9-12 月连跌四个月，12 月 "
            f"{DEC_CHG:.2f}%（对 11 月收盘 {NOV_CLOSE:.2f}）；②归因：美联储 2026 年两次加息共 50bp 至 4.00%-4.25%，12 月纪要仍指向 "
            "2027 年继续加息，美元指数全年涨约 8% 创近十年最佳、10 年期美债 5.20%，黄金不生息、持有成本高；③2027 展望：高盛 4650、"
            "瑞银与道明 5000（涨幅多在下半年）、摩根大通 4500-4600、花旗 4500、ING 4500、MKS 均价 4300（区间 3300-5000）；国内国投"
            "期货给底部 3000、反弹目标 4700，认为 3500 下方可建立配置底仓；世界黄金协会给双向情景——利率持续高位且美元再强则较 11 月"
            "均价再跌 10%-15%，经济转弱则反弹 10%-20%；④支撑：2026 年前 11 个月全球黄金 ETF 净流入约 400 亿美元，央行前三季度净购金 "
            "675 吨、同比 +6%。"
        ),
        "source": "新浪财经伦敦金日 K、中新网年终特稿 12-30、证券时报 12-27、金投网 12-31、中国经济网 12-26",
    },
    {
        "cat": "国内",
        "title": "12-31 内盘深 V：Au9999 收 768.36（+0.37%）、中间价三连升创 2022 年 7 月以来最高",
        "summary": (
            f"12-31 上金所 Au99.99 开 {AU_OPEN:.2f}、低 {AU_LOW:.2f}、高 {AU_HIGH:.2f}、收 {AU:.2f}（+{AU_CHG:.2f}%），T+D "
            f"{TD:.2f}（+{TD_CHG:.2f}%）、沪金主连 769.80（+0.19%）；中间价 6.6988 连续三日走高、为 2022-07-11 以来最高，在岸收 "
            "6.6688；元旦休市 1-1 至 1-3、12-31 晚无夜盘，1-4 复市且 Au(T+D) 保证金降至 12%。"
        ),
        "detail": (
            f"①Au99.99：12-31 日盘开 {AU_OPEN:.2f}、高 {AU_HIGH:.2f}、低 {AU_LOW:.2f}、收 {AU:.2f}（较 12-30 收盘 {AU_PREV:.2f} "
            f"涨 {AU_DIFF:.2f}／+{AU_CHG:.2f}%，SGE 官方 Dailyhq），早盘 10:25 还报 760.97（-0.60%）一度翻绿，午后跟外盘拉回；"
            f"12-31 晚无夜盘，所以今天 01-01 无新成交，表中沿用 {AU:.1f}；②T+D 收 {TD:.2f}（+{TD_CHG:.2f}%），沪金主连 769.80"
            f"（+0.19%）；按中间价把 {AU:.2f} 反推美元约 {AU * 31.1035 / RATE:.1f}，比伦敦金 {XAU:.2f} 低约 {abs(AU_OVER):.1f} 美元"
            f"（≈{abs(AU_DISC):.1f} 元/克），内盘略贴水、无溢价；③汇率：12-31 中间价 {RATE:.4f} 较 12-30 的 {FXP:.4f} 调升 10 个"
            f"基点，连续第三个交易日走高、为 2022-07-11 以来最高（新华财经、中新网）；在岸 16:30 收 {CNY_ON:.4f}（+62 基点）、"
            f"离岸 {CNH:.4f}，年末结汇让即期明显强于中间价（hero 按中间价折算 {HERO:.2f}，按在岸折算 {HERO_ON:.2f}，差 {ON_DISC:.2f} "
            "元/克属口径差）；④休市与风控：上金所公告 2027-01-01 至 01-03 休市、12-31 晚无夜市交易、01-04 起照常开市；元旦期间维持"
            "现有黄金白银延期品种涨跌停与保证金不变，01-04 复市后首个无单边市交易日收盘清算时起，Au(T+D) 等保证金比例下调为 12%、"
            "下一交易日起涨跌幅限制 11%，Ag(T+D) 保证金 18%、涨跌停 17%。"
        ),
        "source": "上海黄金交易所 Dailyhq 与休市公告、中国外汇交易中心、中国经济网 12-31、东方财富 01-01",
    },
]

# ---------------- 图表 ----------------
labels = PREV["chart"]["labels"][1:] + ["01-01"]
old_vals = list(PREV["chart"]["values"][1:])
assert len(labels) == 30 and len(old_vals) == 29
assert labels[0] == "12-03" and labels[-2] == "12-31" and labels[-1] == "01-01", (labels[0], labels[-2])
assert old_vals[0] == 3733.3 and old_vals[-1] == 3534.74, (old_vals[0], old_vals[-1])
assert old_vals[-2] == 3526.4
old_vals[-1] = round(XAU, 2)          # 12-31 快照 3534.74 → 收盘 3577.03
values = old_vals + [round(XAU, 2)]   # 01-01 休市沿用
assert len(values) == 30
assert values[-2] == 3577.03 and values[-1] == 3577.03 and values[-3] == 3526.4 and values[-4] == 3543.09

EV_1231 = (
    f"12-31 周四收官日深 V 反弹、收 {XAU:.2f}（+{XAU_CHG:.2f}%）：今开 {XAU_OPEN:.2f}（较 12-30 收盘 {XAU_PREV:.2f} 低开 "
    f"{abs(OPEN_GAP):.2f} 美元），亚市早盘下探 {XAU_LOW:.2f}（五周低位），10:25 还在 {SNAP_1231:.2f} 附近拉锯，午后随油价与贵金属"
    f"板块一起拉升，纽约尾盘收 {XAU:.2f}（+{XAU_DIFF:.2f}／+{XAU_CHG:.2f}%），最高 {XAU_HIGH:.2f}、日内振幅 {AMP:.2f}%。驱动："
    "①特朗普正考虑对伊朗发动新一轮军事打击（尚未决定）、伊朗外长称已做好战争准备、霍尔木兹海峡附近四艘油轮爆炸 → 布伦特 3 月"
    "合约 90.33（+7.13%）、WTI 2 月合约 80.87（+5.91%）；②白宫宣布 2027-01-01 起对进口精炼铜加征 15% 关税（2028 年升至 30%）"
    " → 伦铜 +4.09%、沪铜主连 +8.18%，贵金属与工业金属齐涨、空头回补；③压制未松：美元指数 107.441（+0.41%）、10 年期美债 5.20%"
    "（+13bp，1999 年以来最高年终收盘）、2 年期 4.99%、CME 1 月加息 25bp 概率约 85%。全年收 3577.03、跌 17.18%（2013 年以来最差）、"
    f"12 月 {DEC_CHG:.2f}% 月线四连阴。国内 Au99.99 日盘收 {AU:.2f}（+{AU_CHG:.2f}%，开 {AU_OPEN:.2f}／高 {AU_HIGH:.2f}／低 "
    f"{AU_LOW:.2f}），T+D {TD:.2f}。注：12-31 早报 10:25 报 {SNAP_1231:.2f}（hero {HERO_SNAP:.1f}）为盘中快照，已按收盘回填为 "
    f"{XAU:.2f}（差 {SNAP_DIFF:.2f} 美元≈{SNAP_CNY:.1f} 元/克，折算 hero 应为 {HERO:.1f}）。"
)
EV_0101 = (
    "01-01 周五元旦：伦敦金、COMEX、上金所与外汇交易中心全休（国际盘 1-4 亚洲时段恢复，上金所 1-4 起照常开市、12-31 晚无夜盘），"
    "金价停在 12-31 纽约收盘 3577.03，与 12-31 同值、不造波动。元旦当天无新数据，盘外看两件事：①美伊局势——特朗普称尚未决定"
    "是否重启打击、伊朗称已做好战争准备，若 1-4 复市前局势升级，油价与金价可能跳空高开；②美联储 12 月纪要仍指向 2027 年继续加息"
    "（CME 1 月加息 85%），美元 107.44、10 年期美债 5.20% 是压顶的两座山。2027 年机构目标价集中在 4500-5000（高盛 4650、"
    "瑞银 5000、摩根大通 4500-4600），共识是上半年筑底、下半年修复；国内 1-4 复市后 Au(T+D) 保证金降至 12%、涨跌停 11%。"
)

events = []
for e in PREV["chart"]["events"]:
    ni = e["index"] - 1
    if ni < 0:
        continue
    if e["date"] == "12-31":
        events.append({"index": ni, "date": "12-31", "text": EV_1231})
    else:
        events.append({"index": ni, "date": e["date"], "text": e["text"]})
assert len(events) == 29 and events[0]["index"] == 0 and events[0]["date"] == "12-03"
assert events[-1]["date"] == "12-31" and events[-1]["index"] == 28
events.append({"index": 29, "date": "01-01", "text": EV_0101})
assert len(events) == 30

chart_source = (
    "伦敦金 XAUUSD 日线收盘（新浪财经 hf_XAU 日 K 与实时报价为主，媒体口径交叉校验）。12-31 早报 10:25 快照 3534.74 已按纽约收盘"
    "回填 3577.03（+1.44%）；2027-01-01 元旦国际盘休市，该点沿用 12-31 收盘 3577.03、不造波动。常规日更：丢 12-02 一点、补 01-01 "
    "一点，events 索引整体 -1；12-25 圣诞与 12-26/27 周末点仍在窗口内与 12-24 同值 3636.76。"
)

doc = {
    "_meta": {
        "updated": (
            f"{NOW} CST（元旦休市：伦敦金、COMEX、上金所与外汇交易中心全部休市，四个价格与涨跌幅整体沿用 12-31 收盘口径；标称 09:00 "
            f"触发、实际约 10:04 触发，延迟约 64 分钟（<360 分钟，不标延迟交付）；伦敦金沿用 12-31 收盘 {XAU:.2f}（+{XAU_CHG:.2f}%）、"
            f"hero {HERO:.1f}（+{HERO_CHG:.2f}%）、AU9999 沿用 {AU:.2f}（+{AU_CHG:.2f}%）、中间价沿用 {RATE:.4f}；12-31 早报 10:25 "
            f"快照 {SNAP_1231:.2f} 已按收盘 {XAU:.2f} 回填；updateTime 固定 09:00）"
        ),
        "dataSources": [
            {"name": "新浪财经 伦敦金日K与外汇行情", "url": "https://finance.sina.com.cn"},
            {"name": "上海黄金交易所", "url": "https://www.sge.com.cn"},
            {"name": "中国外汇交易中心", "url": "https://www.chinamoney.com.cn"},
            {"name": "金投网", "url": "https://www.cngold.org"},
            {"name": "东方财富网", "url": "https://finance.eastmoney.com"},
            {"name": "中国经济网", "url": "https://finance.ce.cn"},
            {"name": "证券时报网", "url": "https://www.stcn.com"},
            {"name": "第一财经", "url": "https://www.yicai.com"},
            {"name": "新华网", "url": "https://www.news.cn"},
        ],
    },
    "date": DATE,
    "weekday": "周五",
    "title": "今日金价早报",
    "updateTime": "09:00",
    "prices": [
        {"label": "招行积存金买入价", "value": f"{HERO:.1f}", "unit": "¥/克", "change": round(HERO_CHG, 2),
         "hero": True, "source": hero_source, "note": hero_note},
        {"label": "上海金 AU9999", "value": f1(AU), "unit": "¥/克", "change": round(AU_CHG, 2), "source": au_source},
        {"label": "美元汇率", "value": f"{RATE:.2f}", "unit": "USD/CNY", "change": round(FX_CHG, 2), "source": fx_source},
        {"label": "伦敦金 XAUUSD", "value": f1(XAU), "unit": "$/盎司", "change": round(XAU_CHG, 2), "source": xau_source},
    ],
    "news": news,
    "trend": trend,
    "plan": plan,
    "teach": teach,
    "knowledge": knowledge,
    "chart": {
        "labels": labels,
        "values": values,
        "events": events,
        "source": chart_source,
    },
}

raw = json.dumps(doc, ensure_ascii=False, indent=2)
assert "%%" not in raw, "字面双百分号"
assert "\ufffd" not in raw, "U+FFFD"
out = os.path.join(BASE, "daily", DATE + ".json")
assert not os.path.exists(out), "daily 已存在，幂等中止"
open(out, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", out, len(raw), "chars | advice", ADV_LEN, "| hero", round(HERO, 3), "| pairs",
      p_buy1, "/", p_buy2, "/", p_sell1, "/", p_sell2, "/", p_stop)
