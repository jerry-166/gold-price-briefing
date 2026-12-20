# -*- coding: utf-8 -*-
"""12-20 早报 buglog 复核：追加观察段（无新增 bug 编号，异常均为 BUG-003/012/006/013 复发）。幂等。"""
import os

p = ".buglog/index.md"
s = open(p, encoding="utf-8").read()
HEAD = "## 2026-12-20（周日）"
if HEAD in s:
    print("SKIP: section exists")
else:
    sec = """

## 2026-12-20（周日）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open（本期正常范围） | 标称 09:00、实际触发约 11:06:57，延迟约 127 分钟（落在 4-788 区间中段，历史第 13 位之后）；<360 不触发「延迟交付」标注；周日休市、全天无行情，延迟危害 0；`updateTime` 仍固定 09:00，真实时点写 logs `timestamp` |
| BUG-012 | 维持 open；巡检两线仍静默 | 早报线本期正常（12-18 周五 22:08 延迟交付、12-20 本期）；12-19 周六休市未出稿（周末非交易日，不计缺跑）。巡检两线自 12-15 后无任何日志（12-16/17/18 三个交易日零产出，12-19/20 周末非必跑）；未达升级判据，继续观察 |
| BUG-006 | 第 13 次复发（auth-required＋索引未装载形态） | connector-status qq-mail auth-required（OAuth 失效）、bound:true enabled:true；ToolSearch 精确名仅返回 agent-mail 两工具，DeferExecuteTool mcp__qq-mail__GetMe 返回 not an available deferred tool in this run；agent-mail GetMe 返回 not_bound（邮箱尚未开通）。email_sent:false、status partial，底稿 .workbuddy/outbox/mail-2026-12-20-morning_briefing.html（10 859 字符/62 行/maxline 481）待人工补发。不构成修复证据 |
| BUG-013 | 维持 open（连续命中） | hook 仍把整段自动化任务提示词当 bug 报告 → 判误判、未按字面建档；附带误报：build_20261220.py / mail_20261220.py / log_20261220.py 的编辑属正常开发与自检修正 |
| BUG-037／040／041／042／043 | 维持 open，本期通过 | advice 195 字一次成稿（≤200）、pairs 10 组复算全过、change 无 -0.0、产物无 %% / U+FFFD / ASCII 引号；同一档美元区间以 pair() 统一生成、全字段复用；邮件无 HH:MM 掩码（生成于实测 NOW） |

### 本期回填与口径记录

- 周日休市：伦敦金、AU9999、中间价全部沿用 12-18 收盘口径；12-18 早报 22:16 快照 3639.23（hero 784.6、-1.54%）已按纽约收盘 3658.02 回填为 788.7（-1.03%），周线 -2.43% 修正为 -1.92%；已在 hero.note、prices[0].source、chart.source、12-18 图表事件与邮件顶部五处提示「别拿 784.6 减 788.7 说涨 0.52%」。
- 图表：滚出 11-19/11-20 两点，补 12-19、12-20（均 3658.02），events 索引 -2 后 30 条且逐条日期比对一致。
- 本期踩坑（无新增 bug 编号，均为脚本编写期一次性失误、已即时修正）：①QRAW 首次按 utf-8 读取新浪 GBK 响应报 UnicodeDecodeError；②图表滚动索引断言写成 values[24..26]（实际对应 12-13/14/15，应为 12-15 在 24）；③hf_XAU 时间字段已含秒，又拼 `:00` 得到「05:54:00:00」；④log 脚本草稿把 3639.23 误打成 3639.123，运行前自检拦下。

### 本期 buglog 复核凭据（2026-12-20）

- 无新增 bug 编号：邮件 auth-required＋工具未加载 / 巡检线静默 / hook 误判均为 BUG-006、BUG-012、BUG-013 复发；计数维持 Open 24 / Fixed 19 / Total 43
- 幂等守卫：`## 2026-12-20（周日）` 已存在即整体 SKIP
- 逐文件 grep -c 2026-12-20：见脚本输出
"""
    s = s.rstrip("\n") + sec
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("APPENDED")

for root, _, files in os.walk(".buglog/bugs"):
    for f in sorted(files):
        fp = os.path.join(root, f).replace("\\", "/")
        cnt = open(fp, encoding="utf-8").read().count("2026-12-20")
        if cnt:
            print("grep", cnt, fp)
print("header:", open(p, encoding="utf-8").read().split("\n")[2])
