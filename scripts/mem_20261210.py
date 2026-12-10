# -*- coding: utf-8 -*-
"""追加 12-10 记忆（自动化记忆 + 项目日志 + 长期规则）。"""
import os, io

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTO = os.path.join(BASE, ".workbuddy", "memory", "automations", "automation-1784188098041", "memory.md")
DAILY = os.path.join(BASE, ".workbuddy", "memory", "2026-12-10.md")
LONG = os.path.join(BASE, ".workbuddy", "memory", "MEMORY.md")

auto_add = """

## 2026-12-10（周四）早报
- 触发 10:12:47，标称 09:00 → 延迟约 72 分钟（<360 不标延迟，`updateTime` 仍 09:00，logs timestamp 写实测 10:19:06）。交易日单向暴跌，危害 2 档。
- **本期最重要的不是行情，是 12-07／12-08／12-09 连续三个交易日三线（早报＋午检＋晚检）全零产出**，刷新 BUG-012 历史最长纪录（原纪录 11-30 的 1 日）；漏掉的恰是 12-09 FOMC 决议日与 12-10 CPI 前夜，金价三天走 3780.9→3758.8→3832.6 的先跌后 V 反。未达「连续≥5」门槛、不升级，已连续纪录；本期图表用官方收盘补记这三点。
- 数据：XAU 3759.68（昨收 3832.58，-1.90%，高开 3834.67／冲 3842.70 后砸到 3754.28）；hero 810.5（-1.94%，昨收折算 826.6）；AU9999 808.10（昨收 807.40，+0.09%——但相对夜盘收盘 812.00 实际 -0.48%）；T+D 807.36；中间价 6.7053（+28bp）；离岸 6.6723；COMEX 2 月期金 12-09 收 3858.8（+1.62%）。内盘与中间价折算只差 2.4 元/克，贴水基本补平（12-06 是 11.8）。
- 主线：美联储 12-0 全票加息 25bp 至 4.00%-4.25%，点阵图 2027 年末中值 4.1%→4.6%（明年至少再加两次、2028 才降息）；决议瞬间砸到 3717.77，沃什记者会称通胀未恶化、金融条件已收紧 → 10Y 回落 4.92%-4.96%、美元自 105.25 回吐 → V 反转收 3832.58（+1.98%）、高 3853.67。今晨亚市利好出尽。今晚 21:30 美国 11 月 CPI（核心预期 0.2%/2.9%）＋初请。
- 趋势 短 -1／中 0／长 1，watch；advice 195 字，买 3717-3730（801-804）与 3660-3680（789-793）双档、卖 3855-3880（831-836）、跌破 3717 止损。
- **「昨晨快照 vs 真实收盘」第 12 次，这次方向反过来**：12-06 那期的 818.1 是 12-04 收盘口径，中间缺三期，拿它减 810.5 会误得 -0.9%（真值 -1.94%）——已同时写进 `hero.note` 与 `prices[0].source`，避免读者跨三期直接相减。
- 图表：丢 11-07~11-10 补 12-07~12-10，events 整体 -4（删 4 条加 4 条，仍 30 条、索引连续）。
- commit：早报+manifest 6784cc4；日志 5fb1bab；buglog+脚本 0456058（三次 ls-remote 与 rev-parse 均一致）。
- 邮件失败（**BUG-006 第 11 次复发**，索引未装载形态）：connector-status 明示 qq-mail unavailable → 精确名 ToolSearch 回落 agent-mail → `GetMe` 一次即 `not_bound`；email_sent:false、status partial、底稿 `mail-2026-12-10-morning_briefing.html`（9 624 字符／61 行／maxline 468）待人工补发。
- 新 bug **BUG-041**（minor/open）：advice 字数预算未前置核算，本期 275→244→216→204→196→195 共 5 轮返工。根因：3 组「美元区间（约 X-Y 元/克）」配对固定吃掉 78 字，自由额度只剩 `195 − 26N`，与「把故事讲完」的直觉冲突。建议与 BUG-037 合并修（两者同为「advice 写法约束只在正则与口头约定里」）。计数 Open 21→22／Fixed 19／Total 40→41。
- 本期踩坑：①`build_20261210.py` 首稿 advice 275 字直接 AssertionError，**应先按 195−26N 算额度再动笔**；②中间价今日值必须 WebSearch 确认（NeoData 仍不可用），中国经济网／中国证券报／中新网三源一致才落笔。
"""

daily_add = """
# 2026-12-10 工作日志

## 任务
09:00 早报（automation-1784188098041），实际 10:12:47 触发、10:19:06 收尾。

## 产物
- `daily/2026-12-10.json`（54.5 KB，check_briefing 零错误，advice 195 字、配对价位 6 处、图表 30 点）
- `manifest.json` briefings 103 → 104
- `logs/2026-12-10-morning_briefing.json` + `logs/manifest.json` 头部
- `.workbuddy/outbox/mail-2026-12-10-morning_briefing.html`（邮件未发出，底稿待补发）
- `scripts/build_20261210.py` / `mail_20261210.py` / `log_20261210.py` / `buglog_20261210.py`

## 提交
6784cc4（早报+manifest）→ 5fb1bab（日志）→ 0456058（buglog+脚本），均走 443 备用通道推送。

## 关键判断
- 12-07~12-09 三期缺跑，图表与文案均按官方收盘补记，不假装当日有产出。
- AU9999 的 +0.09% 是基准取早（12-09 日盘收盘）造成的，正文与 source 都补了「相对夜盘 812.00 实为 -0.48%」。
- 邮件双通道失效按既有结论直接落 outbox，未在两条通道间反复试探。
"""

long_add = """
- **`trend.advice` 先算额度再动笔（BUG-041，12/10）**：3 组「美元区间（约 X-Y 元/克）」配对固定占 78 字，自由叙事额度 = `195 − 26N`（N 为配对数）。先定 N 再写，否则必然 3-5 轮返工（12-10 期实测 275→244→216→204→196→195 五轮）。与 BUG-037（括号内不能有前缀）同根：advice 的写法约束散落在正则与口头约定里，没有「写之前就能算」的规格。
- **跨多期缺跑后写 hero note 要防「拿旧期数字直接相减」（12/10）**：12-06 期报的 818.1 是 12-04 收盘口径，中间缺 12-07~12-09 三期，读者拿它减今天的 810.5 会得出 -0.9%，真值是 -1.94%。凡中间有缺期，必须在 hero note 与 `prices[0].source` 各写一句「别拿上一期的数字直接减」，并给出真实基准。
"""


def append(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("appended", path, len(text))


idx = io.open(AUTO, encoding="utf-8").read()
if "## 2026-12-10（周四）早报" in idx:
    print("SKIP auto")
else:
    append(AUTO, auto_add)

if os.path.exists(DAILY):
    print("SKIP daily exists")
else:
    append(DAILY, daily_add)

lng = io.open(LONG, encoding="utf-8").read()
if "BUG-041" in lng:
    print("SKIP long")
else:
    append(LONG, long_add)
    print("long len now", len(io.open(LONG, encoding="utf-8").read()))
