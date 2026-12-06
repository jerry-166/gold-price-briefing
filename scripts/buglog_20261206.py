# -*- coding: utf-8 -*-
"""2026-12-06 早报期 buglog 追加（幂等）。"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUGS = os.path.join(BASE, ".buglog", "bugs")
MARK = "## 2026-12-06（周日）"


def append(fn, text):
    p = os.path.join(BUGS, fn)
    s = open(p, encoding="utf-8").read()
    if MARK in s:
        print("skip (idempotent)", fn)
        return 0
    s = s.rstrip("\n") + "\n\n" + text.strip("\n") + "\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("appended", fn, len(s.encode("utf-8")))
    return 1


t003 = f"""
{MARK}

- 触发 **19:42:34**（会话首条 `current_time` 实测），标称 09:00 → **延迟约 582 分钟**。
  格式化后为观察期**第二高位**，仅次于 10-31 的 747 分钟，高于 11-15 的 700、
  12-03 的 176、10-21 的 152；区间上界维持 747，定性仍为「4-747 分钟极宽摆动」。
- **本次首现「跨日级延迟」形态**：此前最大延迟（747 分钟）仍落在同一日历日的 21:27，
  本期直接滑到 19:42，意味着 12-06 的「早报」实际在当日收盘后才交付，
  「早上 9 点看行情」这个产品前提已被打破。若再晚 3 小时即跨日，建议在
  建议 ⑬ 之外补一条：延迟 >12 小时或跨日的期次，改发「晚报」形态并在正文首句声明，
  避免读者把收盘价当成早盘价。
- 危害分级：**周日全市场休市、全天无任何新行情**，延迟危害恒为 0
  （非交易日条款第四次生效，前三次为 11-15、11-21、11-22）。已按建议 ⑬
  在 `_meta.updated` 与邮件头部显式标注「延迟交付＋真实生成时点」，`updateTime` 仍固定 09:00。
- 序列（观察期）：11-27 约 100、12-01 110、12-02 约 25、12-03 176、12-04 132、12-06 582。
- 另一条独立缺跑：**12-05（周六）早报、午后巡检、晚间巡检三条线全部零产出**
  （`ls logs/ | grep 2026-12-05` 为 0），因是周末不计入连续零产出交易日，详见 BUG-012 同期条目。
"""

t006 = f"""
{MARK}

- **第 10 次复发**，形态回到「工具未注册」：`connector-status` 明示 **qq-mail unavailable**；
  ToolSearch 用**精确名** `mcp__qq-mail__SendMessage` 检索 → **回落为 agent-mail**
  （返回的是 `mcp__agent-mail__SendMessage` 的 schema），说明 qq-mail 的 MCP 工具本轮根本没进会话索引。
- 本次新增一条**低成本只读探针**，可替代「发一封才会知道」的试错：
  直接调 `mcp__agent-mail__GetMe`，返回
  `Agent 邮箱尚未开通。请引导用户在上方开通面板中完成开通…当前请勿重试。` ＋
  `_agentmail_meta.status = not_bound`。**该探针零副作用、一次调用即定性**，建议固化进无人值守流程：
  先 GetMe 判 agent-mail 是否可用，再决定要不要构造完整 HTML 去发（本期正因此省下一次大 payload 的无效调用）。
- 处置：`email_sent: false`、`status: partial`，**不写「已发送」**；HTML 底稿落
  `.workbuddy/outbox/mail-2026-12-06-morning_briefing.html`（10 818 字符／65 行／maxline 468，
  `%%` 计数 0、`width:100%` 计数 0）待人工补发。
- 复发序列（近段）：11-19 挂 → 11-20 挂 → 11-21～11-27 正常 → 12-01 正常 →
  12-03 挂 → 12-04 正常 → **12-06 挂**。「隔日可用」的间歇特征继续成立，仍不构成修复证据。
"""

t012 = f"""
{MARK}

- 本期为**周日**，`inspection_noon`（14:00）与 `inspection_pm`（22:00）均未到点，不计异常；
  早报线于 19:42 延迟触发、有产出 → 当日非零产出。
- 但**12-05（周六）三条线同时零产出**：`logs/` 下无任何 `2026-12-05-*` 文件，
  早报、午后巡检、晚间巡检全部缺失。按分母修正（周末巡检非必跑，107 条记录中落在周六周日的仅 3 条），
  **周末零产出不计入「连续零产出交易日」**，故连续数仍为 0，未达复合判据 → 不升级不降级。
- 需要留痕的是形态变化：此前周末缺跑多为「巡检两条线缺、早报有产出」，
  **本期首次出现「周六连线早报也整日缺失」**。若周末早报本就应当产出（11-21、11-22 均有 daily 文件），
  则 12-05 的缺失属于 BUG-003 的静默缺跑，而非 BUG-012 的巡检缺跑，两条线应分别记录。
  观察建议：下个周六（12-12）确认早报线是否恢复，若再缺即与 12-05 构成连续两个周六缺失。
"""

t013 = f"""
{MARK}

- 第 N 次稳定复现（9/26 起连续命中）：hook 再次**透传自动化任务提示词全文**并标注为
  「用户报告了一个 bug」，本次原文是完整的金价早报七步流程描述 → 判误判、未按字面建档。
- 附带误报本期形态：①`scripts/build_20261206.py` 与 `scripts/log_20261206.py`
  各被编辑 2 次 → 提示「正在修 bug」，实为 advice 字数三轮收敛（244→219→194）
  与 MAIL_BODY 的 `%` 格式化修正（见 BUG-028 同期条目），均属正常返工；
  ②「工具失败计数虚报」未出现（本期工具调用 0 次失败）。
- 双重复核：本次以脚本逐文件 `grep -c "2026-12-06"` 校验落盘，
  并把各 bug 文件字节数写入 logs 的 `buglog_verification`（修复 BUG-013 历史三次
  「声明与产物脱节」的做法）。
"""

t028 = f"""
{MARK}

- **复发一次（第八代形态：从 build 脚本扩散到 log 脚本）**：`scripts/log_20261206.py`
  用三引号长串后接 `% NOW` 的方式拼邮件纯文本正文，正文里同时含 `%s` 与 `（+1.65%）`、`（+3.05%）`
  等字面百分号 → 抛 `TypeError: not enough arguments for format string`。
- 与前几代的差别：前七代都发生在「生成 HTML/JSON 的脚本」里，本期是**写运行日志的脚本**，
  说明该缺陷与「哪个脚本」无关，只与「是否用 `%` 格式化中文长文案」有关。
- 修法：改用 f-string 三引号长串、`%s` 换 `{{NOW}}`。**纪律复述**：中文长文案一律 f-string/format，
  `%` 只留给纯数字短串；若确需 `%` 格式化，先 `grep -c '%'` 数一遍字面百分号。
"""

n = 0
n += append("2026-09-08-briefing-scheduler-missed-days.md", t003)
n += append("2026-09-14-inspection-email-connector-down.md", t006)
n += append("2026-09-25-inspection-scheduler-silent-miss.md", t012)
n += append("2026-09-26-buglog-hook-misfire.md", t013)
n += append("2026-11-20-percent-literal-in-format-string.md", t028)
print("files changed", n)
