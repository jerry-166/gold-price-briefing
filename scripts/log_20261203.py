# -*- coding: utf-8 -*-
"""写入 12-03 早报运行日志与 logs/manifest.json（纯 f-string）。"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-03"
d = json.load(open(os.path.join(BASE, "daily", DATE + ".json"), encoding="utf-8"))
html = open(
    os.path.join(BASE, ".workbuddy", "outbox", "mail-2026-12-03-morning_briefing.html"),
    encoding="utf-8",
).read()

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "12-03 早报：数据、JSON、manifest、Git 推送四项完成，伦敦金反弹至 3671.52（+0.30%）、"
        "Au9999 补涨至 786.20（+1.60%）、中间价 6.7052 调升 27 点；邮件双通道同时失效"
        "（qq-mail 请求连接 skipped、agent-mail not_bound），底稿已落 outbox 待人工补发；"
        "延迟约 176 分钟（11:56 生成，标称 09:00）。"
    ),
    "timestamp": "11:56 CST",
    "steps": [
        {
            "num": 1,
            "name": "获取数据",
            "status": "success",
            "duration_ms": 138000,
            "result": (
                "伦敦金 3671.52（+0.30%，昨收 3660.58、今开 3662.25、高 3678.60、低 3637.66）；"
                "Au9999 786.20（+1.60%，基准 773.80、开 779.00、高 788.16、低 776.02）；"
                "黄金 T+D 786.10（+1.66%）；中间价 6.7052（调升 27 基点，中国经济网＋新华网＋"
                "中新经纬＋中宏网四源一致）；离岸即期 6.6635；COMEX 主力连续 3694.7（+0.41%）、"
                "近月 12 月合约结算 3651.90（+1.43%）、白银 44.74（+3.39%）；WTI 1 月 86.99（+0.67%）、"
                "布伦特 2 月 95.33（+0.57%）；DXY 104.84（盘中 104.90，20 个月新高）、10Y 5.076%"
                "（+2.2bp）、2Y 4.864%（+3.11bp）；金饰 周大福 1095（+18）／老凤祥 1093／周生生 1093。"
                "新闻 7 条均带原文 url。"
            ),
            "source": (
                "新浪实时接口 hf_XAU/gds_AU9999/gds_AUTD ＋ 东方财富 push2（COMEX GC00Y）"
                "＋ WebSearch 交叉验证（中国经济网、同花顺财经、汇通网、陆家嘴财经早餐、"
                "华尔街见闻早餐、东方财富/中新经纬）；neodata-financial-search 未调用"
                "（query.py 硬依赖 requests、本机 pip 索引不可用，见 BUG-033），不假装调用"
            ),
        },
        {
            "num": 2,
            "name": "生成早报JSON",
            "status": "success",
            "duration_ms": 205000,
            "result": (
                "已写入 daily/2026-12-03.json（33 541 字符，check_briefing.py 0 error、"
                "pairs 9、advice 190 字）；图表丢 11-03 补 12-03、events 整体 −1、"
                "12-02 点由快照 3580.71 回填真实收盘 3660.6"
            ),
        },
        {
            "num": 3,
            "name": "更新manifest",
            "status": "success",
            "duration_ms": 4000,
            "result": "已追加记录到 manifest.json 头部（2026-12-03 周四），briefings 共 101 条",
        },
        {
            "num": 4,
            "name": "Git推送",
            "status": "success",
            "duration_ms": 22000,
            "result": (
                "commit 867c19a（每日早报 2026-12-03）已推送；git ls-remote 返回同哈希"
                "（走 443 备用 SSH 通道）"
            ),
        },
        {
            "num": 5,
            "name": "发送邮件",
            "status": "failed",
            "duration_ms": 40000,
            "result": (
                "未送达。qq-mail 连接器状态 unavailable，ToolSearch 精确名检索回落 agent-mail；"
                "workbuddy_request_mcp_connection 请求 qq-mail 返回 skipped（无人值守无人确认）；"
                "agent-mail SendMessage 返回 not_bound（Agent 邮箱未开通）→ 双通道同时失效。"
                "底稿已落 .workbuddy/outbox/mail-2026-12-03-morning_briefing.html"
                "（12 556 字符／67 行／maxline 528）待人工补发。"
            ),
            "outputs": [
                {"label": "邮件内容", "body": html}
            ],
        },
    ],
    "summary_stats": {
        "total_steps": 5,
        "success_steps": 4,
        "failed_steps": 1,
        "total_duration_ms": 409000,
        "email_sent": False,
        "git_pushed": True,
    },
    "notes": [
        (
            "触发时刻 11:50:45（会话首个 date 实测），生成完成 11:56:35，标称 09:00 → "
            "延迟约 176 分钟（BUG-003）。交易日且单向急涨：今晨低 3637.66、高 3678.60，"
            "两段都在延迟窗口内，09:00 时约 3662 → 危害 2 档；<360 分钟，按 BUG-003 建议 ⑬ "
            "不标「延迟交付」，但邮件头部如实写「生成于 11:55 CST（延迟约 175 分钟）」。"
        ),
        (
            "「昨晨快照 vs 真实收盘」第 9 次修法：12-02 早报 hero 772.2 用的是 09:20 快照 "
            "3580.71，真实收盘 3660.58（+1.50%）→ 折算应为 789.5，虚低 17.3 元/克；"
            "chart 12-02 点已回填 3660.6、event 28 追加回填注，prices[0].source 与 "
            "chart.source 各写一句修正说明。若不修正，读者拿两期数字相减会得出「今日涨 2.5%」"
            "的错误结论（真实 +0.26%）。"
        ),
        (
            "新发现并修正一处折算笔误：event 正文初稿写「差 79.87 美元≈21.5 元/克」，"
            "按 79.87×6.7079÷31.1035 实为 17.2 元/克；check_briefing.py 不校验这类"
            "「美元差≈人民币差」表述，靠人工复算拦下 → 已记 BUG-039。"
        ),
        (
            "自建断言抓出取整误差：HERO_CHG 初版用已四舍五入的 791.5／789.5 算得 0.25%，"
            "用未取整乘积算为 0.26%（与 XAU +0.30%、汇率 −0.04% 自洽）→ 已改为"
            "「(XAU*RATE - XAU_PREV*FXP) / (XAU_PREV*FXP)」口径，并入 BUG-039。"
        ),
        (
            "图表常规日更：丢 1（11-03）补 1（12-03），labels 11-04…12-03 共 30 点，"
            "events 索引整体 −1 后新增 1 条（逐条校验 labels[ev.index]==ev.date）。"
        ),
        (
            "邮件双通道全挂（BUG-006 第 9 次复发形态）：connector-status 已明示 qq-mail "
            "unavailable；ToolSearch 精确名检索 2 个工具全回落 agent-mail；"
            "request_mcp_connection 返回 skipped；agent-mail 报 not_bound（首次明确为"
            "「Agent 邮箱未开通」而非 OAuth 过期）。→ email_sent false、status partial，"
            "不写「已发送」。"
        ),
        (
            "口径自查：本期写明「AU9999 涨 1.60% 而外盘只涨 0.30%」的原因——AU9999 基准是 "
            "12-02 日盘 15:30 收盘（773.80，对应外盘约 3588），昨夜 ADP 后那波 84 美元全归今日；"
            "并给出折溢价对照（按即期 6.6635 折算外盘约 786.4，与 AU9999 786.20 基本持平，"
            "折价消失），避免读者误判「国内买盘强」。"
        ),
        (
            "邮件 HTML：12 556 字符／67 行／maxline 528（未触发折行），width 属性 3 处、"
            "字面双百分号 0 处、CSS width:100% 0 处；上涨用 ▲ 红色、汇率下跌用 ▼ 绿色（中式配色）。"
        ),
        (
            "返工三处：① build 脚本第 247 行行尾闭合引号丢失致 SyntaxError（Write 落盘时被吞），"
            "用 Edit 补回；② advice 237→207→190 字（超 200 两轮）；③ 折算值 21.5→17.2。"
            "其余环节一次通过。"
        ),
    ],
    "buglog_verification": {},
}

out = os.path.join(BASE, "logs", DATE + "-morning_briefing.json")
open(out, "w", encoding="utf-8", newline="\n").write(
    json.dumps(log, ensure_ascii=False, indent=2) + "\n"
)
print("log written", out)

lp = os.path.join(BASE, "logs", "manifest.json")
m = json.load(open(lp, encoding="utf-8"))
rec = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "12-03 早报：伦敦金反弹至 3671.52（+0.30%）、Au9999 补涨 786.20（+1.60%）、"
        "中间价 6.7052 调升 27 点，数据/JSON/manifest/推送四项完成；"
        "邮件双通道失效（qq-mail skipped ＋ agent-mail not_bound），底稿落 outbox 待人工补发。"
    ),
}
if m["logs"] and m["logs"][0].get("date") == DATE and m["logs"][0].get("type") == "morning_briefing":
    print("manifest already has today morning record")
else:
    m["logs"].insert(0, rec)
    open(lp, "w", encoding="utf-8", newline="\n").write(
        json.dumps(m, ensure_ascii=False, indent=2) + "\n"
    )
    print("logs manifest updated, total", len(m["logs"]))
