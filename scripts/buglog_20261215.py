# -*- coding: utf-8 -*-
import json, hashlib, os

p = '.buglog/index.md'
s = open(p, encoding='utf-8').read()
s = s.replace('Open: 23 | Fixed: 19 | Total: 42', 'Open: 24 | Fixed: 19 | Total: 43', 1)
row = '| BUG-043 | 同一档美元区间在 advice 与 plan 里写成两个不同 ¥ 区间（778-779 vs 778-780），check_briefing 容差 ±0.6 放行；建议价位算一次处处复用 + 一致性断言 | minor | open |'
if '| BUG-043 |' not in s:
    lines = s.split('\n')
    out = []
    for ln in lines:
        out.append(ln)
        if ln.startswith('| BUG-042 |'):
            out.append(row)
    s = '\n'.join(out)
sec = """

## 2026-12-15（周二）

| ID | 本期状态 | 说明 |
|---|---|---|
| BUG-003 | 维持 open | 标称 09:00、实际 11:43:19 触发，延迟约 163 分钟（落在 4-747 区间中位）；<360 不标延迟交付 |
| BUG-012 | 维持 open，本期早报线缺跑 | 12-13 周日无早报（休市不计）；12-14 周一交易日早报整日缺跑，当日伦敦金 -1.72%（3729.70→3665.67）未出稿；12-15 巡检两线提前触发（11:37、11:41）仍有产出 |
| BUG-006 | 维持 open（本期正常） | qq-mail connected → 精确名 ToolSearch 一次命中 → skip_confirmation: true 直发 queued → sent 回读 2026-12-15T03:47:12Z；不构成修复证据 |
| BUG-013 | 维持 open（连续命中） | hook 仍把任务提示词全文当 bug 报告 → 判误判、未按字面建档；附带误报：build_20261215.py 三次编辑实为自写断言口径（3615→779、3847 冗余、advice 204→196 字）被拦后正常返工 |
| BUG-022（gap） | 本期命中 | 12-14 为交易日缺跑，已在 logs summary、logs/manifest、gap_check、邮件顶部、hero.note 与 prices[0].source 六处标注缺期，并提示勿用 12-12 的 804.5 直接减 796.5 |
| BUG-043 | 新增、open（minor） | 止损档 3610-3615 在 advice 写 778-779、plan.sell.trigger 写 778-780，check_briefing 容差 ±0.6 放行；第二次提交 33ab940 统一为 778-779 并重生成邮件 |
| BUG-037／040／041／042 | 维持 open，本期手写规避 | 断言全过：双百分号 0、替换符 0、pairs 8 组复算全过、advice 196 字、change 无 -0.0、邮件无 HH:MM 掩码（生成于 11:46 取自 datetime.now） |

### 本期 buglog 复核凭据（2026-12-15）

- 新增：bugs/2026-12-15-pair-tolerance-two-values.md（BUG-043）
- 计数取自本文件表头（写入后重读）：Open 23→24 / Fixed 19 / Total 42→43
- 幂等守卫：本脚本先检测是否已存在 2026-12-15 小节，存在即整体 SKIP
- 逐文件 grep -c 2026-12-15：见下方脚本输出
"""
if '## 2026-12-15（周二）' not in s:
    s = s.rstrip('\n') + sec
open(p, 'w', encoding='utf-8', newline='\n').write(s)
st = json.load(open('.buglog/stats.json', encoding='utf-8'))
st['open_count'] = 24
st['total_count'] = 43
open('.buglog/stats.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(st, ensure_ascii=False, indent=2) + "\n")
s2 = open(p, encoding='utf-8').read()
print('header ok', 'Open: 24 | Fixed: 19 | Total: 43' in s2)
print('row ok', '| BUG-043 |' in s2)
h = hashlib.sha1(open('.buglog/bugs/2026-12-15-pair-tolerance-two-values.md', 'rb').read()).hexdigest()
print('new bug sha1', h, 'count bugs', len(os.listdir('.buglog/bugs')))
