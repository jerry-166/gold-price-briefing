# -*- coding: utf-8 -*-
"""12-18 早报 buglog 复核：追加观察段（无新增 bug 编号，异常均为 BUG-003/012/006 复发）。幂等。"""
import os

p = ".buglog/index.md"
s = open(p, encoding="utf-8").read()
HEAD = "## 2026-12-18（周五）"
if HEAD in s:
    print("SKIP: section exists")
else:
    sec = """

## 2026-12-18（周五）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open，延迟刷新上界 | 标称 09:00、实际 22:08 才触发，延迟约 788 分钟（约 13 小时 8 分），突破此前 4-747 分钟区间上界；>360 分钟已按规则在 _meta.updated、hero.note、邮件顶部与日志四处标注「延迟交付＋真实生成时点」，updateTime 仍固定 09:00 |
| BUG-012 | 维持 open，早报＋巡检查全链路静默 2 个交易日 | 12-16（周三）、12-17（周四）早报、14:00 午后巡检、22:00 晚间巡检全部零产出（logs 中 12-16/17/18 记录 0 条）；12-18 仅本期早报于 22:08 触发。连续零产出交易日数=2，未达复合判据「连续 ≥3 日」的再现门槛（此前 12-15 前已恢复过），继续观察不升级 |
| BUG-006 | 第 12 次复发（索引未装载形态） | connector-status qq-mail connected，但 mcp__qq-mail__GetMe/SendMessage 不在本会话 deferred tools 索引：DeferExecuteTool 返回 not an available deferred tool in this run，ToolSearch 精确名/关键词均未返回 qq-mail 工具集，workbuddy_request_mcp_connection 亦不可用；agent-mail GetMe 同样不可用。email_sent:false、status partial，底稿 .workbuddy/outbox/mail-2026-12-18-morning_briefing.html（10 866 字符/62 行/maxline 473）待人工补发。不构成修复证据 |
| BUG-013 | 维持 open（连续命中） | hook 仍把整段自动化任务提示词当 bug 报告 → 判误判、未按字面建档；附带误报：build_20261218.py / mail_20261218.py / log_20261218.py 的多次 Edit 属自检返工（断言口径动态化、静态文案改 f-string、CNH 折算差符号修正、T+D 夜盘价动态化）与正常编辑 |
| BUG-022（gap） | 本期命中 | 连续 2 个交易日缺跑已在 logs summary、logs/manifest、gap_check、邮件顶部、hero.note、prices[0].source 六处标注；给出真实基准 798.5 与三天累计 -1.74%，提示勿用 12-15 的 796.5 直接减 784.6；12-15 点由 3693.99 回填 3703.32，12-16/12-17 按官方收盘补录 3658.00/3694.65 |
| BUG-037／040／041／042／043 | 维持 open，本期通过 | advice 193 字（≤200）、pairs 10 组复算全过、change 无 -0.0、产物无 %% / U+FFFD / ASCII 引号、邮件无 HH:MM 掩码（生成于 22:19 取自实测 NOW）；同一档美元区间以 pair() 统一生成、全字段复用同一变量 |

### 本期 buglog 复核凭据（2026-12-18）

- 无新增 bug 编号：今日延迟交付 / 连续 2 日缺跑 / 邮件工具未注册均为 BUG-003、BUG-012、BUG-006 复发；计数维持 Open 24 / Fixed 19 / Total 43
- 幂等守卫：`## 2026-12-18（周五）` 已存在即整体 SKIP
- 逐文件 grep -c 2026-12-18：见脚本输出
"""
    s = s.rstrip("\n") + sec
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("APPENDED")

for root, _, files in os.walk(".buglog/bugs"):
    for f in sorted(files):
        fp = os.path.join(root, f).replace("\\", "/")
        cnt = open(fp, encoding="utf-8").read().count("2026-12-18")
        if cnt:
            print("grep", cnt, fp)
print("header:", open(p, encoding="utf-8").read().split("\n")[2])
