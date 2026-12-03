# -*- coding: utf-8 -*-
"""写入 12-02 早报运行日志 + logs/manifest 头部追加。"""
import io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")

DATE = "2026-12-02"
mail_html = io.open(".workbuddy/outbox/mail-2026-12-02-morning_briefing.html", encoding="utf-8").read()

steps = [
    {
        "num": 1,
        "name": "获取数据",
        "status": "success",
        "duration_ms": 91000,
        "result": (
            "伦敦金 3580.71（−0.71%，昨收 3606.41、今开 3609.39、高 3610.46、低 3576.00）；"
            "Au9999 768.50（−1.47%，基准 779.99、今开 784.00、高 787.70、低 767.01）；黄金 T+D 767.76；"
            "中间价 6.7079（调贬 10 基点，金十数据＋陆家嘴早餐双源一致）；在岸即期夜盘 6.6632；"
            "COMEX 12 月期金 3600.40（−1.03%）、白银 43.04；WTI 1 月 86.41（+4.87%）、布伦特 2 月 94.79（+4.81%）；"
            "DXY 104.719（+0.32%）、10Y 5.0541%（+10.06bp）、2Y 4.8347%（+7.71bp）。新闻 7 条均带原文 url。"
        ),
        "source": (
            "新浪实时接口 hf_XAU/gds_AU9999/gds_AUTD ＋ WebSearch 交叉验证（金十数据、腾讯新闻/FX168、"
            "陆家嘴财经早餐、华尔街见闻早餐、金价查询网、中金在线）；"
            "neodata-financial-search 未调用（query.py 硬依赖 requests，本机 pip 索引不可用，见 BUG-033），不假装调用"
        ),
    },
    {
        "num": 2,
        "name": "生成早报JSON",
        "status": "success",
        "duration_ms": 290000,
        "result": "已写入 daily/2026-12-02.json（check_briefing.py 0 error、pairs 9、advice 194 字）",
    },
    {
        "num": 3,
        "name": "更新manifest",
        "status": "success",
        "duration_ms": 8000,
        "result": "已追加记录到 manifest.json 头部（2026-12-02 周三），briefings 共 100 条",
    },
    {
        "num": 4,
        "name": "Git推送",
        "status": "success",
        "duration_ms": 25000,
        "result": (
            "commit 0f8081e（每日早报 2026-12-02）＋ 0b35f35（修正生成时间与加息口径表述）均已推送；"
            "git ls-remote 与 rev-parse 一致（走 443 备用 SSH 通道）"
        ),
    },
    {
        "num": 5,
        "name": "发送邮件",
        "status": "success",
        "duration_ms": 105000,
        "result": "已发送至 2132049351@qq.com，sent 回读 created_at 2026-12-02T01:26:50Z（09:26:50 CST）",
        "outputs": [{"label": "邮件内容", "body": mail_html}],
    },
]

total = sum(s["duration_ms"] for s in steps)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "success",
    "summary": (
        "12-02 早报全流程成功：伦敦金失守 3600 至 3580.71（−0.71%）、Au9999 补跌至 768.50（−1.47%）、"
        "中间价 6.7079 贬 10 点，邮件与推送均完成；延迟约 25 分钟（09:25 生成，标称 09:00）。"
    ),
    "timestamp": "09:25 CST",
    "steps": steps,
    "summary_stats": {
        "total_steps": 5,
        "success_steps": 5,
        "failed_steps": 0,
        "total_duration_ms": total,
        "email_sent": True,
        "git_pushed": True,
    },
    "notes": [
        "触发时刻 09:21（会话内首次 date 实测 09:21:09），生成完成 09:25，标称 09:00 → 延迟约 25 分钟；"
        "近 8 期最低延迟（前值 112 分钟），<360 分钟，按 BUG-003 建议 ⑬ 不标延迟交付。",
        "11-28（周六）、11-29（周日）为周末不计；11-30（周一）仍为 1 个交易日零产出，"
        "12-01、12-02 连续两期正常 → 连续零产出交易日数归 0，未达 BUG-012 复合判据。",
        "图表常规日更：丢 1（11-02）补 1（12-02），labels 11-03…12-02，events 索引整体 −1 后新增 1 条。",
        "「昨晨快照 vs 真实收盘」第 8 次修法：12-01 早报 hero 780.3 用的是 10:49 快照 3618.79，"
        "真实收盘 3606.41 → 折算应为 777.7，虚高 2.7 元/克；chart 12-01 点已回填 3606.41，"
        "hero note 与 prices/source、chart/source 各写一句修正说明。",
        "口径自查发现并修正一处自伤：teach 初稿写「加息概率从 88% 打到 90.9%」，"
        "而 12-01 早报的 98.9% 与今日 FX168 的 90.9% 来自不同报价口径（前者含 50bp），不可直接对比；"
        "已改为「12 月加息做成 100% 定价（25bp 90.9% + 50bp 9.1%）」，避免与昨日自家数字打架。",
        "本机 754-759 误写：3500 美元按 6.7079 折算实为 754.8 元/克，"
        "check 的配对复算（容差 0.6）拦下，已改 755-759；Bash 侧 sed 仅替换数字串、无换行风险，但后续补丁仍优先用 Edit。",
        "邮件 HTML：10718 字符／63 行／maxline 469（未触发折行），width 属性 3 处、字面双百分号 0 处、CSS width:100% 0 处。",
        "qq-mail 一次命中（ToolSearch 精确名）、skip_confirmation 直发 queued:true，BUG-006 记「正常」；"
        "单日成功不构成修复证据。",
    ],
    "buglog_verification": {},
}

OUT = f"logs/{DATE}-morning_briefing.json"
os.makedirs("logs", exist_ok=True)
io.open(OUT, "w", encoding="utf-8", newline="\n").write(
    json.dumps(log, ensure_ascii=False, indent=2) + "\n"
)

mp = "logs/manifest.json"
m = json.load(io.open(mp, encoding="utf-8"))
if not (m["logs"] and m["logs"][0].get("date") == DATE and m["logs"][0].get("type") == "morning_briefing"):
    m["logs"].insert(0, {
        "date": DATE,
        "type": "morning_briefing",
        "status": "success",
        "summary": log["summary"],
    })
io.open(mp, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")

raw = io.open(OUT, encoding="utf-8").read()
assert raw.count("%%") == 0
assert "\ufffd" not in raw
print("written", OUT, "| total_ms", total, "| logs head", m["logs"][0]["date"], m["logs"][0]["type"])
