# -*- coding: utf-8 -*-
"""写入 12-01 早报运行日志 + logs/manifest 头部追加。"""
import io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")

DATE = "2026-12-01"
D = json.load(io.open("daily/2026-12-01.json", encoding="utf-8"))

mail_html = io.open(".workbuddy/outbox/mail-2026-12-01-morning_briefing.html", encoding="utf-8").read()

steps = [
    {
        "num": 1,
        "name": "获取数据",
        "status": "success",
        "duration_ms": 212000,
        "result": (
            "伦敦金 3618.79（−0.22%，昨收 3626.59、今开 3628.57、高 3635.79、低 3587.44）；Au9999 774.50（−1.33%，"
            "基准 784.93、高 786.00、低 768.20）；黄金 T+D 774.43（−1.27%）；中间价 6.7069（调升 11bp，"
            "与央行 11-30 公告 6.7080 衔接、chinamoney 与四家媒体交叉一致）；在岸即期 6.6525；"
            "COMEX 3681.1、白银 43.55、WTI 83.00（昨收 82.40）、布伦特 91.20（昨收 90.44）；"
            "DXY 104.43、10Y 4.94%、TIPS 2.79%、BEI 2.15%。新闻 7 条均带原文 url。"
        ),
        "source": (
            "新浪实时接口 hf_XAU/gds_AU9999/gds_AUTD/hf_SI/hf_CL/hf_OIL ＋ chinamoney ccpr.json ＋ WebSearch 交叉验证；"
            "neodata-financial-search 未调用（query.py 硬依赖 requests，本机 pip 索引不可用，见 BUG-033），不假装调用"
        ),
    },
    {
        "num": 2,
        "name": "生成早报JSON",
        "status": "success",
        "duration_ms": 158000,
        "result": "已写入 daily/2026-12-01.json（check_briefing.py 0 error、pairs 12、advice 195 字）",
    },
    {
        "num": 3,
        "name": "更新manifest",
        "status": "success",
        "duration_ms": 4200,
        "result": "已追加记录到 manifest.json 头部（2026-12-01 周二）",
    },
    {
        "num": 4,
        "name": "Git推送",
        "status": "success",
        "duration_ms": 16400,
        "result": "commit 054ac27 已推送，git ls-remote 与 rev-parse 一致（走 443 备用 SSH 通道）",
    },
    {
        "num": 5,
        "name": "发送邮件",
        "status": "success",
        "duration_ms": 226000,
        "result": "已发送至 2132049351@qq.com，sent 回读 created_at 2026-12-01T02:55:25Z（10:55:25 CST）",
        "outputs": [{"label": "邮件内容", "body": mail_html}],
    },
]

total = sum(s["duration_ms"] for s in steps)

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "success",
    "summary": (
        "12-01 早报全流程成功：伦敦金 3618.79（−0.22%）、Au9999 补跌至 774.50（−1.33%）、中间价 6.7069，"
        "邮件与推送均完成；延迟约 112 分钟（10:52 触发，标称 09:00）。"
    ),
    "timestamp": "10:52 CST",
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
        "触发时刻 10:49（会话内首次 date 实测 10:49:32），标称 09:00 → 延迟约 109-112 分钟；<360 分钟，按 BUG-003 建议 ⑬ 不标延迟交付，但邮件头写真实生成时点。",
        "11-28（周六）、11-29（周日）、11-30（周一）三日无 daily 文件、无 logs 记录：前两日为周末不计入连续零产出交易日，11-30 为 1 个交易日零产出，未达 BUG-012 复合判据（连续 ≥5 个正常交易日零产出）→ 不升级，如实留痕。",
        "图表跨 4 日平移：labels 由 10-29…11-27 改为 11-02…12-01（丢 10-29/10-30/10-31/11-01、补 11-28/11-29/11-30/12-01），events 索引整体 −4 后新增 4 条。",
        "「昨晨快照 vs 真实收盘」第 7 次：11-27 早报 hero 781.7 是 10:41 快照（3624.99），真实收盘 3653.5 → 折算 787.9，差 6.2 元/克；chart 11-27 点回填 3653.5、event 25 追加回填注。",
        "新增 BUG-038（fixed）：繁体字门禁表误收「简繁同形字」（跌），首次运行即报假阳性 → 表内剔除同形字并补入 國/幣/匯/調 等真繁体字。",
        "邮件 HTML：11361 字符／63 行／maxline 711，width 属性 3 处、字面双百分号 0 处、CSS width:100% 0 处。",
    ],
    "buglog_verification": {},
}

OUT = f"logs/{DATE}-morning_briefing.json"
io.open(OUT, "w", encoding="utf-8", newline="\n").write(
    json.dumps(log, ensure_ascii=False, indent=2) + "\n"
)

# logs/manifest.json 头部追加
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
print("written", OUT, "| total_ms", total, "| manifest head", m["logs"][0]["date"], m["logs"][0]["type"])
