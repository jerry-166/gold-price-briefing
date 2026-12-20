# -*- coding: utf-8 -*-
"""构建 2026-12-20（周日）早报 JSON。纯 f-string，禁 % 格式化；产物级门禁 assert。
周日休市：伦敦金/AU9999/中间价沿用 12-18 收盘口径；12-18 早报 22:16 快照 3639.23 已按纽约收盘 3658.02 回填；
12-19（周六）未出稿，图表补 12-19、12-20 两点，events 索引 -2。"""
import json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = json.load(open(os.path.join(BASE, "daily", "2026-12-18.json"), encoding="utf-8"))
QRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "q_20261220.txt"), "rb").read().decode("gbk")
KRAW = open(os.path.join(BASE, ".workbuddy", "tmp", "k_xau_20261220.txt"), encoding="utf-8").read()


def parse(prefix):
    m = re.search(r'var hq_str_%s="([^"]*)"' % prefix, QRAW)
    assert m, "quote missing " + prefix
    return m.group(1).split(",")


qx = parse("hf_XAU")
qa = parse("gds_AU9999")
qt = parse("gds_AUTD")
assert qx[12] == "2026-12-19" and qa[12] == "2026-12-19" and qt[12] == "2026-12-19"
# hf_XAU 12-19 05:54 最后一笔
XAU = float(qx[0]); XAU_PREV = float(qx[7]); XAU_OPEN = float(qx[8])
XAU_HIGH = float(qx[4]); XAU_LOW = float(qx[5]); XQ_TIME = qx[6]
# 新浪伦敦金日 K 交叉校验 12-18 收盘
mk = re.search(r'var _XAU=\(\[(.*)\]\);', KRAW, re.S)
KARR = json.loads("[" + mk.group(1) + "]")
KD = {r["date"]: r for r in KARR}
k18 = KD["2026-12-18"]; k17 = KD["2026-12-17"]; k14 = KD["2026-12-14"]
assert abs(float(k18["close"]) - XAU) < 1e-6, (k18, XAU)
assert abs(float(k18["high"]) - XAU_HIGH) < 1e-6 and abs(float(k18["low"]) - XAU_LOW) < 1e-6
assert abs(float(k18["open"]) - XAU_OPEN) < 1e-6
assert abs(float(k17["close"]) - XAU_PREV) < 1e-6
WEEK_HIGH = float(k14["high"])  # 本周高点（12-14 高 3747.53）
WEEK_LOW = float(KD["2026-12-16"]["low"])  # 本周低点（12-16 低 3613.44）
assert 3747 < WEEK_HIGH < 3748 and 3613 < WEEK_LOW < 3614

# gds_AU9999 12-19 02:30 夜盘收盘（归属 12-21 周一）
AU = float(qa[0]); AU_PREV = float(qa[7]); AU_OPEN = float(qa[8])
AU_HIGH = float(qa[4]); AU_LOW = float(qa[5]); AQ_TIME = qa[6]
assert AQ_TIME.startswith("02:3") and abs(AU - 792.00) < 1e-6 and abs(AU_PREV - 792.82) < 1e-6
assert abs(AU_HIGH - 799.00) < 1e-6 and abs(AU_LOW - 783.00) < 1e-6
TD = float(qt[0]); TD_PREV = float(qt[7]); TQ_TIME = qt[6]
assert abs(TD - 791.05) < 1e-6 and abs(TD_PREV - 792.68) < 1e-6

DATE = "2026-12-20"
RATE = 6.7060      # 12-18 中间价（周日沿用；12-17 为 6.7087，调升 27 基点）
FXP = 6.7087
CNH = 6.7109       # 12-19 05:59 离岸
CNY_ON = 6.7030    # 12-19 03:00 在岸夜盘收
X15_CLOSE = 3703.32
X16_CLOSE = 3658.00
X17_CLOSE = 3694.65
X18_PREV_SNAP = 3639.23   # 12-18 早报 22:16 快照
WEEK_BASE = 3729.70       # 12-11 收盘
AU17_CLOSE = 797.47
AU18_CLOSE = 792.82
TD17_CLOSE = 796.37
HERO18_SNAP = 784.6
NOW = os.environ.get("NOW", "2026-12-20 11:15")
HHMM = NOW.split(" ")[1]
assert NOW.startswith("2026-12-20 ")


def cny(usd, r=None):
    return usd * (r if r else RATE) / 31.1035


def y(usd):
    return int(round(cny(usd)))


def pair(a, b):
    return f"{a}-{b} 美元（约 {y(a)}-{y(b)} 元/克）"


p_buy1 = pair(3613, 3628)
p_buy2 = pair(3570, 3585)
p_sell1 = pair(3700, 3712)
p_sell2 = pair(3740, 3747)
p_stop = pair(3595, 3600)
assert p_buy1 == "3613-3628 美元（约 779-782 元/克）"
assert p_buy2 == "3570-3585 美元（约 770-773 元/克）"
assert p_sell1 == "3700-3712 美元（约 798-800 元/克）"
assert p_sell2 == "3740-3747 美元（约 806-808 元/克）"
assert p_stop == "3595-3600 美元（约 775-776 元/克）"

HERO = cny(XAU)
HERO_PREV = cny(XAU_PREV, FXP)
HERO_CHG = (HERO / HERO_PREV - 1) * 100
XAU_CHG = (XAU / XAU_PREV - 1) * 100
AU_CHG = (AU / AU_PREV - 1) * 100
AU18_DAY = (AU18_CLOSE / AU17_CLOSE - 1) * 100
FX_CHG = (RATE / FXP - 1) * 100
AMP = (XAU_HIGH - XAU_LOW) / XAU_PREV * 100
WEEK_CHG = (XAU / WEEK_BASE - 1) * 100
WEEK_USD = XAU - WEEK_BASE
SNAP_HERO = cny(X18_PREV_SNAP)
BACKFILL_Y = HERO - HERO18_SNAP
BACKFILL_PCT = (HERO / HERO18_SNAP - 1) * 100
SNAP_DIFF_USD = XAU - X18_PREV_SNAP
AU_DISC = AU - HERO
AU_OVER_USD = AU * 31.1035 / RATE - XAU
CNH_CNY = cny(XAU, CNH)
ON_CNY = cny(XAU, CNY_ON)
CNH_DISC = HERO - CNH_CNY
ON_DISC = HERO - ON_CNY
HERO_PP = abs(HERO_CHG - XAU_CHG)

# ---- 门禁 ----
assert round(HERO, 1) == 788.7, HERO
assert round(HERO_PREV, 1) == 796.9, HERO_PREV
assert round(HERO_CHG, 2) == -1.03, HERO_CHG
assert round(XAU_CHG, 2) == -0.99, XAU_CHG
assert round(AU_CHG, 2) == -0.10, AU_CHG
assert round(AU18_DAY, 2) == -0.58, AU18_DAY
assert round(FX_CHG, 2) == -0.04, FX_CHG
assert round(AMP, 2) == 2.29, AMP
assert round(WEEK_CHG, 2) == -1.92, WEEK_CHG
assert round(SNAP_HERO, 1) == 784.6, SNAP_HERO
assert round(BACKFILL_Y, 1) == 4.1, BACKFILL_Y
assert round(BACKFILL_PCT, 2) == 0.52, BACKFILL_PCT
assert round(SNAP_DIFF_USD, 2) == 18.79, SNAP_DIFF_USD
assert round(AU_DISC, 1) == 3.3, AU_DISC
assert round(AU_OVER_USD, 1) == 15.4, AU_OVER_USD
assert round(CNH_DISC, 1) == -0.6, CNH_DISC
assert round(ON_DISC, 1) == 0.4, ON_DISC
assert round(HERO_PP, 2) == 0.04, HERO_PP
assert -80 < (XAU - XAU_PREV) < -30, XAU - XAU_PREV
assert abs(ON_CNY - HERO) < 1.0 and abs(CNH_CNY - HERO) < 1.0

for usd, exp in [(3613, 779), (3628, 782), (3570, 770), (3585, 773),
                 (3700, 798), (3712, 800), (3740, 806), (3747, 808),
                 (3595, 775), (3600, 776), (3613.44, 779), (3627.87, 782),
                 (3747.53, 808)]:
    assert y(usd) == exp, (usd, y(usd), cny(usd), exp)

hero_note = (
    f"实际以银行挂牌为准。口径三层：①今天是周日，国际现货盘（12-19 06:00 起停至 12-21 06:00 重开）与上金所全停，"
    f"现价取 12-18 纽约收盘 {XAU:.2f}（新浪 hf_XAU 12-19 {XQ_TIME} 与伦敦金日 K 一致），昨收基准是 12-17 纽约收盘 "
    f"{XAU_PREV:.2f}（按 12-17 中间价 6.7087 折算 {HERO_PREV:.1f} 元/克），以 12-18 中间价 6.7060 折算今天报 "
    f"{HERO:.1f}，{HERO_CHG:.2f}% 就是这么来的。②昨天 12-18 早报延迟到 22:08 才触发，报的 {HERO18_SNAP:.1f}／-1.54% "
    f"是 22:16 盘中快照（{X18_PREV_SNAP:.2f}），当天美盘最低 {XAU_LOW:.2f} 后尾盘被买回，实际收 {XAU:.2f}，按收盘回填是 "
    f"{HERO:.1f}／{HERO_CHG:.2f}%，比快照高 {BACKFILL_Y:.1f} 元/克（+{BACKFILL_PCT:.2f}%）——别拿昨天的 {HERO18_SNAP:.1f} "
    f"减今天的 {HERO:.1f} 说今天涨了 {BACKFILL_PCT:.2f}%，今天没有新行情，这 {BACKFILL_PCT:.2f}% 是「快照改收盘」的修正。"
    f"③汇率：中间价 6.7060 比 12-17 的 6.7087 调升 27 个基点（{FX_CHG:.2f}%），使 hero 的 {HERO_CHG:.2f}% 比伦敦金本身的 "
    f"{XAU_CHG:.2f}% 多跌 {HERO_PP:.2f} 个百分点；按中间价折算 {HERO:.1f}，比按 12-18 在岸夜盘 {CNY_ON:.4f} 折算的 "
    f"{ON_CNY:.1f} 高约 {ON_DISC:.1f} 元/克，比按离岸 {CNH:.4f} 折算的 {CNH_CNY:.1f} 低约 {abs(CNH_DISC):.1f} 元/克"
    f"——中间价与即期已基本并轨，折算差只有零头，不像月初差 4-5 元。"
)

advice = (
    f"周日休市，周五收 {XAU:.0f} 跌 {abs(XAU_CHG):.2f}%、周线两连阴。买：{p_buy1} 试仓、{p_buy2} 加仓；"
    f"卖：{p_sell1} 减仓、{p_sell2} 止盈，跌破 {p_stop} 止损。仅供参考。"
)
assert 175 <= len(advice) <= 200, len(advice)
for token in ("3613-3628", "3570-3585", "3700-3712", "3740-3747", "3595-3600"):
    assert token in advice, token

# ---- 图表滚动：周末跨 2 个自然日，丢 11-19/11-20，补 12-19/12-20，events 索引 -2 ----
labels = PREV["chart"]["labels"][2:] + ["12-19", "12-20"]
vals = list(PREV["chart"]["values"][2:])
assert len(vals) == 28 and len(labels) == 30
assert labels[0] == "11-21" and labels[-3] == "12-18" and labels[-1] == "12-20"
assert vals[0] == 3534.6 and vals[-1] == 3639.23, (vals[0], vals[-1])
vals[-1] = round(XAU, 2)  # 12-18 快照 3639.23 回填为纽约收盘 3658.02
values = vals + [round(XAU, 2), round(XAU, 2)]
assert len(labels) == len(values) == 30
assert values[22] == 3729.7 and values[23] == 3665.67 and values[24] == 3703.32
assert values[25] == 3658.0 and values[26] == 3694.65
assert values[27] == 3658.02 and values[28] == 3658.02 and values[29] == 3658.02

events = []
for e in PREV["chart"]["events"]:
    ni = e["index"] - 2
    if ni < 0:
        continue
    txt = e["text"]
    if e["date"] == "12-18":
        txt = txt + (
            f"（收盘回填：周五美盘最低 {XAU_LOW:.2f}，随后密歇根大学消费者信心终值 56.4、1 年通胀预期 3.7%→3.5%、"
            f"5 年 3.3%→3.2% 带来尾盘承接，金价自低位拉回，纽约收盘 {XAU:.2f}（{XAU - XAU_PREV:+.2f}／{XAU_CHG:+.2f}%）；"
            f"12-18 早报 22:16 报的 {X18_PREV_SNAP:.2f} 是盘中快照，本期图表已按真实收盘回填为 {XAU:.2f}，差 "
            f"{SNAP_DIFF_USD:.2f} 美元≈{BACKFILL_Y:.1f} 元/克，昨日 hero {HERO18_SNAP:.1f} 按收盘折算应为 {HERO:.1f}；"
            f"周线由快照口径的 -2.43% 修正为 {WEEK_CHG:.2f}%。）"
        )
    events.append({"index": ni, "date": e["date"], "text": txt})
assert len(events) == 28 and events[-1]["index"] == 27 and events[-1]["date"] == "12-18"

events.append({
    "index": 28,
    "date": "12-19",
    "text": (
        f"12-19 周六休市（国际现货盘 12-19 06:00 起停至 12-21 06:00 重开，上金所与外汇交易中心全停）：金价停在 12-18 "
        f"纽约收盘 {XAU:.2f} 美元，与 12-18 同值、不造波动；周六未出早报（周末非交易日，不计入缺跑）。本周（12-14~12-18）"
        f"累跌 {abs(WEEK_CHG):.2f}%（{WEEK_USD:+.2f} 美元，对 12-11 收盘 3729.70），周线两连阴；周内高 {WEEK_HIGH:.2f}（周一，"
        f"汇通口径 3747.34）、低 {WEEK_LOW:.2f}（周三，汇通口径 3613.41-3613.46）。盘外：美元指数收 106.292（+0.23%，"
        "周线八连涨、2023 年 7 月以来最长，本周涨约 0.6%-0.9%），10 年期美债 4.987%、2 年期 4.81%，CME 1 月加息概率 "
        "83%-85%；SPDR 黄金 ETF 持仓 1024.96 吨（12-18 持平）；金饰下调：周生生 1110 元/克（-9）、周大福 1111（-5）、"
        "老凤祥 1106（-9）。Kitco 周度调查 13 位分析师仅 3 人看涨、4 人看跌、6 人看横盘，散户 190 票看涨 38%、看跌 38%。"
    ),
})
events.append({
    "index": 29,
    "date": "12-20",
    "text": (
        f"12-20 周日休市（国际盘 12-21 06:00 重开、上金所 09:00 开盘），金价仍停在 12-18 纽约收盘 {XAU:.2f} 美元，与 12-19 "
        "同值、不造波动。下周日历因圣诞缩短：12-22 美国 12 月谘商会消费者信心指数、里士满联储制造业指数；12-23 21:30 "
        "美国 11 月 PCE 与核心 PCE（市场预期同比 3.3%、与前值持平）＋三季度 GDP 终值＋耐用品订单＋新屋销售同发；12-24 "
        "美股提前收市、12-25 圣诞休市。机构分歧：德国商业银行预计美联储 2027 年一季度结束加息、2027 年末目标价 4100 美元；"
        "FxPro 警告若央行继续释放加息信号，金价可能下探 3200-3300；StoneX 认为可能先跌破 3453 低点洗盘再企稳。技术边界："
        f"上方 3700-3712（周五反抽顶）、{WEEK_HIGH:.0f}（周高），下方 3627-3613（周低带）、3600，破则 3550。"
    ),
})
assert len(events) == 30
assert [e["index"] for e in events] == list(range(30))
for e in events:
    assert labels[e["index"]] == e["date"], (e["index"], e["date"], labels[e["index"]])

brief = {
    "_meta": {
        "updated": (
            f"{NOW} CST（周日休市：国际现货盘与上金所全停，价格为 12-18 纽约收盘 {XAU:.2f} 口径；标称 09:00 触发，"
            "实际延迟约 127 分钟（约 2 小时 7 分，11:07 触发），因当日无行情、延迟对价格无影响；已把 12-18 早报 22:16 快照 3639.23 回填为收盘 "
            f"{XAU:.2f}；updateTime 固定 09:00）"
        ),
        "dataSources": [
            {"name": "新浪财经 伦敦金日K与外汇行情", "url": "https://finance.sina.com.cn"},
            {"name": "上海黄金交易所", "url": "https://www.sge.com.cn"},
            {"name": "中国外汇交易中心", "url": "https://www.chinamoney.org.cn"},
            {"name": "腾讯新闻（央视财经）", "url": "https://news.qq.com"},
            {"name": "汇通财经（网易号转载）", "url": "https://www.163.com"},
            {"name": "和讯网（汇通财经）", "url": "https://forex.hexun.com"},
            {"name": "金投网", "url": "https://www.cngold.org"},
            {"name": "21世纪经济报道", "url": "https://www.21jingji.com"},
        ],
    },
    "date": DATE,
    "weekday": "周日",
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
                f"估算：伦敦金×中间价÷31.1035（{XAU:.2f}×{RATE:.4f}÷31.1035＝{HERO:.1f}）。"
                f"12-18 早报快照 {X18_PREV_SNAP:.2f} 折算 {SNAP_HERO:.1f}，按收盘 {XAU:.2f} 回填为 {HERO:.1f}（差 "
                f"{BACKFILL_Y:.1f} 元/克），非今日新行情"
            ),
            "note": hero_note,
        },
        {
            "label": "上海金 AU9999",
            "value": f"{AU:.1f}",
            "unit": "¥/克",
            "change": round(AU_CHG, 2),
            "source": (
                f"上海黄金交易所：12-18 日盘 Au99.99 今开 798.99、最高 802.00、最低 791.48、15:30 收 {AU18_CLOSE:.2f}"
                f"（较 12-17 收盘 {AU17_CLOSE:.2f} 跌 4.65／{AU18_DAY:.2f}%；金投网按 15:50 最新价 792.50 记 -0.62%，"
                f"与 SGE 官方收盘差 0.32 元）；12-17 收 {AU17_CLOSE:.2f}。表中 {AU:.1f} 是 12-18 夜盘收盘读数（12-18 20:00 "
                f"开 {AU_OPEN:.2f}、最高 {AU_HIGH:.2f}、最低 {AU_LOW:.2f}、12-19 {AQ_TIME} 收 {AU:.2f}，夜盘归属 12-21 "
                f"周一），相对 12-18 日盘收盘 {AU18_CLOSE:.2f} 为 {AU_CHG:+.2f}%；黄金 T+D 夜盘收 {TD:.2f}（12-18 日盘收 "
                f"{TD_PREV:.2f}、12-17 收 {TD17_CLOSE:.2f}）。今天周日上金所休市、无新报价，沿用 12-19 {AQ_TIME} 夜盘"
                f"收盘。AU9999 {AU:.1f} 比按伦敦金周五收盘 {XAU:.2f} 折算的 {HERO:.1f} 高约 {AU_DISC:.1f} 元/克（折算外盘约 "
                f"{AU * 31.1035 / RATE:.1f} 美元，比 05:54 收盘高约 {AU_OVER_USD:.1f} 美元），是因为夜盘 02:30 就收了、之后"
                f"外盘又走低一截，不是内盘转强。"
            ),
        },
        {
            "label": "美元汇率",
            "value": f"{RATE:.2f}",
            "unit": "USD/CNY",
            "change": round(FX_CHG, 2),
            "source": (
                f"中国外汇交易中心 12-18 中间价 {RATE:.4f}（较 12-17 的 {FXP:.4f} 调升 27 个基点，人民币小幅走强）；"
                f"12-18 在岸即期夜盘收 {CNY_ON:.4f}（12-19 03:00）、离岸 {CNH:.4f}（12-19 05:59）。今天周日外汇交易中心"
                f"不发布新中间价，沿用 12-18 的 {RATE:.4f}；涨跌幅 {FX_CHG:+.2f}% 也是沿用 12-18 口径（{RATE:.4f}／"
                f"{FXP:.4f}-1）：人民币升值会压低以人民币计价的黄金折算价，方向上与金价相反，所以 hero 的 "
                f"{HERO_CHG:+.2f}% 比伦敦金本身的 {XAU_CHG:+.2f}% 多跌 {HERO_PP:.2f} 个百分点。"
            ),
        },
        {
            "label": "伦敦金 XAUUSD",
            "value": f"{XAU:.1f}",
            "unit": "$/盎司",
            "change": round(XAU_CHG, 2),
            "source": (
                f"新浪财经 hf_XAU 与伦敦金日 K：12-18 周五收 {XAU:.2f}（12-19 {XQ_TIME} 最后一笔），昨收 "
                f"{XAU_PREV:.2f}（12-17 收盘）、今开 {XAU_OPEN:.2f}、日内高 {XAU_HIGH:.2f}、低 {XAU_LOW:.2f}，跌 "
                f"{abs(XAU - XAU_PREV):.2f} 美元／{XAU_CHG:+.2f}%，振幅 {AMP:.2f}%。今天周日国际现货盘休市（12-19 "
                f"06:00 起停至 12-21 06:00 重开），沿用 12-18 纽约收盘、不造波动。盘中轨迹：亚市早盘冲高 {XAU_HIGH:.2f}，"
                f"欧盘转弱、22:16 一度跌到 {X18_PREV_SNAP:.2f}（12-18 早报当时的快照，按它算是 -1.50%），美盘最低 "
                f"{XAU_LOW:.2f}，随后密歇根消费者信心终值 56.4、1 年通胀预期 3.7%→3.5%、5 年 3.3%→3.2% 带来尾盘承接，"
                f"收回到 {XAU:.2f}，跌幅由 -1.50% 收窄到 {XAU_CHG:.2f}%。交叉源：央视财经/中新经纬报现货黄金 -0.98% "
                f"报 3657.45、金投网报 3657.33（-1.00%），与本接口收盘 {XAU:.2f} 差不足 0.7 美元，属快照时点差；COMEX "
                f"黄金期货主力（2 月合约）跌 1.59% 报 3675.10、本周累跌 1.83%。本周（12-14~12-18）累跌 {abs(WEEK_CHG):.2f}%"
                f"（{WEEK_USD:+.2f} 美元，对 12-11 收盘 3729.70），周线两连阴（12-18 早报按 22:16 快照算的 -2.43% 偏大，"
                f"已按收盘修正）。旁证：美元指数 106.292（+0.23%，周线八连涨）、10 年期美债 4.987%、2 年期 4.81%、"
                f"现货白银 42.88（-1.21%）、SPDR 黄金 ETF 持仓 1024.96 吨（12-18 持平）。"
            ),
        },
    ],
    "news": [
        {
            "tag": "美元与加息",
            "tagType": "fed",
            "title": "美元指数周线八连涨创 2023 年 7 月以来最长，1 月加息概率 83%-85%，金价周线两连阴",
            "explain": (
                "12-18 纽约联储主席威廉姆斯放鹰（称 AI 投资带来持续性需求冲击、利率需要略高一些）→ 美元指数收 "
                "106.292（+0.23%），连续第八周上涨、创 2023 年 7 月以来最长连涨，处在 2025 年 3 月以来高位，今年累涨 "
                "8.26% → CME 定价 1 月再加 25bp 概率约 83%-85%、3 月约 60%，10 年期美债收益率 4.987% 逼近 5% → "
                "无息黄金的持有机会成本被抬高，金价周五跌 0.99% 收 3658.02，本周 -1.92% 两连阴；尾盘靠密歇根通胀预期"
                "回落（1 年 3.7%→3.5%）才收窄跌幅。"
            ),
            "source": "腾讯新闻（央视财经）",
            "url": "https://news.qq.com/rain/a/20261219A0C1GK00",
        },
        {
            "tag": "周度调查",
            "tagType": "fed",
            "title": "Kitco 周度调查：13 位分析师仅 3 人看涨，机构目标分歧在 3200 还是 4100",
            "explain": (
                "Kitco 最新周度调查：13 位华尔街分析师仅 3 人（23%）看涨下周、4 人（31%）看跌、6 人（36%）看横盘；"
                "190 份散户投票看涨 38%、看跌 38%、观望 23% → 机构分歧极大：德国商业银行预计美联储 2027 年一季度结束"
                "加息、2027 年末目标 4100 美元；FxPro 警告若主要央行继续释放加息信号，金价可能跌到 3200-3300；StoneX "
                "认为可能先跌破 3453 低点洗盘再企稳 → 对普通投资者：方向未定前别重仓押单边，等 12-23 PCE 给答案。"
            ),
            "source": "汇通财经（网易号转载）",
            "url": "https://www.163.com/dy/article/LEGG4E7V0519ALI0.html",
        },
        {
            "tag": "地缘与油价",
            "tagType": "geo",
            "title": "中东油轮连遭袭的一周：油价创近两个月最大周涨，美油周涨 5.25%、布油周涨 6.18%",
            "explain": (
                "伊朗周四（12-17）袭击多艘油轮，重新引发对商业航运和能源供应安全的担忧 → 但中东出口保持韧性、叠加 2027 "
                "年供应过剩预期，油价未能单边冲高，全周仍强劲反弹：WTI 收 81.25 美元/桶（周五 -0.32%，周 +5.25%）、"
                "布伦特收 90.01 美元/桶（周五 +0.39%，周 +6.18%）→ 油价反弹→通胀预期难降→强化继续加息预期，按现在的"
                "定价链反而压制黄金（不是乱世买金）→ 同期美股继续反弹（标普周 +3.3%、纳指周 +5.5%），风险偏好也在"
                "分流避险资金。"
            ),
            "source": "和讯网（汇通财经）",
            "url": "https://forex.hexun.com/2026-12-19/225446836.html",
        },
        {
            "tag": "下周日历",
            "tagType": "data",
            "title": "下周三 21:30 美国 11 月 PCE 是圣诞前最后一刀，市场预期核心同比 3.3%",
            "explain": (
                "下周数据因圣诞假期缩短：12-22 美国 12 月谘商会消费者信心指数与里士满联储制造业指数 → 12-23 21:30 美国 "
                "11 月 PCE 与核心 PCE（市场预期同比 3.3%、与前值持平）＋三季度 GDP 终值＋耐用品订单＋新屋销售同发 → "
                "12-24 美股提前收市、12-25 圣诞休市，成交变薄、波动会被放大 → 三种剧本：核心 PCE 高于 3.3%→加息定价"
                "强化，先考验 3613、破则 3550；明显低于 3.3%→紧缩预期松动，才有机会收复 3700；接近预期→3613-3700 "
                "磨到元旦。"
            ),
            "source": "金投网",
            "url": "https://www.cngold.org/c/2026-12-20/c10954799.html",
        },
    ],
    "trend": {
        "short": (
            f"周日休市，周五收 {XAU:.2f} 跌 {abs(XAU_CHG):.2f}%、周线两连阴 {WEEK_CHG:.2f}%；3613-3628 两周两次被承接、"
            "3700 未收复，弱势震荡等 12-23 PCE 选方向"
        ),
        "shortVal": -1,
        "mid": "偏空：1 月加息概率 83%-85%、美元周线八连涨创 2023 年 7 月以来最长、10 年美债 4.987% 逼近 5%，实际利率压估值",
        "midVal": -1,
        "long": "偏多：利率已在限制性区间、2027 年加息空间有限，央行购金与高债务是慢变量，德商银行给 2027 年末目标 4100 美元",
        "longVal": 1,
        "action": "watch",
        "advice": advice,
    },
    "plan": {
        "buy": {
            "trigger": (
                f"现在 {XAU:.0f} 在 3613-3628 这道周内双底带上方，别追高也别急着抄：等回踩 {p_buy1} 且 1 小时不再创新低，"
                f"先拿三分之一仓位试——本周三低点 {WEEK_LOW:.2f}、周五低点 {XAU_LOW:.2f} 都在这条带上，两周两次被买回来；"
                f"若直接砸穿 3600，退到 {p_buy2} 等企稳再加，那是 12-02 低点 3576 一带。只有站回 3700 美元（约 798 元/克）"
                f"上方，反弹才谈得上升级，否则别追。"
            ),
            "price": "3613-3628 美元/盎司 先试；3570-3585 美元/盎司 加仓",
            "reason": "1 月加息概率 83%-85%、美元八连涨、10 年美债 4.987% 还压着，3700 没收复前反弹都是反抽，等前低带不破再买，成本低一档。",
        },
        "sell": {
            "trigger": (
                f"手上还有的，别等深跌：反抽到 {p_sell1} 先减一半——3700 是整数关、3712 是周五反抽高点；若还能冲到 "
                f"{p_sell2}——{WEEK_HIGH:.2f} 是本周高点（汇通口径 3747.34）——再减一档；如果连反抽都没有、直接跌破 "
                f"{p_stop} 并收在下方，说明 3613 双底也守不住，别扛了，止损离场下看 3550 一带。"
            ),
            "price": "3700-3712 美元/盎司 减仓；3740-3747 美元/盎司 止盈；跌破 3595-3600 美元/盎司 止损",
            "reason": "全球央行同步收紧、美元八连涨还没拐头，12-23 PCE 是下一刀，鹰派没松口前反抽就是减仓窗口。",
        },
        "note": (
            f"价位按 12-18 中间价 {RATE:.4f} 折算（积存金口径同此，实际以银行挂牌为准）。今天是周日，伦敦金、AU9999、"
            "中间价全部沿用周五收盘口径、没有新报价；下次开盘：12-21 周一 06:00 国际现货盘、09:00 上金所；12-22 美国 "
            "12 月消费者信心，12-23 21:30 美国 11 月 PCE＋三季度 GDP 终值，12-24 提前收市、12-25 圣诞休市。假期流动性"
            "薄、跳空风险大，别重仓过夜。以上仅供参考，不构成投资建议。"
        ),
    },
    "teach": {
        "title": "美联储最看重的通胀指标不是 CPI，而是 PCE——差在哪？",
        "body": (
            "<ol><li>PCE（个人消费支出物价指数）统计的是「所有人实际花出去的钱」，包含企业替员工付的医保、农村居民与 "
            "Medicare/Medicaid 的医疗开销、进口商品，权重按每季度实际消费结构更新；CPI 只盯城市居民的固定篮子，房租"
            "权重高、篮子更新慢，所以两者走势长期接近、但水平常有零点几个百分点的差距。</li>"
            "<li>美联储的官方目标是 PCE 同比回到 2%，不是 CPI；核心 PCE 剔除食品和能源，更能看清底层通胀趋势。下周三 "
            "12-23 21:30 公布的就是 11 月核心 PCE，市场预期同比 3.3%、与前值持平。</li>"
            "<li>对金价的意义：核心 PCE 高于 3.3% → 1 月加息概率（现在 83%-85%）还会往上走，美元和美债收益率再涨，"
            "金价先考验 3613；明显低于 3.3% → 紧缩预期松动，才有机会收复 3700；所以周三数据前别重仓押方向。</li></ol>"
        ),
        "source": "金投网 12-20、腾讯新闻（央视财经）12-19、和讯网（汇通财经）12-19",
    },
    "knowledge": [
        {
            "cat": "口径",
            "title": "周日三处「沿用」＋一处回填：昨天 784.6 不是今天涨到 788.7 的理由",
            "summary": "今天伦敦金、AU9999、中间价全停，价格沿用周五收盘；12-18 早报的 784.6 是 22:16 盘中快照，按收盘回填是 788.7，差 4.1 元/克是快照与收盘的差，不是今天涨了 0.52%。",
            "detail": (
                f"①伦敦金：12-19 06:00 起休市到 12-21 06:00 重开，沿用 12-18 纽约收盘 {XAU:.2f}（{XAU_CHG:.2f}%）；②AU9999："
                f"上金所周末全停，表中 {AU:.1f} 是 12-18 夜盘 12-19 {AQ_TIME} 收盘读数（夜盘归属 12-21 周一），相对 12-18 日盘"
                f"收盘 {AU18_CLOSE:.2f} 为 {AU_CHG:+.2f}%，日盘官方涨跌幅仍是 {AU18_DAY:.2f}%；③中间价：外汇交易中心周末不发布，"
                f"沿用 12-18 的 {RATE:.4f}（当日对 {FXP:.4f} 调升 27 基点、{FX_CHG:+.2f}%）。回填：12-18 早报因延迟到 22:08 才"
                f"触发，用了 22:16 快照 {X18_PREV_SNAP:.2f} 折算 {HERO18_SNAP:.1f}（-1.54%）；当天美盘最低 {XAU_LOW:.2f} 后尾盘"
                f"拉回，实际收 {XAU:.2f}，回填后 hero 为 {HERO:.1f}（{HERO_CHG:.2f}%），图表 12-18 点也从 {X18_PREV_SNAP:.2f} "
                f"改为 {XAU:.2f}。所以拿昨天 {HERO18_SNAP:.1f} 和今天 {HERO:.1f} 相减得到的 +{BACKFILL_PCT:.2f}% 是修正，不是行情。"
            ),
            "source": "新浪财经 hf_XAU 与伦敦金日 K、上海黄金交易所 Dailyhq 与夜盘分时、中国外汇交易中心",
        },
        {
            "cat": "概念",
            "title": "金店首饰 1110 元/克，为什么比积存金 788.7 贵 300 多？",
            "summary": "金饰价 = 原料金价 + 加工工费 + 品牌与门店成本 + 税费，且调价有滞后；回收时只按原料金价再扣手续费，差价收不回来。",
            "detail": (
                "12-19 国内金饰继续下调：周生生 1110 元/克（-9）、周大福 1111（-5）、老凤祥 1106（-9），较年内高点跌近 600 "
                f"元/克。同期上金所 Au99.99 日盘收 {AU18_CLOSE:.2f} 元/克、本站估算的积存金 {HERO:.1f} 元/克——金饰挂牌价比原料金价"
                f"高出约 {1110 - AU18_CLOSE:.0f}-{1110 - HERO:.0f} 元/克。差在哪：①原料成本（约 789-793 元/克）；②加工工费，"
                "按款式与工艺另计；③品牌溢价与门店租金、人工、广告成本；④增值税、消费税与设计溢价；⑤调价有滞后，金店通常"
                "跟的是前一日或当日早盘金价，跌价时慢半拍。所以买金饰是消费和佩戴，想保值要看投资金条或积存金；金饰回收"
                "只按当日原料金价再扣手续费，买入时那 300 多元的工费与品牌溢价当天就收不回来。"
            ),
            "source": "腾讯新闻（央视财经/中新经纬）12-19、上海黄金交易所 12-18、新浪财经 12-19",
        },
        {
            "cat": "交易",
            "title": "圣诞周只有三个半交易日：流动性变薄时，为什么价位更容易被「插针」",
            "summary": "12-24 提前收市、12-25 休市，12-23 PCE 又是圣诞前最后一个重磅数据，成交薄加上止损单集中，假突破和瞬间跳空会变多。",
            "detail": (
                "下周日程：12-21 周一正常开盘；12-22 美国 12 月谘商会消费者信心指数、里士满联储制造业指数；12-23 21:30 美国 "
                "11 月 PCE 与核心 PCE＋三季度 GDP 终值＋耐用品订单＋新屋销售；12-24 美股提前收市（黄金交易时段缩短）；12-25 "
                "圣诞休市。为什么假期要格外小心：①做市商与算法盘减少，同样一笔卖单对价格的冲击比平时大，几美元的假突破很"
                "常见；②止损单常挂在 3613、3600 这类整数关与前低附近，价格瞬时扫过触发止损后又收回，就是「插针」；③周三 "
                "21:30 数据公布瞬间点差会放大。应对：仓位降到平时一半以下、数据公布前别追市价单、止损放在整数关外一点而不是"
                "正卡在 3600，宁可错过也不要在薄盘里被扫出场。"
            ),
            "source": "金投网 12-20、和讯网（汇通财经）12-19",
        },
    ],
    "chart": {
        "labels": labels,
        "values": values,
        "events": events,
        "source": (
            "伦敦金 XAUUSD 日线收盘（新浪财经 hf_XAU 日 K 与实时报价为主，媒体口径交叉校验）。12-12、12-13 周末休市沿用 "
            "12-11 尾盘 3729.70；12-15 早报盘中快照 3693.99 已按纽约收盘回填为 3703.32；12-16（3658.00）、12-17（3694.65）"
            f"两期早报缺跑，按官方收盘补录；12-18 早报 22:16 快照 {X18_PREV_SNAP:.2f} 已按纽约收盘回填为 {XAU:.2f}（差 "
            f"{SNAP_DIFF_USD:.2f} 美元≈{BACKFILL_Y:.1f} 元/克）；12-19、12-20 周末休市沿用 12-18 收盘 {XAU:.2f}。跨 2 个"
            "自然日（周末休市）滚动：丢 11-19/11-20，补 12-19/12-20，events 索引 -2。"
        ),
    },
}

raw = json.dumps(brief, ensure_ascii=False, indent=2)
assert "%%" not in raw, "产物含双百分号"
assert "\ufffd" not in raw
assert "`" not in raw
assert "**" not in raw

OUT = os.path.join(BASE, "daily", "2026-12-20.json")
assert not os.path.exists(OUT), "daily 文件已存在，幂等中止"
open(OUT, "w", encoding="utf-8", newline="\n").write(raw + "\n")
print("written", OUT)
print("chars", len(raw))
print("advice", len(advice))
print("NOW", NOW, "| HERO", round(HERO, 2), "| HERO_CHG", round(HERO_CHG, 3), "| XAU", XAU, "| XAU_CHG", round(XAU_CHG, 3))
print("AU_CHG", round(AU_CHG, 3), "| WEEK", round(WEEK_CHG, 3), "| AMP", round(AMP, 3), "| CNH_DISC", round(CNH_DISC, 2), "| ON_DISC", round(ON_DISC, 2))
