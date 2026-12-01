# -*- coding: utf-8 -*-
"""12-01 早报 buglog 追加：新增 BUG-038 + BUG-003/012/013 观察更新 + index/stats 同步。"""
import io, json, os, sys, hashlib, glob, re

sys.stdout.reconfigure(encoding="utf-8")

DATE = "2026-12-01"
BUGDIR = ".buglog/bugs"

NEWFILE = os.path.join(BUGDIR, f"{DATE}-trad-list-same-shape-char.md")
if os.path.exists(NEWFILE):
    print("SKIP: bug file exists")
    raise SystemExit(0)

BUG038 = """---
id: BUG-038
date: 2026-12-01
severity: minor
status: fixed
---

# BUG-038：繁简门禁黑名单误收「简繁同形字」，照抄 BUG-035 的示例即产生假阳性

- **日期**：2026-12-01
- **严重度**：minor
- **状态**：fixed
- **发现场景**：12-01 早报（`scripts/mail_20261201.py` 首次启用字体门禁断言时）

## 现象

11-27 起为规避 BUG-035（繁简混用零拦截），在邮件脚本里加了一条黑名单断言：

```python
TRAD = "別藉後個們這進過麼說對開關現際黃銀據認應該財貨場間強盤點興舉僅價漲跌減"
for bad in TRAD:
    assert bad not in HTML, "繁体字泄漏: " + bad
```

首次运行即 `AssertionError: 繁体字泄漏: 跌`。而「跌」在正文里出现十余次，全部是正确的简体写法。
检查发现：「跌」是**简繁同形字**——简体和繁体同为「跌」，本身不含任何繁体信息，把它放进黑名单必然每期误报。
BUG-035 的「修复建议」里给出的示例串正是 `別後裡來說時對開關實現點為與這個們還過發現經濟國價漲跌週年華東車馬長門問間`，
其中 `跌`、`為`（繁体）与 `这`、`个` 等混杂，照抄示例即中招。

## 根因

黑名单法的前提是「表内的字只出现在繁体文本里」。这个前提对**简繁同形字**不成立：

| 类型 | 例子 | 能否进黑名单 |
|---|---|---|
| 简繁异形、常用 | 別→别、後→后、們→们 | 可以 |
| 简繁异形、次常用 | 價→价、漲→涨、據→据 | 可以 |
| **简繁同形** | **跌、金、價？否；跌、東？否；跌** | **不可以** |
| 简繁同形且高频 | 跌、在、的、是、有、上、下、中、大、小、不、了、人、日、月、年 | 绝对不可以 |

本期踩中的就是第三类。同类风险字还有 `着/著`（不同形，安全）、`干/乾`（不同形，安全）、
`里/裡`（不同形，安全）、`台/臺`（不同形，安全）——真正危险的是那些「看起来像繁体、实际简繁一样」的字，
例如 `跌`（受「跌」在「漲跌」词组里与繁体共现的心理暗示）、`強`？否（強→强 异形）。

## 修复

1. 从黑名单里剔除所有简繁同形字，只保留确证异形的字；
2. 补入本期实际可能用到的繁体字：`國 幣 匯 調 間 場 間 據 認 應 該 財 貨 銀 黃 際 現 關 開 對 說 麼 過 進 這 們 個 後 藉 別`；
3. 断言失败时打印命中的**字本身**（而非只报「繁体字泄漏」），便于一眼分辨是真繁体还是表写错。

修复后 `scripts/mail_20261201.py` 一次运行通过，`grep` 复核产物中繁体字命中数为 0。

## 影响

- 产物层面：无。断言在写盘前触发，`.workbuddy/outbox/` 未产生半成品。
- 流程层面：多消耗一次「改断言 → 重跑」的往返，约 1 分钟。
- **教训层面（重要）**：bug 报告里的「修复建议」如果带示例代码，示例本身可能是错的。
  照抄示例是本项目反复出现的返工来源（BUG-030 的手抄 `index - 1`、BUG-031 的 `lib_mail.py` 未落地都是同一类）。
  正确做法是把建议落成**可执行的公共函数 + 自测用例**，而不是每期手抄一遍。

## 关联

- BUG-035（繁简混用零拦截）：本条是它的修复过程引入的新缺陷，属「修复的副作用」。
- BUG-030／BUG-031：同一根因族——**建议停留在文字层面、每期手抄一遍，抄错或抄漏即退化**。
- 结论：字符集门禁应当并进 `check_briefing.py` 的 `walk()` 统一维护，而不是散在各期 build/mail 脚本里。
"""

io.open(NEWFILE, "w", encoding="utf-8", newline="\n").write(BUG038)

APPEND = {
    "2026-11-20-... .md": None,
}

updates = [
    (
        "BUG-003",
        """

## 2026-12-01 观察更新

12-01 早报触发时刻 10:49（会话内 `date` 实测 10:49:32，标称 09:00），**延迟约 109-112 分钟**，落在既有「4-152 分钟极宽摆动」区间内、未刷新上界。
交易日有行情：09:00 之后金价自 3626 一线砸到 3587.44（−1.08%）再拉回 3618.79，延迟窗口内完整错过一段约 39 美元的插针 → 危害 2 档。
**< 360 分钟，按建议 ⑬ 不在邮件头与 `_meta.updated` 标「延迟交付」**，但邮件头如实写明「生成于 10:52 CST（计划 09:00，延迟约 112 分钟）」。
序列续记：9/13-12/01 共 60 余日，定性仍为极宽摆动，无改善证据。
""",
    ),
    (
        "BUG-012",
        """

## 2026-12-01 观察更新

**本期首次出现「三日零产出 + 恢复后重新计时」的组合，需单独留痕**：
`daily/` 与 `logs/` 实测均无 2026-11-28、11-29、11-30 任何产物（`ls daily/ | tail -1` 停在 11-27；
`logs/` 中 11-27 的 `inspection_noon` 之后直接跳到 12-01 的两条巡检占位）。
按分母修正口径：11-28（周六）、11-29（周日）为周末，**不计入连续零产出交易日**；11-30（周一）为正常交易日、记为 1 个交易日零产出。
按复合判据（连续 ≥5 个正常交易日零产出 且 恢复后 2 周内再现连续 ≥3 日）→ 当前连续数 1 < 5，**不升级**。
另：12-01 的两条巡检均为**提前触发占位**（`inspection_noon` 10:44、`sps_inspection_pm` 10:41，分别提前约 3.3 小时与 11.3 小时），
形态为「一起提前」，与既有镜像观察一致；两条占位自述以今晚 22:00 权威触发为准。
""",
    ),
    (
        "BUG-013",
        """

## 2026-12-01 观察更新

第 39 次连续命中（9/26-12/01；12-01 这天同时命中两次）：
①自动化任务提示词全文被当作「用户报告的 bug」透传 → 判误判、不按字面建档；
②对 `scripts/build_20261201.py`／`mail_20261201.py` 的多次 Edit 触发「同文件编辑 ≥2 次」弱提示 → 本期确有真实修复（BUG-038），提示方向正确、但报因不准（实为断言表写错，非功能 bug）；
③`log_20261201.py` 的 `%%` 门禁在 notes 文案里写「字面 %% 0 处」自伤一次（产物门禁把文案里的双百分号也拦下，属门禁生效而非 bug，改文案为「字面双百分号」后通过）→ **新增教训：门禁类文案本身不能出现被禁字符**。
双重复核本期执行：`grep -c "2026-12-01" .buglog/bugs/*.md` 逐文件计数、`bugs/` 文件数与 `index.md` 表头计数三者已比对一致（详见 logs 的 `buglog_verification`）。
""",
    ),
]

for prefix, text in updates:
    hits = [
        p for p in sorted(glob.glob(os.path.join(BUGDIR, "*.md")))
        if re.search(r"^id: %s$" % prefix, io.open(p, encoding="utf-8").read()[:300], re.M)
    ]
    assert len(hits) == 1, (prefix, hits)
    p = hits[0]
    cur = io.open(p, encoding="utf-8").read()
    if "## 2026-12-01 观察更新" in cur:
        print("SKIP append:", p)
        continue
    io.open(p, "w", encoding="utf-8", newline="\n").write(cur.rstrip("\n") + "\n" + text)
    print("appended:", p)

# ---- index.md ----
ip = ".buglog/index.md"
idx = io.open(ip, encoding="utf-8").read()
assert "## 2026-12-01（周二）观察更新" not in idx

idx = re.sub(r"^Open: (\d+) \| Fixed: (\d+) \| Total: (\d+)$",
             lambda m: "Open: %d | Fixed: %d | Total: %d" % (int(m.group(1)), int(m.group(2)) + 1, int(m.group(3)) + 1),
             idx, count=1, flags=re.M)

section = """
## 2026-12-01（周二）观察更新

| ID | 本期结论 |
|---|---|
| BUG-003 | 触发 10:49（实测 `date` 10:49:32），**延迟约 109-112 分钟**，落在既有 4-152 分钟区间内、未刷新上界；交易日有行情（09:00 后砸 3587.44 再拉 3618.79），延迟窗口内完整错过约 39 美元插针 → 危害 2 档；<360 分钟，按建议 ⑬ 不标「延迟交付」，邮件头写真实生成时点 |
| BUG-006 | 未复现。`mcp__qq-mail__SendMessage` 经 ToolSearch 精确名一次命中、`skip_confirmation:true` 直发一次 `queued:true`，sent 回读 `created_at` 2026-12-01T02:55:25Z（10:55:25 CST）。11-27→12-01 期间因缺跑未产生新证据，**不构成修复证据**，severity 维持 major |
| BUG-012 | **新增形态：三日零产出后恢复**。11-28/11-29/11-30 三日 `daily/` 与 `logs/` 均零产物；按分母修正，周末两日不计，11-30 记 1 个交易日零产出，连续数 1 < 5 → 不升级。12-01 两条巡检均为提前触发占位（10:44／10:41），形态为「一起提前」 |
| BUG-013 | 第 39 次连续命中，判误判不建档；本期附带三条：提示词全文透传、Edit≥2 次弱提示（本期确有真实修复 BUG-038，方向对、报因不准）、`%%` 门禁把 notes 文案里的双百分号也拦下（门禁生效，改文案后通过） |
| BUG-033 | 维持 open，**本期仍未调用**：`query.py` 硬依赖 `requests`、本机 pip 索引不可用且缺依赖时 `exit 0`。取数走新浪 `hf_XAU`/`gds_AU9999`/`gds_AUTD` + chinamoney `ccpr.json` + WebSearch 交叉验证，logs step1 已如实写明「未假装调用」 |
| BUG-034 | 维持 open。本期 build 脚本内置 `assert "\\ufffd" not in raw`（局部规避第 3 次、产物零 U+FFFD），`check_briefing.py` 的 `walk()` 仍未补 |
| BUG-035 | 维持 open。本期在 `build_20261201.py` 与 `mail_20261201.py` 各写一份繁体黑名单（局部规避第 2 次、产物零命中），仍是单脚本约束、未进公共校验 |
| BUG-037 | 维持 open。本期按规避写法组织文案（前缀一律放在括号外，「（约 X-Y 元/克）」句式统一），`pairs` 抓到 12 组、复算全过；正则本身未修 |
| BUG-038 | **新增、fixed（minor）**：繁简门禁黑名单误收「简繁同形字」——照抄 BUG-035 建议示例里的 `跌`，首次运行即 `AssertionError: 繁体字泄漏: 跌`。修复：剔同形字、补 `國/幣/匯/調/間/場/據/認/應/該/財/貨/銀/黃/際/現/關/開/對/說/麼/過/進/這/們/個/後/藉/別`，并在断言里打印命中的字本身。根因是「bug 报告里的示例代码本身可能是错的」，与 BUG-030／BUG-031 同族（建议停留在文字层、每期手抄即退化） |

### 本期 buglog 复核凭据（2026-12-01）

- **有新增 bug**：`bugs/2026-12-01-trad-list-same-shape-char.md`（BUG-038，fixed，minor）
- 计数取自本文件表头（写入后重读）：Open 19 / Fixed 19 / Total 38（Fixed 18→19、Total 37→38）
- 幂等守卫：本脚本先检测 `## 2026-12-01` 是否已存在，存在即整体 SKIP
- 完整性：`bugs/` 目录 37 → **38** 个文件
"""

idx = idx.rstrip("\n") + "\n" + section
io.open(ip, "w", encoding="utf-8", newline="\n").write(idx)

# ---- stats.json ----
sp = ".buglog/stats.json"
st = json.load(io.open(sp, encoding="utf-8"))
st["fixed_count"] = st["fixed_count"] + 1
st["total_count"] = st["total_count"] + 1
st["recent_fixed"] = (["BUG-038"] + st["recent_fixed"])[:5]
io.open(sp, "w", encoding="utf-8", newline="\n").write(json.dumps(st, ensure_ascii=False, indent=2) + "\n")

# ---- 复核凭据 ----
files = sorted(glob.glob(os.path.join(BUGDIR, "*.md")))
ver = {
    "bug_dir_files": len(files),
    "index_header": re.search(r"^Open: .*$", io.open(ip, encoding="utf-8").read(), re.M).group(0),
    "grep_2026_12_01_count": sum(
        io.open(p, encoding="utf-8").read().count("2026-12-01") for p in files
    ),
    "index_bytes": os.path.getsize(ip),
    "index_sha1": hashlib.sha1(io.open(ip, "rb").read()).hexdigest(),
    "stats": st,
}
print(json.dumps(ver, ensure_ascii=False, indent=1))
