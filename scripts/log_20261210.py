# -*- coding: utf-8 -*-
"""写入 12-10 早报运行日志 + 追加 logs/manifest.json 头部（全部 f-string，禁用 % 格式化）。"""
import json, os, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-10"
NOW = subprocess.check_output(["date", "+%Y-%m-%d %H:%M:%S"]).decode().strip()

d = json.load(open(os.path.join(BASE, "daily", DATE + ".json"), encoding="utf-8"))
mail_path = os.path.join(BASE, ".workbuddy", "outbox", "mail-" + DATE + "-morning_briefing.html")
mail_body = open(mail_path, encoding="utf-8").read()

steps = [
    {
        "num": 1,
        "name": "获取数据",
        "status": "success",
        "duration_ms": 133000,
        "result": (
            "伦敦金 hf_XAU 3759.68（昨收 3832.58，-1.90%）；AU9999 808.10（昨收 807.40，+0.09%）；"
            "黄金 T+D 807.36；中间价 6.7053（调升 28bp，取自中国经济网/中国证券网双源）；"
            "离岸即期 6.6723；COMEX 2 月期金 12-09 收 3858.8（+1.62%）。"
            "新闻 4 条全部带原始 url（每经、腾讯、金投网、中国金融信息网），核心事件为 12-10 凌晨美联储全票加息 25bp 至 4.00%-4.25%、"
            "点阵图 2027 年末中值 4.1%→4.6%。另补齐 12-07 收 3780.90、12-08 收 3758.78、12-09 收 3832.58 三个缺口点。"
        ),
        "source": (
            "新浪财经实时行情接口 + WebSearch 交叉验证；未调用 neodata-financial-search——"
            "该 skill 的 query.py 硬依赖 requests，本机未装且 pip 索引不可用（BUG-033 未修复），此处不假装调用"
        ),
    },
    {
        "num": 2,
        "name": "生成早报JSON",
        "status": "success",
        "duration_ms": 120000,
        "result": (
            "已写入 daily/2026-12-10.json（54.5 KB）。check_briefing.py 零错误，advice 195 字、配对价位 6 处、"
            "图表 30 点（丢 11-07~11-10 补 12-07~12-10，events 整体 -4）"
        ),
    },
    {
        "num": 3,
        "name": "更新manifest",
        "status": "success",
        "duration_ms": 20000,
        "result": "已追加 2026-12-10 记录到 manifest.json 头部，briefings 由 103 条增至 104 条",
    },
    {
        "num": 4,
        "name": "Git推送",
        "status": "success",
        "duration_ms": 30000,
        "result": (
            "commit 6784cc4，走 443 备用通道推送到 jerry-166/gold-price-briefing master；"
            "ls-remote 与 rev-parse 均为 6784cc47，一致"
        ),
    },
    {
        "num": 5,
        "name": "发送邮件",
        "status": "failed",
        "duration_ms": 46000,
        "result": (
            "未送达。connector-status 显示 qq-mail unavailable，精确名 ToolSearch 回落 agent-mail 命名空间，"
            "mcp__agent-mail__GetMe 一次调用即返回 not_bound（Agent 邮箱尚未开通）；"
            "agent-mail 的 not_bound 是服务未开通、不是凭证过期，继续重试无意义。"
            "HTML 底稿已落 .workbuddy/outbox/mail-2026-12-10-morning_briefing.html（9 624 字符/61 行/maxline 468）待人工补发"
        ),
        "outputs": [{"label": "邮件内容", "body": mail_body}],
    },
]

log = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "12-10 早报（延迟约 72 分钟触发）：伦敦金 3759.7（-1.90%）、积存金估算 810.5 元/克（-1.94%）、"
        "AU9999 808.1（+0.09%）、中间价 6.7053。加息落地后 V 反转的涨幅今晨被全数吐回。"
        "JSON/manifest/git 全部成功，邮件双通道均不可用（email_sent=false），底稿已落 outbox 待人工补发。"
        "另记录：12-07 至 12-09 连续三个交易日三期早报缺跑，本期已补记这三点收盘价。"
    ),
    "timestamp": NOW + " CST",
    "steps": steps,
    "summary_stats": {
        "total_steps": 5,
        "success_steps": 4,
        "failed_steps": 1,
        "total_duration_ms": sum(s["duration_ms"] for s in steps),
        "email_sent": False,
        "git_pushed": True,
    },
}

out = os.path.join(BASE, "logs", DATE + "-morning_briefing.json")
raw = json.dumps(log, ensure_ascii=False, indent=2)
assert raw.count("%%") == 0, "产物出现双百分号 BUG-026"
open(out, "w", encoding="utf-8").write(raw)

mp = os.path.join(BASE, "logs", "manifest.json")
lm = json.load(open(mp, encoding="utf-8"))
entry = {
    "date": DATE,
    "type": "morning_briefing",
    "status": "partial",
    "summary": (
        "12-10 早报（延迟约 72 分钟）：加息落地后 V 反转的涨幅今晨全吐回，伦敦金 3759.7（-1.90%）、"
        "积存金 810.5（-1.94%）、AU9999 808.1、中间价 6.7053；JSON/manifest/git 成功，邮件双通道均挂，底稿待补发。"
        "12-07~12-09 三期连续缺跑已记录。"
    ),
}
if not (lm["logs"] and lm["logs"][0]["date"] == DATE and lm["logs"][0]["type"] == "morning_briefing"):
    lm["logs"].insert(0, entry)
raw2 = json.dumps(lm, ensure_ascii=False, indent=2)
assert raw2.count("%%") == 0
open(mp, "w", encoding="utf-8").write(raw2)

print("written", out)
print("logcount", len(lm["logs"]), "| total_ms", log["summary_stats"]["total_duration_ms"])
print("outbox chars", len(mail_body))
