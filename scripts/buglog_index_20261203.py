# -*- coding: utf-8 -*-
"""更新 .buglog/index.md：计数与 2026-12-03 复核表。"""
import io, json, os, hashlib, glob

BASE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".buglog"
)
p = os.path.join(BASE, "index.md")
src = io.open(p, encoding="utf-8").read()

if "## 2026-12-03（周四）" in src:
    print("today section already exists, skip")
else:
    old = "Open: 19 | Fixed: 19 | Total: 38"
    assert old in src
    src = src.replace(old, "Open: 20 | Fixed: 19 | Total: 39", 1)

    section = """
## 2026-12-03（周四）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open | 延迟约 176 分钟（11:50:45 触发、11:56:35 生成）。交易日单向急涨日：09:00 约 3662，窗口内低 3637.66、高 3678.60，两处极值均未抓到 → 危害 2 档；`<360` 分钟，顶部不标延迟，邮件头写真实生成时点。 |
| BUG-006 | 维持 open（第 9 次复发） | 形态升级为三重确认：`connector-status` 明示 qq-mail unavailable → 精确名检索回落 agent-mail → `request_mcp_connection` 返回 skipped → `agent-mail SendMessage` 返回「Agent 邮箱尚未开通」+ `not_bound`。**首次拿到明确文案：不是 OAuth 过期，是 Agent Mail 未开通**，故对无人值守任务该降级路径永久不可用。email_sent false、status partial、底稿落 outbox。 |
| BUG-012 | 维持 open，本期无新证据 | 昨日 noon/pm 两条线均正常产出；今日 14:00 与 22:00 未到点，不计异常。连续零产出交易日数 0。 |
| BUG-013 | 维持 open（第 41 次命中） | hook 再次把自动化提示词全文当作「用户报告的 bug」；附带误报 build 脚本 3 次编辑中的 2 次正常返工。 |
| BUG-039 | **新增、open（minor）** | 「二次运算／手算折算」类数字无门禁：①hero 涨跌幅用已取整的 791.5／789.5 算得 0.25%（真值 0.26%），靠自建断言拦下；②正文「差 79.87 美元≈21.5 元/克」手算错乘（真值 17.2），`check_briefing.py` 不校验 `change`、也不解析「≈ X 元/克」，靠人工复算才拦下。 |

- **有新增 bug**：`bugs/2026-12-03-rounding-and-handcalc-gap.md`（BUG-039，open，minor）
- 计数取自本文件表头（写入后重读）：Open 19→20 / Fixed 19 / Total 38→39
- 幂等守卫：脚本先检测 `## 2026-12-03` 是否存在，存在即整体 SKIP
- 完整性：`bugs/` 目录 38 → **39** 个文件
"""
    src = src.rstrip("\n") + "\n" + section
    io.open(p, "w", encoding="utf-8", newline="\n").write(src)
    print("index updated")

src = io.open(p, encoding="utf-8").read()
header = src.split("\n")[2]
st = os.path.join(BASE, "stats.json")
s = json.load(io.open(st, encoding="utf-8"))
s["open_count"] = 20
s["total_count"] = 39
s["recent_fixed"] = s.get("recent_fixed", [])
io.open(st, "w", encoding="utf-8", newline="\n").write(
    json.dumps(s, ensure_ascii=False, indent=2) + "\n"
)

print("header:", header)
files = sorted(glob.glob(os.path.join(BASE, "bugs", "*.md")))
print("bugs files:", len(files))
print("index bytes:", os.path.getsize(p))
print("index sha1:", hashlib.sha1(open(p, "rb").read()).hexdigest())
for fid, fn in [
    ("BUG-003", "2026-09-05-briefing-scheduler-missed-days.md"),
    ("BUG-039", "2026-12-03-rounding-and-handcalc-gap.md"),
]:
    fp = os.path.join(BASE, "bugs", fn)
    print(fid, fn, os.path.getsize(fp), "bytes")
counts = {}
for f in files:
    t = io.open(f, encoding="utf-8").read()
    if "2026-12-03" in t:
        counts[os.path.basename(f)] = t.count("2026-12-03")
print("files containing 2026-12-03:", json.dumps(counts, ensure_ascii=False))
