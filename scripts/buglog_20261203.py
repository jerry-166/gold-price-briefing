# -*- coding: utf-8 -*-
"""向三条既有 bug 文件追加 2026-12-03 记录。"""
import io, os

BASE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".buglog", "bugs"
)

B3 = """
## 2026-12-03（周四）

- 触发 11:50:45（会话首个 `date` 实测），生成完成 11:56:35，标称 09:00 → **延迟约 176 分钟**。
  排进观察期第 4 高位（747 / 700 / 176 / 152 …），未刷新 10-31 的 747 分钟上界。
- 危害分级：**交易日，且是单向急涨日**。09:00 时金价约 3662，延迟窗口内先下探 3637.66、
  再冲高 3678.60（距 3700 只差 21 美元），两个极值点都没抓到 → **危害 2 档**。
  `<360` 分钟，按建议 ⑬ 顶部不标「延迟交付」，但邮件头部写明「生成于 11:55 CST（延迟约 175 分钟）」。
- 序列：12-01 延迟 112、12-02 延迟 25、12-03 延迟 176 → 仍在「4-747 分钟极宽摆动」区间内，
  无趋势性改善或恶化证据。11-28/11-29 周末不计，11-30 记 1 个交易日零产出。
"""

B6 = """
## 2026-12-03（周四）

- **第 9 次复发，且是首次「连接器明示 unavailable ＋ 请求连接被 skipped ＋ 备用通道未开通」三重确认**：
  1. 会话开头的 `connector-status` 直接标注 `qq-mail: unavailable`（此前多为 connected 但工具不索引）；
  2. `ToolSearch` 用 `tool_names` 精确名请求 `mcp__qq-mail__SendMessage` 与 `ListMessages`，
     返回的却是 `mcp__agent-mail__*` 两个工具 → 回落形态复现；
  3. `workbuddy_request_mcp_connection(servers=["qq-mail"])` 返回 `outcome: skipped`
     （无人值守时段无人点击连接卡片，与「reconnect 需人机交互」的旧结论一致）；
  4. 退到 `agent-mail SendMessage` → 返回 **「Agent 邮箱尚未开通」＋ `{"status":"not_bound"}`**。
     这是本 bug 历史上第一次拿到明确文案：不是 OAuth 过期，而是 **Agent Mail 从未开通**。
- 结果：`email_sent: false`、整期 `status: partial`，底稿
  `.workbuddy/outbox/mail-2026-12-03-morning_briefing.html`（12 556 字符／67 行／maxline 528）待人工补发。
- **结论修正**：此前把 agent-mail 的 `not_bound` 一律解读为「OAuth 过期／绑定丢失」，
  今天的报错文案表明它是「服务未开通」→ 对无人值守任务而言这条降级路径**永久不可用**，
  除非用户主动开通 Agent 邮箱。因此「双通道冗余」实际不存在，`email_sent: false` 时应直接落 outbox。
"""

B13 = """
## 2026-12-03（周四）

- **第 41 次稳定命中**：hook 再次把自动化任务提示词全文透传为「用户报告的 bug」→ 判误判、不按字面建档。
- 附带误报本期形态：`scripts/build_20261203.py` 被编辑 3 次（行尾闭合引号丢失致 SyntaxError 1 次、
  `HERO_CHG` 口径 1 次、`advice` 压缩 1 次）→ 报「连续编辑、正在修 bug」，其中只有第 1 次是真 bug。
- 双重复核已执行：`grep -c "2026-12-03"` 逐文件计数与四文件字节数/SHA-1 见
  `logs/2026-12-03-morning_briefing.json` 的 `buglog_verification`；`index.md` 与 `bugs/` 已同步。
"""

for fn, txt in [
    ("2026-09-05-briefing-scheduler-missed-days.md", B3),
    ("2026-09-14-inspection-email-connector-down.md", B6),
    ("2026-09-26-buglog-hook-misfire.md", B13),
]:
    p = os.path.join(BASE, fn)
    with io.open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("appended", fn, os.path.getsize(p), "bytes")
