# -*- coding: utf-8 -*-
"""2026-12-04 早报期 buglog 追加。"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUGS = os.path.join(BASE, ".buglog", "bugs")


def append(fn, text):
    p = os.path.join(BUGS, fn)
    s = open(p, encoding="utf-8").read()
    if "## 2026-12-04（周五）" in s:
        print("skip (idempotent)", fn)
        return 0
    s = s.rstrip("\n") + "\n\n" + text.strip("\n") + "\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    return len(s.encode("utf-8"))


t003 = """
## 2026-12-04（周五）

- 触发 **11:06:05**（会话首条 `current_time` 实测），标称 09:00 → **延迟约 132 分钟**；
  邮件实际投递 11:12:10（sent 回读 `created_at` = `2026-12-04T03:12:10Z`）。
- 危害分级：**交易日，且是双向行情日**。09:00 之后隔夜高点 3754.16、日内低点 3694.15
  都在延迟窗口内，振幅 60.01 美元／1.61%，读者拿到早报时两个极值点都已过去 →
  **危害 2 档**。`<360` 分钟，按建议 ⑬ 顶部不标「延迟交付」，邮件头部写真实生成时点。
- 序列：12-01 延迟 112、12-02 延迟 25、12-03 延迟 176、12-04 延迟 132 →
  132 排进观察期第 5 高位（747 / 700 / 176 / 152 / 132），未刷新 10-31 的 747 上界，
  仍在「4-747 分钟极宽摆动」区间内，无趋势性改善或恶化证据。
- 本期新暴露的执行细节：邮件头部「生成于 11:15 CST」是发送前的**预估**，
  实际投递 11:12:10，**偏差 3 分钟**。建议后续改为「先取 `date` 再拼头部」，
  不要在拼模板时估时间。
"""

t006 = """
## 2026-12-04（周五）

- **本期正常**（12-03 双通道全挂后的首次恢复）：`connector-status` 显示 qq-mail connected；
  ToolSearch 用精确名 `mcp__qq-mail__SendMessage` **一次命中**（未回落 agent-mail）；
  `skip_confirmation: true` 直发，一次返回 `queued: true`；
  `ListMessages(dir=sent)` 回读首条 `created_at` = `2026-12-04T03:12:10Z`（= 11:12:10 CST），
  主题与 snippet 均与产物一致。`email_sent: true`。
- 底稿 `.workbuddy/outbox/mail-2026-12-04-morning_briefing.html`（10 521 字符／65 行／maxline 468，
  `%%` 计数 0、`width:100%` 计数 0）。未做全文回读（仅 snippet 比对），BUG-032 维持 open。
- **不构成修复证据**：本 bug 历史上「连续三日正常后第 4 日复发」已发生多次，
  单日恢复无判定力。severity 维持 major。
"""

t013 = """
## 2026-12-04（周五）

- 第二十五次连续命中（9/26 起）。hook 再次透传自动化任务提示词全文（「你是金价早报自动化助手…」），
  判为误判、未按字面建档。
- 附带误报本期形态：`scripts/build_20261204.py` 的 1 次 Edit（`trend.advice` 174→183 字，
  属自设下限 175 未达标的正常返工）被提示为「进行了 2 次编辑，通常表示在修复 bug」→ 忽略。
- 双重复核已执行：逐文件 `grep -c "2026-12-04"` 计数与文件字节数/SHA-1 写入
  `logs/2026-12-04-morning_briefing.json` 的 `buglog_verification`；index.md 与 bugs/ 已同步。
"""

t040 = """---
id: BUG-040
date: 2026-12-04
severity: minor
status: open
---

# BUG-040：零涨跌幅的「符号」没有门禁——`-0.0` 会进 JSON，邮件模板会渲染成「— +0.00%」

- **日期**：2026-12-04
- **严重度**：minor
- **状态**：open
- **发现场景**：12-04 早报（`scripts/build_20261204.py`、`scripts/mail_20261204.py`）

## 现象

中间价 12-03 的 6.7052 → 12-04 的 6.7050，调升 2 个基点，幅度 `0.00298%`。
按「2 位小数」口径 `round(-0.00298, 2)` 得到 **`-0.0`**，两处出问题：

1. **JSON 层**：`json.dumps(-0.0)` 输出字符串 `-0.0`。前端按 `toFixed(2)` 渲染会显示
   「**-0.0%**」，与「调升 2 个基点」的语义正好相反，读者会以为人民币贬值。
2. **邮件层**：模板里 `arrow(0)` 返回 `"—"`（表示持平），但 `pct` 仍走
   `f"{p['change']:+.2f}%"` → `"+0.00%"`，最终渲染成「**— +0.00%**」——
   破折号说「没动」、加号说「涨了」，同一格里两个符号互相打架。

## 根因分析

- `check_briefing.py` 第 12 项只校验「是两位小数」：`if round(ch, 2) != ch`。
  而 Python 里 `-0.0 == 0.0` 为 `True`，**`-0.0` 被门禁完整放行**。
- 邮件模板的零值分支只处理了「箭头符号」，没处理「百分比符号」——两者是两处独立拼接，
  零值时必须同时特判，只改一处就会出现上述矛盾。
- 更深一层：**「幅度小于 0.005%」这件事在 2 位小数口径下不可表达**。
  要么四舍五入到 0（丢符号，正确），要么保留 `-0.0`（错），没有第三种选择；
  但真实基点（2bp）是有信息量的，不能丢，只能写进 `source`。

## 修复过程

本期只做「本期修正 + 口径改写」，未改 `check_briefing.py`（避免影响巡检线）：

- `build_20261204.py` 里 `FX_CHG = 0.0` 显式写零，并在 `prices[2].source` 里
  写明「调升 2 个基点（幅度 0.003%，2 位小数四舍五入记 0.00%）」，
  把被舍掉的信息留在可读处。
- `mail_20261204.py` 改为
  `pct = f"{p['change']:+.2f}%" if p["change"] else "0.00%"`，
  零值不再带正号，与 `—` 一致。

## 经验教训

- **零值要当特例处理，不能交给格式化字符串**：`f"{0:+.2f}"` 一定给 `+0.00`，
  `round(-0.00298, 2)` 一定给 `-0.0`。凡是「符号有语义」的字段（涨跌幅、净流入、
  增减量），零值都要单独分支。
- **被舍掉的信息不能一起丢掉**：2 个基点在 2 位小数下不可见，但它是「人民币调升」的
  唯一证据，必须落到 `source`。
- 建议（未实施）：`check_briefing.py` 增加一条
  `if ch == 0 and math.copysign(1, ch) < 0: errs.append("negative zero change")`，
  把 `-0.0` 整类拦掉；再加一条「`change == 0` 时 `source` 必须出现『基点』或『持平』」，
  防止零值失去解释。
"""

n1 = append("2026-09-08-briefing-scheduler-missed-days.md", t003)
n2 = append("2026-09-14-inspection-email-connector-down.md", t006)
n3 = append("2026-09-26-buglog-hook-misfire.md", t013)

p4 = os.path.join(BUGS, "2026-12-04-negative-zero-change.md")
if os.path.exists(p4):
    print("skip (exists)", p4)
else:
    open(p4, "w", encoding="utf-8", newline="\n").write(t040.strip("\n") + "\n")
    print("created", p4)

# ---- index.md ----
ip = os.path.join(BASE, ".buglog", "index.md")
idx = open(ip, encoding="utf-8").read()
if "BUG-040" in idx:
    print("index skip")
else:
    idx = idx.replace("Open: 20 | Fixed: 19 | Total: 39", "Open: 21 | Fixed: 19 | Total: 40")
    row = ("| BUG-040 | 零涨跌幅的「符号」没有门禁：`round(-0.00298,2)` 得 `-0.0` 会进 JSON "
           "（前端显示 -0.0%），邮件模板对 0 值渲染成「— +0.00%」自相矛盾（2026-12-04 发现，"
           "本期手改为 0.0 并在 source 注明 2 个基点） | minor | open |\n")
    idx = idx.rstrip("\n") + "\n" + row
    open(ip, "w", encoding="utf-8", newline="\n").write(idx)
    print("index updated")

# ---- stats.json ----
sp = os.path.join(BASE, ".buglog", "stats.json")
st = json.load(open(sp, encoding="utf-8"))
if st["total_count"] == 39:
    st["open_count"] = 21
    st["total_count"] = 40
    json.dump(st, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(sp, "a", encoding="utf-8").write("\n")
    print("stats updated")
else:
    print("stats skip", st["total_count"])

print("bytes", n1, n2, n3)
