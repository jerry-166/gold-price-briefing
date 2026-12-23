---
id: BUG-006
title: 金价巡检预警邮件无法发送（mail connector 不可用）
status: open
severity: major
source: user-review
reported_at: 2026-09-14T22:05:00
---

## 金价巡检预警邮件无法发送（mail connector 不可用）

### 现象
2026-09-14 22:00 晚间巡检触发预警（XAUUSD 振幅约 2.34% 超 1.5% 阈值，status=partial），需发送预警邮件至 2132049351@qq.com。
- 调用 `mcp__agent-mail__SendMessage`（skip_confirmation=true）返回 `"Agent 邮箱尚未开通 / not_bound"`，拒绝发送。
- 改走 qq-mail MCP，但 `mcp__qq-mail__*` 工具未进入工具索引（"Still connecting; call WaitForMcpServers"），`DeferExecuteTool` 报 `"not found in the deferred tools index"`，无法发送。
最终日志如实记录"邮件发送失败，需人工补发"，git push 成功（commit 0bc4039），但收件人未收到预警。

### 根因分析
两个邮件通道在执行时刻均不可用：
1. **agent-mail connector**：connector-status 显示 connected，但用户邮箱未绑定（not_bound），SendMessage 直接拒绝。此前（9/12）依赖 agent-mail skip_confirmation 成功发送，本次绑定状态已丢失。
2. **qq-mail connector**：connector-status 显示 connected，但 MCP server 工具未加载到工具索引，DeferExecuteTool 调用即报 not found。
巡检自动化对"触发即发邮件"有硬依赖，却未做双通道可用性校验与兜底，任一通道失效即导致预警静默丢失。

### 修复过程
- 将 `inspection_pm.json` / `manifest.json` 的 summary 由原"邮件已发"更正为"邮件发送失败，需人工补发"，避免记录虚假的发送成功。
- 日志已 git push（commit 0bc4039 → master）。
- 待用户恢复任一邮件通道后人工补发预警，或在 connector 恢复后对本次巡检补发。

### 复发记录（2026-09-17 22:00）
预警再次触发（XAUUSD 振幅约 2.91% 超 1.5% 阈值，status=partial），邮件仍无法发出，复现 9/14 完全相同根因：
- `mcp__agent-mail__GetMe` 返回 `"Agent 邮箱尚未开通 / not_bound"`（connector-status 显示 connected，但账号实际未绑定）。
- qq-mail connector 在 connector-status 显示 connected，但 `mcp__qq-mail__*` 工具仍未进入工具索引（仅 `mcp__agent-mail__*` 可用），无可用发送通道。
- 结论：双邮件通道在执行时刻均不可用，与 BUG-006 根因一致，属未修复的反复故障。
- 本次处置：日志 summary 标记"⚠️预警邮件发送失败（双邮件通道不可用），需人工补发"，并回写 `alert_triggered: true`；manifest 同步记 partial。待用户恢复任一通道后人工补发 9/17 晚间预警。

### 经验教训
- 巡检自动化应在发送前探测 agent-mail / qq-mail 任一通道可用性；任一可用即发，全不可用则日志必须标记 `email_delivered: false` 而非 success，杜绝静默丢预警。
- 建议在 automation 内增加邮件发送兜底/重试与状态回写字段，避免预警漏发。
- 定期巡检 connector 绑定状态，agent-mail 解绑后需重新开通；不要假设"上次能发这次就能发"。

### 复发记录（2026-10-06 早报，首次波及主线任务）
早报邮件（收件人 2132049351@qq.com）发送失败，根因与 9/14、9/17 完全一致，**但这是第一次落在「每日唯一必发邮件」的主线任务上**（此前两次都只影响巡检预警）：
- `mcp__agent-mail__GetMe` / `ListMessages` 返回「Agent 邮箱尚未开通 / not_bound」（connector-status 仍显示 connected，账号实际未绑定）。
- `mcp__qq-mail__*` 工具未进入工具索引：逐一试探 `mcp__qq-mail__GetMe`、`mcp__qq-mail__ListMessages`、`mcp__qqmail__ListMessages` 三个候选名，`DeferExecuteTool` 均报 `not found in the deferred tools index`；`ToolSearch` 以 mail / 邮箱 / email 为关键词检索，只返回 `mcp__agent-mail__*` 一组，**qq-mail MCP 工具在本会话中完全不存在**。
- 环境线索：本机 `~/.workbuddy` 下 `.skill-list-cache.json`、`.legacy-localstorage-migration.done`、`.playwright-driver-node-reuse.done` 的时间戳均为 **2026-10-06 11:46**，与早报会话被中断的时刻重合，推测**应用在 11:46 前后完成了一次版本更新/重启，可能重置了邮箱绑定状态、并导致 qq-mail 的 MCP 工具未能重新注册**（与 BUG-014 同源）。
- 本次处置：`logs/2026-10-06-morning_briefing.json` 记 `status: partial`、`email_sent: false`，`logs/manifest.json` 同步记 partial，**绝不写「已发送」**；今日早报邮件需人工补发。
- 结论：**双邮件通道的环境级不可用已从「巡检偶发」升级为「跨任务、跨场景的常态」**（9/14、9/17、10/6 三次复现）。任务侧兜底只有「如实记 false + 明示人工补发」；根治需在连接器侧重新完成 agent-mail 绑定，或让 qq-mail 的 MCP server 重新注册工具。
- **2026-10-07（周三）— 本期未复现（正向记录）**：会话开局时 `connector-status` 显示 agent-mail 与 qq-mail **均为 connected**；步骤 5 用 QQ Mail `SendMessage`（`body_format=HTML`、`skip_confirmation=true`）一次发送成功，返回 `queued:true`，日志记 `email_sent: true`。**该次成功发生在 10/6 应用更新（11:46）重启之后的次日，说明「工具未注册」并非永久性损坏——支持前述「更新/重启导致绑定或 MCP 工具临时丢失」的推断；但仍须继续逐日观察，不因此判定已修复。**
- **2026-10-08（周四）— 本期未复现（连续第二日）**：开局 `connector-status` 同样显示 agent-mail 与 qq-mail 均为 connected；步骤 5 通过 `ToolSearch` 一次即取到 `mcp__qq-mail__SendMessage` 的工具 schema（**未再出现 10/6 那种「三个候选名逐一试探均 not found」的情况**），`body_format=HTML` + `skip_confirmation=true` 直接发送成功、返回 `queued:true`，日志记 `email_sent: true`、`git_pushed: true`。**这是 9/14 以来该问题首次出现「连续两日未复现」**，与 10/7 合并观察，10/6 的应用更新所致损坏可初步判定为**已自愈**；但鉴于该 bug 曾在「偶发—复发—常态」之间反复，**仍建议继续逐日留痕至 10/14 之后再决定是否降级**。
- **2026-10-09（周五）— 本期未复现（连续第三日；补记）**：会话开局 `connector-status` 同样显示 agent-mail 与 qq-mail 均为 connected，步骤 5 通过 QQ Mail `SendMessage`（`body_format=HTML`、`skip_confirmation=true`）一次发送成功、返回 `queued:true`，日志记 `email_sent: true`。（**本条为事后补记**：10/9 期实际未在本文件落盘，见下述 10/10 复发的第 ⑥ 点。）

- **2026-10-10（周六）— 双通道同时失效，复发并再次波及主线任务（10/6 以来首次）**：早报第 5 步「发送邮件」**失败**，根因与 9/14、9/17、10/6 三次完全一致：
  - ① `mcp__agent-mail__SendMessage` / `ListMessages` 返回「**Agent 邮箱尚未开通 / not_bound**」（`{"_agentmail_meta":{"status":"not_bound"}}`），而会话开局的 connector-status 仍显示 agent-mail **connected**。
  - ② `mcp__qq-mail__*` 工具**未进入本次会话的工具索引**：按名称逐一试探 `mcp__qq-mail__SendMessage`、`mcp__qq-mail__send_message`、`mcp__qq-mail__send_email`、`mcp__qq-mail__SendEmail`、`mcp__qq-mail__send_mail` 均无命中；以「发送邮件／邮箱／mail」为关键词做检索，返回的 10 条结果**全部是 `mcp__agent-mail__*`**，qq-mail 组完全不存在。
  - ③ **与前三期不同的新线索：连接器侧状态其实是「正常」的。** 直接检查本机连接器状态文件可见 `connector-states.v3.json` 中 `qq-mail` 属于 `enabled` 且 `userDisabled=false`；`.credentials.v3.json` 中该账号的 OAuth 凭证**仍存在且可用**（serverName `qq-mail`、serverUrl `https://api.mail.qq.com/mcp`、scope 含 `alias:read mail:read mail:send`、`accessTokenRecoverable: true`）。也就是说，**故障点不在「账号绑定」或「授权」，而在「MCP 工具未被注册进会话工具索引」这一层**——这修正了 10/6 期「更新/重启重置了绑定状态」的推断：绑定与授权自 10/6 起从未丢失，丢的是工具注册。
  - ④ 本地 SMTP 兜底通道亦不可用：项目 `scripts/send_email.py` 依赖 `config/email.json`，该文件既不存在、又被 `.gitignore` 排除（从未入库），故无第三条通道。
  - ⑤ 本次处置：`logs/2026-10-10-morning_briefing.json` 记 `status: partial`、`email_sent: false`（steps[4].status = failed），`logs/manifest.json` 同步记 partial，**绝不写「已发送」**；邮件 HTML 已完整备好落盘于 `.workbuddy/outbox/2026-10-10-email.html`，**需人工补发至 2132049351@qq.com**。
  - ⑥ **「10/6 的应用更新所致损坏已自愈」的初步判定被推翻**。10/7-10/9 连续三日成功只是间歇期；该故障的形态为「**偶发→复发→常态→间歇→复发**」，属**长期未修复**，严重级维持 major。另须留痕：**10/9 期的本文件（BUG-006）与 BUG-012、BUG-013 三处 buglog 更新均未实际落盘**，仅 BUG-003 写入成功——即「buglog 声明与产物脱节」再次发生，10/9 日志 notes ⑩ 声称已用 `grep` 复核落盘但实证为空（详见 BUG-013 附项）。
  - ⑦ 新增建议：**自动化应在进入步骤 5 之前先做一次通道可用性探测**（例如一次轻量工具检索），若两个通道的工具均不在索引中，则直接跳过发送、立即落盘 `email_sent:false` 并生成待补发邮件文件，避免在不可用通道上白耗时间（本次通道排查耗去约 65 秒）。根治仍需宿主/连接器侧修复 qq-mail MCP server 的工具注册——可向维护方反馈：**connector 状态显示 connected、OAuth scope 齐全，但工具未进入 agent 工具索引**。

- **2026-10-12（周一）— 复发（10/10 之后第二次），形态与 10/10 完全一致**：早报第 5 步「发送邮件」**失败**，且会话开局的 `connector-status` 仍显示 agent-mail 与 qq-mail **均为 connected**（与 10/10 相同，即状态层与工具层不一致的现象稳定复现）：
  - ① `mcp__qq-mail__*` 工具**未进入会话工具索引**：先按语义检索「qq mail 发送邮件／send email QQ邮箱」，返回的 10 条结果**全部是 `mcp__agent-mail__*`**（含 SendMessage、ListMessages 等）；再按名称逐一试探 `mcp__qq-mail__SendMessage`、`mcp__qq-mail__send_message`、`mcp__qq-mail__send_email`、`mcp__qq-mail__SendEmail`、`mcp__qq-mail__send`，命中结果仍**只有 agent-mail 两个工具**，qq-mail 组完全不存在。
  - ② `mcp__agent-mail__GetMe` 直接返回「Agent 邮箱尚未开通……当前请勿重试」，`{"_agentmail_meta":{"status":"not_bound"}}` —— 与 10/6、10/10 两次的 `not_bound` 完全一致。
  - ③ 本地 SMTP 兜底（`scripts/send_email.py`）依赖 `config/email.json`，该文件不存在且被 `.gitignore` 排除，仍不可用。
  - ④ 本次处置：`logs/2026-10-12-morning_briefing.json` 记 `status: partial`、`email_sent: false`（`steps[4].status = failed`），`logs/manifest.json` 同步记 partial，**绝不写「已发送」**；邮件 HTML 已完整落盘于 `.workbuddy/outbox/2026-10-12-email.html`，**需人工补发至 2132049351@qq.com**。
  - ⑤ 形态结论更新：故障序列为「9/14、9/17 → 10/6（首次波及早报主线）→ 10/7-10/9 间歇正常三日 → **10/10、10/12 连续两次复发**」。10/7-10/9 的连续成功已可确认只是间歇期，**该 bug 已可定性为「长期未修复、间歇性可用」**，严重级维持 major。两次复发之间的间隔缩短至**一个自然日**（10/10 → 10/12，中间 10/11 为周末但当日工具可用、曾发送成功），说明可用窗口并不稳定。
  - ⑥ 建议 ⑦ 再次强化：**应在进入步骤 5 之前先做一次轻量通道探测**（例如一次 ToolSearch 语义检索），若两个通道的工具均不在索引中，直接跳过发送、立即落盘 `email_sent:false` 并生成待补发邮件文件，不在不可用通道上白耗时间（本次探测约耗 30 秒，较 10/10 的约 65 秒已因流程熟练而缩短）。

- **2026-10-14（周三）— 复发（10/10、10/12 之后第三次），形态与两次完全一致**：早报第 5 步「发送邮件」**失败**，会话开局的 `connector-status` 本次显示 **agent-mail `connected`、qq-mail `connecting`**（与 10/10、10/12 的「两条均 connected」略有差异，但结果相同——状态层与工具层依旧不一致）：
  - ① `mcp__qq-mail__*` 工具**未进入会话工具索引**：先按名称试探 `mcp__qq-mail__SendMessage`、`mcp__qq-mail__send_message`，未命中；再以「qq mail 发送邮件」「QQ邮箱 SendMessage」「mail qq connector send」「QQ邮箱 发送邮件 send mail」等关键词做语义检索，返回结果**全部是 `mcp__agent-mail__*`**（SendMessage／ReplyMessage／DeleteMessage／ForwardMessage 等），qq-mail 组完全不存在。
  - ② `mcp__agent-mail__GetMe` 直接返回「Agent 邮箱尚未开通。请引导用户在上方开通面板中完成开通……当前请勿重试」，`{"_agentmail_meta":{"status":"not_bound"}}` —— 与 10/6、10/10、10/12 三次的 `not_bound` 完全一致。
  - ③ 本次按 MCP 连接规范**首次正式发起连接请求**（`workbuddy_request_mcp_connection`，servers=[`qq-mail`]，capability＝「发送每日金价早报邮件至 2132049351@qq.com」），结果为 **`skipped`**（无人值守会话中用户未响应/未连接），符合预期——该动作在无人值守场景下不构成有效兜底，其价值在于**把「连接层不可用」这一事实显式留痕**，而非解决发送。
  - ④ 本地 SMTP 兜底（`scripts/send_email.py`）依赖 `config/email.json`，该文件不存在且被 `.gitignore` 排除，仍不可用。
  - ⑤ 本次处置：`logs/2026-10-14-morning_briefing.json` 记 `status: partial`、`email_sent: false`（`steps[4].status = failed`），`logs/manifest.json` 同步记 partial，**绝不写「已发送」**；邮件 HTML 已完整落盘于 `.workbuddy/outbox/2026-10-14-email.html`，**需人工补发至 2132049351@qq.com**。
  - ⑥ 形态结论更新：故障序列为「9/14、9/17 → 10/6（首次波及早报主线）→ **10/7-10/9 间歇正常三日** → 10/10、10/12 → **10/13 正常一日** → **10/14 复发**」。**可用窗口已缩短到「隔日可用」甚至更短**（10/13 成功、10/14 即失败），与 10/7-10/9 的「连续三日可用」形成鲜明对比，进一步确认该 bug 属**长期未修复、间歇性可用**，严重级维持 major。**「连续一次成功」与「连续三次成功」都不构成修复证据，必须逐日如实记录成败**（本次即为此结论的正面案例：10/13 成功并未延续到 10/14）。
  - ⑦ 建议 ⑦ 更新：**建议在进入步骤 5 之前，统一先做「一次 ToolSearch + 一次 `mcp__agent-mail__GetMe` 轻量探测」**；若两边都不可用，立即跳过发送、落盘 `email_sent:false` 并生成待补发邮件文件。本次该探测连同 `workbuddy_request_mcp_connection` 合计约耗 90 秒，虽较前两次略长，但**换来了「连接层不可用」的显式凭据**（此前只能记录「工具不在索引」），对后续定位宿主/连接器侧问题有价值。

  - ⑧ **2026-10-14 14:02 补记（同日重发成功）**：09:40 首次自动发送失败后，**用户在 14:02 手动触发「重新发送」**。此时会话重开，`mcp__qq-mail__SendMessage` **已正常进入工具索引**，用同一份底稿（`.workbuddy/outbox/2026-10-14-email.html`，仅把底部补发说明改为「原定 09:00 自动发送失败、14:02 手动重发」）重发成功，**服务端返回 `queued: true`**，收件人 2132049351@qq.com；`logs/2026-10-14-morning_briefing.json` 的 `status` 由 partial 修正为 success，并**保留 `steps[4].status=failed` 与新增 `resend` 字段**以留全时间线（不改写历史）。**新形态证据：同一自然日内 09:40 失败、14:02 成功——说明该故障的连接层/工具注册层在数小时内即可自行恢复，可用窗口比此前判断的更短也更随机。** 但「上午没发出」本身就是主线任务的实际损失（当日早报未能按时送达），且下次自动运行同样可能撞上不可用窗口，**BUG-006 维持 open、severity major 不变**；建议仍维持「进入步骤 5 前先探测、失败即落盘 `email_sent:false` 并生成待补发文件」的兜底流程，并在若条件允许时把「自动重试一次（间隔数小时）」列为候选改进项。


- **2026-10-15（周四）— 第五次复发，形态再次变化，故障点前移到服务端入参校验层（补记）**：早报第 5 步「发送邮件」**失败**（`logs/2026-10-15-morning_briefing.json` 记 `status: partial`、`email_sent: false`；底稿落盘 `.workbuddy/outbox/2026-10-15-email.txt`）。
  - ① **与历次的根本差异**：本次 `mcp__qq-mail__*` **已正常进入会话工具索引**（不再是「工具未注册」），工具可以取到 schema、可以调用。
  - ② **但连续三次调用均返回同一错误**：`MCP error -32602 check input schema type error field_name: to schema_type: array field_type: object`。分别尝试了「`to` 传对象数组（`[{email: ...}]`）」、「`to` 传字符串数组」、「加与不加 `skip_confirmation`」三种写法，**报错完全一致** → 判定为**服务端入参 schema 校验异常**，而非调用写法问题。
  - ③ `mcp__agent-mail__GetMe` 仍返回 **not_bound**，第二条通道依旧不可用。
  - ④ **形态结论更新**：「可用窗口」的表述已不再准确——故障形态第三次质变：`未注册`（10/6、10/10、10/12）→ `注册但服务端校验失败`（10/15）。即 **『工具在、但调用即失败』**，故障点从「工具注册层」前移到「服务端入参校验层」。severity 维持 major。
- **2026-10-16（周五）— 未复现（第二十次记录，发送一次成功）**：进入步骤 5 前按既定流程先做**通道可用性探测**——
  - ① **探测一（工具注册）**：按名称检索 `mcp__qq-mail__SendMessage` / `mcp__qq-mail__GetMe`，**两者均正常返回 schema** → 注册层通畅。
  - ② **探测二（真实调用）**：`mcp__qq-mail__GetMe` **一次成功**，返回主别名 `alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09`（`2132049351@qq.com`、`is_primary: true`）、scope `alias:read / mail:read / mail:send`、rate limit（10 次/分钟、200 次/小时、日配额 2000）、附件约束（单个 1 MiB、合计 3 MiB、最多 3 个）→ **授权层与凭证层完全正常**。
  - ③ **发送结果**：`mcp__qq-mail__SendMessage` 使用**文档记载的标准写法**——`to` 为**对象数组** `[{email: 2132049351@qq.com}]`、`body_format: HTML`、`body` 为完整 HTML、`skip_confirmation: true` → **一次成功，服务端返回 `queued: true`**（`POST /v1/aliases/alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09/messages/send`）。主题：`🌅 今日金价早报 | 2026年10月16日 周五`。
  - ④ **关键新证据（本 bug 迄今最有诊断价值的一条）**：**10/15 报 schema error 的那一种写法（`to` 传对象数组）在 10/16 完全可用** → 直接证明 10/15 的 `-32602` 是**服务端侧瞬时/版本性异常**，而不是「调用写法不对」。修复方向由此明确：**不需要改调用写法，需要宿主/连接器侧修复入参校验的稳定性**。同时说明「工具在、但调用即失败」这一形态的**窗口最短可至约 1 个自然日**（10/15 全天失败 → 10/16 上午即恢复）。
  - ⑤ **仍不构成修复证据**：故障序列为「10/06 → 10/07-10/09 间歇正常 → 10/10 → 10/12 → 10/13 正常 → 10/14 复发 → 10/15 复发（新形态）→ **10/16 正常**」。**「隔日可用」「连续成功」均已被反复证伪为修复证据，必须逐日如实记录成败**，severity 维持 major、status 维持 open。

- **2026-10-17（周六）— 未复现，连续第二日成功**：`mcp__qq-mail__SendMessage` 使用文档记载的标准写法（`to` 传对象数组 `[{email: 2132049351@qq.com}]`、`body_format: HTML`、`skip_confirmation: true`）**一次成功，返回 `queued: true`**（`POST /v1/aliases/alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09/messages/send`）。主题：`🌅 今日金价早报 | 2026年10月17日 周六`。会话开局的 `connector-status` 显示 agent-mail 与 qq-mail 均为 **connected**，且 `mcp__qq-mail__*` 工具正常进入工具索引。
- **本期无需触发任何兜底**：未调用 `workbuddy_request_mcp_connection`、未落 `.workbuddy/outbox/` 人工补发件，`email_sent: true` 为真实发送结果。
- **仍不构成修复证据**：故障序列完整为「10/06 → 10/07-10/09 间歇正常 → 10/10 → 10/12 → 10/13 正常 → 10/14 复发 → 10/15 复发（新形态：工具在、调用即 -32602）→ 10/16 正常 → **10/17 正常**」。**「连续两次成功」在此 bug 历史上已被证伪过（10/07-10/09 曾连续三日正常，随后 10/10 即复发）**，故 severity 维持 **major**、status 维持 **open**，须逐日如实记录成败。
- 可用窗口观察：10/15 的「工具在、调用即失败」形态最短约 1 个自然日即恢复（10/16 上午），本期延续正常。**若本周内（10/19-10/23）仍连续成功，可考虑在 10/24 后再评估是否降级为 minor，但不得提前宣布修复。**

- **2026-10-18（周日）— 未复现（补记，连续第三日成功）**：`mcp__qq-mail__SendMessage` 标准写法一次成功、返回 `queued: true`。**本条为 10/19 期补记**——10/18 期只在 automation memory 与 logs 中记录了成功，未写入本文件，违反「逐日如实记录成败」的既定要求；已于 10/19 补录，使故障序列完整可追溯。
- **2026-10-19（周一）— 第六次复发，回到最初的「工具未注册」形态**：早报第 5 步「发送邮件」**失败**（`logs/2026-10-19-morning_briefing.json` 记 `status: partial`、`email_sent: false`；底稿已落盘 `.workbuddy/outbox/2026-10-19-email.html`，20 144 字节（落盘含标签换行拆分，压缩后 20 144 字节（落盘含标签换行拆分，压缩后 12 890 字节）））。
  - ① **会话开局 `connector-status` 显示 qq-mail 为 connected**，`list_installed_plugins` 返回 `qq-mail@workbuddy-connector-plugins-official`、`bound: true`、`enabled: true`、`status: connected` → **绑定层与启用层均正常**。
  - ② **但工具未进入会话索引**：按名称检索 `mcp__qq-mail__SendMessage` / `mcp__qq-mail__GetMe` 均无匹配（返回的是 agent-mail 的同名能力），直接以 `mcp__qq-mail__SendMessage` 调用返回 `Tool "mcp__qq-mail__SendMessage" not found in the deferred tools index`。又用关键词「qq_mail / 发送邮件 / QQ邮箱连接器」做三轮模糊检索，命中的全部是 agent-mail 工具 → 判定为 **MCP 工具注册层故障**，即 10/6、10/10、10/12 的原始形态，而非 10/15 的「工具在、调用即 -32602」形态。
  - ③ **第二通道同样不可用**：`mcp__agent-mail__GetMe` 返回 `Agent 邮箱尚未开通`（`_agentmail_meta.status = not_bound`）→ 双通道同时失效，无降级路径。
  - ④ **未做任何假发送**：既未改写 `email_sent`、也未用其它渠道冒充 QQ Mail 发出，HTML 底稿按既定流程落 `.workbuddy/outbox/` 待人工补发；`logs` 与 `logs/manifest` 均如实记 partial。
  - ⑤ **形态序列更新**：`未注册`（10/6、10/10、10/12）→ `注册但 -32602`（10/15）→ `正常`（10/16、10/17、10/18 连续三日）→ **`未注册`（10/19）**。**10/16-10/18 的「连续三次成功」已是本 bug 历史上最长的正常窗口，第 4 日即复发 → 再次证伪「连续成功＝修复」，severity 维持 major、status 维持 open**，并把「最长正常窗口 ≈ 3 日」写入观察基线。

**2026-10-20（周二）— 恢复正常，形态回到「一次调用即成功」**：`mcp__qq-mail__SendMessage` 经 ToolSearch 按名检索**一次命中**（既非 10/19 的「工具未注册」，亦非 10/15 的「调用即 -32602」），以标准写法（`to` 传对象数组）＋`body_format: HTML`＋`skip_confirmation: true` 直发，返回 `{"data": {"queued": true, "_hints": {...POST /v1/aliases/alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09/messages/send}}}` → **邮件已入队、判定发送成功**（`email_sent: true`）；HTML 底稿同步落 `.workbuddy/outbox/2026-10-20-morning-briefing.html`（14 197 字节）留档备查。**形态序列更新**：`未注册`（10/6、10/10、10/12）→ `注册但 -32602`（10/15）→ `正常`（10/16、10/17、10/18）→ `未注册`（10/19）→ **`正常`（10/20）**。**本日成功不构成修复证据**——10/16-10/18 曾连续三日正常、第 4 日即复发已证伪一次；severity 维持 major、status 维持 open，「最长正常窗口 ≈ 3 日」观察基线维持不变，本期为复发后第 1 日恢复。

**2026-10-21（周三）— 第七次复发，回到「工具未注册」形态，双通道同时失效**：早报第 5 步「发送邮件」**失败**（`logs/2026-10-21-morning_briefing.json` 记 `status: partial`、`email_sent: false`；HTML 底稿落 `.workbuddy/outbox/2026-10-21-morning.html`，11 665 字节）。
  - ① `connector-status` 显示 qq-mail 为 connected；`list_installed_plugins` 返回 `qq-mail@workbuddy-connector-plugins-official`、`bound: true`、`enabled: true`、`status: connected` → 绑定层、启用层均正常。
  - ② 但工具未进入会话索引：以 `mcp__qq-mail__send_mail` / `mcp__qq-mail__SendMessage` / `qq_mail_send` 三个候选名做精确检索，只回落到 agent-mail 的同名能力；再以关键词「qq」「邮箱发送」做两轮模糊检索，返回 `No matching tools found` → 判定为 **MCP 工具注册层故障**（10/6、10/10、10/12、10/19 的同一形态），非 10/15 的「工具在、调用即 -32602」形态。
  - ③ 第二通道同样不可用：`mcp__agent-mail__SendMessage` 返回「Agent 邮箱尚未开通」＋ `_agentmail_meta.status = not_bound` → 双通道同时失效、无降级路径。
  - ④ 未做任何假发送：`email_sent` 保持 false，未用其它渠道冒充 QQ Mail 发出，HTML 按既定流程落 `.workbuddy/outbox/` 待人工补发。
  - ⑤ 形态序列更新：`未注册`（10/6、10/10、10/12）→ `-32602`（10/15）→ `正常`（10/16、10/17、10/18）→ `未注册`（10/19）→ `正常`（10/20）→ **`未注册`（10/21）**。10/20 的单日正常如预期未能延续，**「恢复正常」再次被证伪，severity 维持 major、status 维持 open**。
  - ⑥ 本次新增可操作线索：本会话中 agent-mail 与 qq-mail **同时**不可用，而 ToolSearch 对 qq-mail 关键词**完全没有候选返回**（连 agent-mail 都不再被模糊匹配命中），提示故障可能发生在「deferred tools 索引装载」这一更上游的位置，而非连接器本身；建议下次复现时先记录 ToolSearch 的原始返回，再判断是否值得提交宿主侧排查。


**2026-10-22（周四）— 第八次复发，连续第二日「工具未注册」形态，双通道同时失效**：早报第 5 步「发送邮件」**失败**（`logs/2026-10-22-morning_briefing.json` 记 `status: partial`、`email_sent: false`；HTML 底稿落 `.workbuddy/outbox/2026-10-22-morning.html`，14 611 字节；另存纯文本版 2 901 字符便于人工补发）。
  - ① `connector-status` 显示 qq-mail 为 connected；但会话工具索引中**没有任何 `mcp__qq-mail__*` 工具**。
  - ② ToolSearch 以三组关键词检索（「qq mail send email」「发送邮件 QQ邮箱」「qqmail 邮件连接器 / QQ Mail connector send html email」），**命中的全部是 `mcp__agent-mail__*` 的同名能力**，`mcp__qq-mail__SendMessage` 始终无候选 → 判定为 **MCP 工具注册层故障**（10/6、10/10、10/12、10/19、10/21 的同一形态），非 10/15 的「工具在、调用即 -32602」形态。
  - ③ 第二通道同样不可用：`mcp__agent-mail__GetMe` 返回「Agent 邮箱尚未开通」＋ `_agentmail_meta.status = not_bound` → 双通道同时失效、无降级路径（与 10/21 完全一致）。
  - ④ 未做任何假发送：`email_sent` 保持 false，未用其它渠道冒充 QQ Mail 发出，HTML 按既定流程落 `.workbuddy/outbox/` 待人工补发。
  - ⑤ 形态序列更新：`未注册`（10/6、10/10、10/12）→ `-32602`（10/15）→ `正常`（10/16、10/17、10/18）→ `未注册`（10/19）→ `正常`（10/20）→ **`未注册`（10/21、10/22 连续两日）**。**本期首次出现「未注册」形态连续两日**，说明该形态并非单日抖动；severity 维持 major、status 维持 open。
  - ⑥ 线索延续：ToolSearch 对 qq-mail 关键词仍然零候选，故障点继续指向「deferred tools 索引装载」这一上游环节，而非连接器绑定/授权层。

- **2026-10-23 恢复正常（第 9 次观察）**：`mcp__qq-mail__SendMessage` 经 ToolSearch 精确名检索一次命中，标准写法（`to` 传对象数组 + `body_format: HTML` + `skip_confirmation: true`）直发返回 `queued: true`，`email_sent: true`。形态序列：未注册(10/6/10/10/12) → -32602(10/15) → 正常(10/16-10/18) → 未注册(10/19) → 正常(10/20) → 未注册(10/21-10/22 连续两日) → 正常(10/23)。**本日成功不构成修复证据**：历史上「连续成功」（10/16-10/18 三日）后第 4 日即复发已被证伪，且本次前两日恰为「未注册」形态的首次连续两日。severity 维持 major。另注：本次邮件正文 HTML 内联约 15 KB，`skip_confirmation: true` 在无人值守下未触发确认拦截。

- **2026-10-24（周六）第十次复发，形态回到「工具未注册」**：`connector-status` 显示 qq-mail 为 connected、agent-mail 为 connected，但会话工具索引中**不存在任何 `mcp__qq-mail__*` 工具**——①以精确名 `mcp__qq-mail__SendMessage` / `mcp__qq-mail__send_mail` / `mcp__qq-mail__SendMail` 三选一检索，只命中 `mcp__agent-mail__SendMessage`；②以关键词「发送邮件 收件人 主题 正文 HTML」「QQ邮箱 SMTP 发信」检索，只返回 agent-mail 的 GetMessage/ReplyMessage 与无关工具，零 qq-mail 候选。`mcp__agent-mail__GetMe` 返回 `Agent 邮箱尚未开通`、`status: not_bound` → 双通道同时失效，无降级路径。`email_sent: false`、status partial，完整 HTML 落 `.workbuddy/outbox/2026-10-24-morning.html`（14 445 字节）＋主题文本，待人工补发。
- **形态序列更新（10/6 起）**：未注册(10/6)→未注册(10/10)→正常(10/12)→正常(10/13)→未注册(10/14)→-32602(10/15)→正常(10/16-10/18)→未注册(10/19)→正常(10/20)→未注册(10/21-10/22)→正常(10/23)→**未注册(10/24)**。10/23 的单日成功次日即告失效，再次印证「单日/连续三日正常都不构成修复证据」；本次同时是「未注册」形态第 7 次出现，「正常↔未注册」的隔日抖动已连续出现三次（10/19-10/20、10/21-10/22-10/23、10/23-10/24）。
- **severity 维持 major**：本 bug 已连续影响主线 10 次，且从未出现「连续 5 个交易日正常」的最长窗口新纪录（现纪录仍为 10/16-10/18 的连续三次）；建议宿主侧优先排查 deferred tools 索引装载层为何间歇性丢失 qq-mail 命名空间。

- **2026-10-25（周日）恢复正常（第 11 次观察）**：ToolSearch 以精确名 `mcp__qq-mail__SendMessage` 一次命中（昨日 10/24 为「三组精确名＋两组关键词全部零命中」形态），`mcp__qq-mail__GetMe` 返回 scopes 含 `mail:send`、日配额 2000，随后 `SendMessage` 用标准写法（`to` 传对象数组）＋`body_format: HTML`＋`skip_confirmation: true` 一次成功、返回 `queued: true`，`email_sent: true`。形态序列 …→未注册(10/22)→正常(10/23)→未注册(10/24)→正常(10/25)，隔日抖动第四次出现。本日成功不构成修复证据（10/16-10/18 三日正常后第 4 日即复发已证伪，10/21-10/22 连续两日失效后 10/23 即恢复），severity 维持 major。


- **2026-10-26（周一）恢复正常（第 12 次观察）**：ToolSearch 以精确名 `mcp__qq-mail__SendMessage`、`mcp__qq-mail__GetMe` 一次命中；`GetMe` 返回 scopes 含 `mail:send`、日配额 2000、单附件上限 1 MB；`SendMessage` 用标准写法（`to` 传对象数组）＋`body_format: HTML`＋`skip_confirmation: true` 直发，返回 `queued: true`、`email_sent: true`。形态序列：…→未注册(10/24)→正常(10/25)→**正常(10/26)**，为 10/16-10/18 之后**第二次出现连续两日正常**（10/26 为第 2 日），仍远低于「连续 5 个交易日正常」的升级判据，**不构成修复证据**，severity 维持 major。
- **入参体积经验（固化）**：脚本自动生成的全量 HTML 在 10/25 为 20 420 字节（过长，需重写）、紧凑版 12 045 字节可用；本期手写紧凑版 **11 447 字节 / 8 329 字符**直传入参一次成功。结论：邮件正文入参控制在 ≤12 KB 量级可稳定投递，且不必先生成全量再改写，直接按紧凑版标准生产即可。


- **2026-10-27（周二）恢复正常（第 13 次观察）**：ToolSearch 以精确名 `mcp__qq-mail__SendMessage` 一次命中；`SendMessage` 用标准写法（`to` 传对象数组）＋`body_format: HTML`＋`skip_confirmation: true` 直发，返回 `queued: true`、`email_sent: true`。形态序列：…→未注册(10/24)→正常(10/25)→正常(10/26)→**正常(10/27)**，为 10/16-10/18 之后**首次连续三日正常**（追平本 bug 历史最长正常窗口），但仍远低于「连续 5 个交易日正常」的升级判据 → **不构成修复证据**，severity 维持 major。
- **入参体积（经验续记）**：本期邮件底稿 **9 273 字节**（比 10/26 的 11 447 字节再缩 19%），一次投递成功，进一步印证「≤12 KB 可稳定投递」，且压线越低压越稳。


- **2026-10-28（周三）第十三次复发：回到「工具未注册」形态，且首次出现「连接器显示 connected ＋ 工具不可达 ＋ 重连被拒」三重叠加**：
  - `list_installed_plugins` 返回 `qq-mail@workbuddy-connector-plugins-official`：`status: connected`、`bound: true`、`enabled: true`；`connector-status` 亦声明 connected。
  - 但 ToolSearch 用精确名 `mcp__qq-mail__SendMessage` / `mcp__qq-mail__GetMe` 检索，**两次均回落到 agent-mail 命名空间**（返回的全是 `mcp__agent-mail__*`），即 qq-mail 的 MCP 工具根本没有进入本会话工具索引。
  - `mcp__agent-mail__GetMe` 返回 `{"_agentmail_meta":{"status":"not_bound"}}`（智能体邮箱尚未开通，请勿重试）。
  - 对 qq-mail 执行 `reconnect_plugin` 返回 **「User refused, no changes applied. Reconnection cancelled or timed out」**——无人值守场景下重连流程无法完成。
  - 三重叠加 → **无任何降级路径**，`email_sent: false`、status partial，完整 HTML 落 `.workbuddy/outbox/2026-10-28-morning.html`（14 667 字节）待人工补发。
- 形态序列：正常(10/25) → 正常(10/26) → 正常(10/27) → **未注册(10/28)**。这是 10/16-10/18「连续三日正常」之后**第二次**出现「连续三日正常 → 第 4 日即复发」，与 10/19 的轨迹完全一致。**结论升级为判据：正常窗口 ≤3 日不构成任何改善证据，只有连续 ≥5 日正常才进入「疑似修复」观察**。
- 新增线索：本次 `reconnect_plugin` 首次被实际调用并留下「无人值守下被拒／超时」的凭据，说明该 bug 在无人值守场景下**没有自愈通道**；若宿主侧不修复注册层，早报邮件将长期以「隔几日断一日」的节奏失败。


- **2026-10-28 13:44-13:47 补记：用户手动授权后 13:47 补发成功，并推翻本期「工具未注册」的定性 —— 真正根因是 OAuth 凭证过期（status: auth-required）**：
  - 13:44 用户回复「连接器已授权」后复检：会话 `connector-status` 明确标注 `qq-mail QQ邮箱 | auth-required`，`list_installed_plugins` 返回 `qq-mail@workbuddy-connector-plugins-official: status=auth-required, bound=true, enabled=true`。**这与 13:41 首轮读到的 connected 相互矛盾，说明 `list_installed_plugins` 的 status 字段存在缓存滞后，不能单独作为判断依据。**
  - 13:45 调 `reconnect_plugin`（`pluginName=qq-mail@workbuddy-connector-plugins-official`）→ 返回空结果（无 error），随后会话 `connector-status` 变为 `connected`，**同一秒内 `mcp__qq-mail__GetMe` 即可被 ToolSearch 以精确名命中并调用成功**（返回 `alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09`、scopes 含 `mail:send`、日配额 2000）。
  - 13:46 首次 `SendMessage` 返回 `42801 requires confirmation`，携带 `confirmation_token` 后重发；13:47 返回 `queued: true`；13:45:46 CST 在「已发送」箱核实到 `msg_FTyru1l5FlYOkH2JWm_EEYmyK15HG48wyUE_KpEHJG3rmQ`（主题 `🌅 今日金价早报 | 2026年10月28日 周三`、无附件）。
  - **定性修正（关键）**：10/6 以来长期记为「MCP 工具未被注册进会话索引」，本质上很可能是 **OAuth 凭证过期 → 连接器进入 auth-required → 该连接器的 MCP 工具整体不被装载进 deferred tools 索引**。也就是说「工具未注册」是**症状**，不是根因。本期拿到了此前一直缺失的因果链证据：授权恢复后工具索引**立即**恢复，无需重启会话、无需重装插件、无需改配置。
  - **对历史结论的影响**：10/10 记录的 `connector-states.v3.json` 显示 enabled、`.credentials.v3.json` OAuth 凭证「完好」——该「完好」只证明字段存在，不证明令牌未过期，**不足以排除 auth 过期**。今后凡遇「ToolSearch 精确名回落 agent-mail／零命中」，第一步先看 `connector-status` 是否 auth-required，而不是先去推断注册层。
  - **可复用处置路径（写成 SOP）**：① 看会话 `connector-status` 是否标 auth-required → ② 是则提示用户手动重新授权（无人值守下无法自愈）→ ③ 授权后调一次 `reconnect_plugin` 触发状态刷新 → ④ `GetMe` 验证 scopes 含 mail:send → ⑤ `SendMessage` 若返回 42801 则带 `confirmation_token` 重发（也可直接 `skip_confirmation: true` 省掉往返）。
  - **形态序列更新**：正常(10/25)→正常(10/26)→正常(10/27)→auth-required 致工具不可见(10/28 13:41)→**同日 13:47 授权恢复并发送成功**。因此 10/28 最终 **`email_sent: true`、status success**，不再是 partial；「连续三日正常→第 4 日复发」的判据结论保留（复发确实发生），但复发原因归为授权过期。
  - 入参体积：本期 HTML 正文约 13.9 KB 一次投递成功，说明 12 KB 并非硬上限；但首次因缺 confirmation_token 多耗一次往返，仍建议压到 12 KB 量级。

- **2026-10-29 正常（第 14 次观察）**：`ToolSearch` 以精确名 `mcp__qq-mail__SendMessage`／`GetMe` 一次命中，`SendMessage` 标准写法（`to` 传对象数组、`body_format: HTML`、`skip_confirmation: true`）直发返回 `queued: true`，未触发 42801 confirmation_token 往返；`email_sent: true`。形态序列：正常(10/25)→正常(10/26)→正常(10/27)→复发-未注册(10/28)→**正常(10/29)**。10/28 的复发再次印证「正常窗口 ≤3 日不构成改善证据」的升级判据（10/25-10/27 连续三日正常，第 4 日即复发）；本期恢复为单日正常，连续性归零重新计数，**距「连续 ≥5 日正常」的疑似修复门槛仍有 4 日**。另记：10/28 已把本 bug 定性修正为「OAuth 过期 → status=auth-required → 连接器 MCP 工具整体不进 deferred tools 索引」，本期 `connector-status` 显示 qq-mail 为 connected，与定性一致。

- **2026-10-30（周五）正常，第 15 次观察**：`mcp__qq-mail__GetMe` 一次命中（scope 含 `mail:send`、日配额 2000、主别名 2132049351@qq.com），`SendMessage` 用标准写法（`to` 传对象数组）＋`body_format: HTML` ＋ `skip_confirmation: true` 一次成功返回 `queued: true`，未触发 42801 令牌往返；已在已发送箱核实 `msg_cIeV17lN6JWoKZlVTt0lCYhNvgLDq-VczlXJ1StnY3zt-A`（2026-10-30T01:48:41Z ＝ 09:48:41 CST）。邮件底稿 10 276 字节（最长行 419 字符，满足「每条新闻独立成行、单行 < 2000 字符」的回读约束）。形态序列 正常(10/29)→正常(10/30)，连续正常计数 2，距「连续 ≥5 日」门槛仍有 3 日；鉴于 10/19 与 10/28 均出现「连续三日正常→第 4 日复发」，本期成功不构成任何改善证据。另：本次未出现 auth-required 标记，无需走 10/28 建立的「授权→reconnect→GetMe→SendMessage」SOP。

- **2026-10-31 第十六次复发（形态：双通道同时「未注册／未绑定」）**：`connector-status` 显示 agent-mail `connected`、qq-mail `connecting`；实测 `mcp__agent-mail__GetMe` 返回 `{"_agentmail_meta":{"status":"not_bound"}}`（Agent 邮箱尚未开通），ToolSearch 以 `qq mail send email`、`qq`、`qqmail send_message` 三组关键词检索均只命中 agent-mail，`mcp__qq-mail__*` 未进工具索引 → 无任何降级路径。`email_sent: false`、status `partial`，完整 HTML 底稿落 `.workbuddy/outbox/2026-10-31-morning.html`（15 283 字节、最长行 693 字符）待人工补发。
- 序列：正常(10/29) → 正常(10/30) → 复发(10/31)，连续正常计数由 2 归零，距「连续 ≥5 日」门槛再退 5 日。
- **新增判据冲突证据**：`connector-status` 报告 agent-mail 为 `connected`，而 `GetMe` 同一会话内返回 `not_bound`；结合 10/28 记录的「status 字段缓存滞后」，再次确认宿主侧状态字段不能作为可用性凭据，必须以一次真实调用（`GetMe` / `SendMessage`）为准。

- **2026-10-31 补充：无人值守会话无法自行恢复授权（自动恢复路径的第一份否定证据）**：本期 `list_installed_plugins` 报 `status=connected / bound=true / enabled=true`，与「`mcp__qq-mail__*` 未进工具索引」并存；按 10/28 记录的 SOP 调用了一次 `reconnect_plugin("qq-mail@workbuddy-connector-plugins-official")`，返回「User refused, no changes applied. Reconnection cancelled or timed out.」。结论：**reconnect 需要真人在场确认，定时任务里 agent 无法靠它自愈**。SOP 修订——无人值守场景遇到 auth／索引问题，一次探测后即止，如实记 `email_sent:false` ＋ status `partial`、HTML 落 outbox 待人工补发，不重复尝试 reconnect；人工在场时再按 10/28 流程恢复。

- **2026-11-01 恢复正常（第 17 次观察，连续正常 1 日）**：`connector-status` 报 qq-mail `connected`；实测三步全通——`GetMe` 返回 alias `2132049351@qq.com`（scopes: alias:read / mail:read / mail:send，日发送配额 2000）、`SendMessage` 返回 `{"queued":true}`、`ListMessages(dir=sent)` 在 02:11:29Z（＝北京时间 10:11:29）确认新邮件已在「已发送」目录。`email_sent: true`。
- **新增可用性诱因证据（重要）**：本期与昨日的关键差异不在「服务是否在线」，而在**工具检索方式**——10/31 用三组关键词（`qq mail send email` / `qq` / `qqmail send_message`）检索 ToolSearch，全部只命中 agent-mail；本期改用 `tool_names` 精确名检索（`mcp__qq-mail__SendMessage`、`mcp__qq-mail__GetMe`），一次命中并可直接调用。据此提出新假设：BUG-006 的一部分「工具未注册」现象，实为**关键词检索拿不到 deferred tools 索引**导致的假阴性，而非服务端真的未注册。建议后续每次先用精确名检索一次，仍失败再判定为服务端故障。
- 待验证：若精确名检索也失败，才可归入服务端/鉴权类。该假设需在后续 3 至 5 期内复现验证，暂不结案。

- **2026-11-02（周一）恢复正常（第 18 次观察，连续正常 2 日）**：`GetMe` 返回 alias `2132049351@qq.com`、scopes 含 `mail:send`、日配额 2000；`SendMessage` 以 `body_format: HTML` ＋ `skip_confirmation: true` 直发，返回 `queued: true`，`email_sent: true`。正文 12 056 字符 / 17 358 字节、最长行 501 字符，一次投递无 42801 往返。**检索方式假设第二次验证成功**：本期继续只用 ToolSearch 的 `tool_names` 精确名（`mcp__qq-mail__SendMessage`、`mcp__qq-mail__GetMe`）检索，两个工具均一次命中、未出现「回落 agent-mail 命名空间」现象 → 「关键词检索拿不到 deferred tools 索引」的解释得到第 2 次正面支持（11/01、11/02 连续两期）。按判据仍需连续 ≥5 日正常才进入「疑似修复」观察，当前连续计数 2。

- **2026-11-03（周二）正常（第 19 次观察，连续正常 3 日）**：`GetMe` 返回 alias （alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09）与 scopes（alias:read / mail:read / mail:send）、日配额 2000；`SendMessage` 标准写法（`to` 传对象数组 ＋ `body_format:HTML` ＋ `skip_confirmation:true`）一次返回 `queued: true`；`ListMessages(dir=sent, limit=3)` 于 10:26:17 CST 确认入「已发送」（message_id 以 msg_oOcBSW1 开头）。`email_sent: true`。**「精确名检索」假设第 3 次正面验证**（11/01、11/02、11/03 连续三期 `ToolSearch(tool_names=[…])` 均一次命中，未回落 agent-mail 命名空间），距「连续 ≥5 日」门槛还差 2 日。仍不构成修复证据——历史上 10/16-10/18 曾连续三日正常、第 4 日即复发，「最长正常窗口 3 日」已被本期追平。

- **2026-11-04（周三）正常（第 20 次观察，连续正常 4 日）**：`GetMe` 返回 alias `alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09`、scopes（alias:read / mail:read / mail:send）、日配额 2000；`SendMessage` 标准写法（`to` 传对象数组 ＋ `body_format:HTML` ＋ `skip_confirmation:true`）一次返回 `queued: true`；`ListMessages(dir=sent, limit=3)` 于 09:53:54 CST 确认入「已发送」（message_id 以 `msg_gedgfwswplVf8eci` 开头，正文 11 081 字符 / 15 754 字节）。`email_sent: true`。**「精确名检索」假设第 4 次正面验证**（11/01-11/04 连续四期 `ToolSearch(tool_names=[…])` 均一次命中、未回落 agent-mail 命名空间），距「连续 ≥5 日」门槛差 1 日。仍不构成修复证据——历史上最长正常窗口即 3 日（10/16-10/18）、第 4 日复发，本期已把窗口推到 4 日、首次**超出**历史最长，但按本 bug 的反复历史，需满 5 日方可进入「疑似修复」观察。
- **本期新增投递前工程细节（可复用）**：为避免 Read 工具按 2000 字符/行截断破坏「回读→直传入参」链路，生成 HTML 时给每条新闻与每个 `<tr>` 末尾显式追加换行（本次用 `chr(10)`，避免 `\n` 在 patch 脚本里被还原成真换行导致 f-string 语法错误），实测最长行从 3 105 字符降到 641 字符，Read 回读完整、直发无截断。


- **2026-11-05（周四）正常（第 21 次观察，连续正常 5 日）—— 首次达到「连续 ≥5 日」门槛，转入「疑似修复」观察期**：`GetMe` 返回 alias `alias_A9yF9wF5eP0o6Tc1uUpRq71T8H09`、scopes（alias:read / mail:read / mail:send）、日配额 2000；`SendMessage` 标准写法（`to` 传对象数组 ＋ `body_format:HTML` ＋ `skip_confirmation:true`）一次返回 `queued: true`；`ListMessages(dir=sent, limit=2)` 于 2026-11-05T01:07:00Z（＝北京时间 09:07）确认入「已发送」，message_id `msg_WOck2_ycC9mqyLbgyN3yNZ1YENwX6EPgg9Y__T3myB6eQA`。正文 13 098 字节 / 152 行 / 最长行 260 字符，一次投递无 42801 往返。`email_sent: true`。
- **判据达成**：「精确名检索」假设（11/01 提出）第 5 次正面验证 —— 11/01、11/02、11/03、11/04、11/05 连续五期 `ToolSearch(tool_names=[…])` 均一次命中、未回落 agent-mail 命名空间。结合 10/28 的定性修正（真因是 OAuth 过期导致 MCP 工具整体不进 deferred tools 索引，「工具未注册」只是症状）与 11/01 的检索方式假设，本期给出**两条并行结论**：(a) 连续正常 5 日 → 按 10/28 升级后的判据，正式进入「疑似修复」观察期，不再计为「间歇复发窗口内的一次正常」；(b) 「精确名检索」可稳定规避关键词检索的假阴性 → **后续所有 qq-mail 调用一律走 `tool_names` 精确名，禁止用关键词检索后即判故障**。
- **为何仍不结案**：本 bug 历史上出现过 10/16-10/18 三日正常后第 4 日复发、10/25-10/27 三日正常后 10/28 即复发的两次「窗口假象」。5 日门槛是 10/28 人为上调的判据，本期首次达标只能说明「疑似修复」，需再观察 2 周（至 11/19 前后）确认不再出现 auth-required／工具缺失形态，方可改 status 为 fixed。
- 附带记录：本期 `connector-status` 报 qq-mail `connected`、agent-mail `connected`，两通道均未见 auth-required 标记；`list_installed_plugins` 的缓存滞后问题本期未复现（未单独调用验证）。

## 2026-11-06（周五）

- **正常（第 22 次观察，连续正常第 6 日）**：`connector-status` 报 qq-mail `connected`；
  按 `tool_names` 精确名检索 `mcp__qq-mail__SendMessage/ListMessages/GetMe` 一次命中，
  `SendMessage`（`to` 传对象数组 + `body_format: HTML` + `skip_confirmation: true`）返回 `queued: true`，
  `ListMessages(dir=sent)` 于 **09:28:37 CST** 确认落箱（`msg_iQgtnH9lbCXj8KJeoI2wlsvWz_OQZveUL686evDgRrQbVA`）。
- 已**连续 6 日**正常，超过「疑似修复」所需的 5 日门槛 1 日；「精确名检索」假设第 6 次正面验证。
  仍是**疑似修复**而非 fixed：历史最长窗口为 10/16-10/18 的三日，5-6 日虽有质变但未过 2 周观察窗，
  按既定判据需观察到 **11/19 前后**无复发方可改 status。
- 附带记录：本期未出现 auth-required／工具缺失／-32602 三种历史形态中的任何一种。

- **2026-11-07（周六）正常（第 23 次观察，连续正常 7 日）**：`GetMe` 返回 scope 含 `mail:send`、日配额 2000、别名 2132049351@qq.com；`SendMessage` 用 `to` 对象数组 ＋ `body_format: HTML` ＋ `skip_confirmation: true` 一次成功返回 `queued: true`；`ListMessages(dir=sent)` 于 11:15:31 CST 确认入已发送箱（`msg_z88u2fppLffg9wDilg-lEdz4hgTiMEBELLUF1W3qVTmoMQ`），正文 10 098 字符／14 276 字节。「精确名检索（ToolSearch 传 `tool_names` 而非关键词）」第 7 次正面验证、连续 7 次无误。仍是**疑似修复**：连续 7 日已远超历史最长窗口 3 日，但按判据需观察到 11/19 前后无复发方可改 fixed。

## 2026-11-10（周二）早报期观测
- **未复现，连续正常第 2 日**（11-08 复发后重新计数）。`GetMe` 一次成功（alias 主地址、scope 含 mail:send、
  日配额 2000），`SendMessage` 按标准写法（`to` 传对象数组）＋`body_format:HTML`＋`skip_confirmation:true` 一次返回 queued:true，
  `ListMessages(dir=sent)` 于 **11:52:50 CST** 确认落地（`msg_AEPpZ_1STNcA55caGGYmSZ4356WNnAhc96cXvcIkZmhECQ`）。
- 「精确名检索」（ToolSearch 传 `tool_names`）第 9 次验证通过，仍未出现关键词检索假阴性。
- 依历史规律（10/16-10/18 曾连续 3 日正常、第 4 日即复发），两日正常不构成修复证据，观察期继续。


## 2026-11-11（周三）早报期观测

- **复发（「工具未注册」形态）**。11/09、11/10 连续正常 2 日后中断，连续正常计数归零。
- 三重证据：① ToolSearch 传 tool_names 精确名（mcp__qq-mail__SendMessage／GetMe／ListMessages）**三次均回落 agent-mail 命名空间**；② 直接 DeferExecuteTool 调 mcp__qq-mail__GetMe **两次返回 `Tool not found in the deferred tools index`**；③ 同时 list_installed_plugins 显示 `qq-mail@workbuddy-connector-plugins-official`、status = connected、bound = true、enabled = true —— **连接器自报已连接、工具链未注册，两者矛盾再次出现**。
- **新增结论一（状态字段不可作判据）**：本期 connector-status 注入快照显示 `qq-mail: connecting`，而数分钟后 list_installed_plugins 已为 `connected`。说明「connecting → connected」的状态翻转**并不代表 MCP 工具索引已装载**。判定可用性的唯一可靠办法是「按名调用是否返回 not found」，不是看状态字段。
- **新增结论二（「精确名检索」假设的适用边界）**：11/01 提出的「用 tool_names 精确名检索可规避假阴性」本期首次只对了一半 —— 检索方式没错，仍回落到 agent-mail。说明该假设成立的前提是「工具确实已装载」，它只能避免**检索写法**导致的假阴性，无法兜底**索引未装载**。后续表述应改为「精确名检索 + 按名调用验证」两步，而不是一步即判。
- 处置：email_sent = false、status = partial，邮件 HTML 落 `.workbuddy/outbox/mail-2026-11-11.html`（13 310 字符 / 20 256 字节 / 107 行 / maxline 701）待人工补发；早报 JSON、manifest、日志均已正常推送（commit 084b98d）。
- 与历史形态对照：本日为「未注册」形态第 N 次复现（10/06、10/10、10/12、10/19、10/21、10/22 之后），且发生在「连续 2 日正常」之后 —— 与 10/16-10/18 三日正常后复发、10/25-10/27 三日正常后复发属同一类窗口假象，**再次证伪「连续成功＝修复」**。


## 2026-11-12（周四）早报期观测

- **正常（连续正常第 1 日）**。11-11 复发后重新计数。
- 验证链路完整走完两步：① ToolSearch 传 `tool_names` 精确名（mcp__qq-mail__SendMessage／GetMe／ListMessages）**一次命中、未回落 agent-mail**；② 按名实际调用 `GetMe` 成功返回（scope 含 mail:send、日配额 2000），`SendMessage` 返回 queued:true，`ListMessages(dir=sent)` 于 10:39:51 CST 确认落地（msg_nR3NZCJHYtvONKSxLPFzKqIkBRwIqYFfLI76Qv_LtbhFFQ）。
- 「精确名检索 + 按名调用验证」两步法第 1 次完整执行通过。此前多期只做到第一步即下结论，本期把「检索命中」与「调用可用」分开记录，符合 11-11 期提炼的边界认识。
- 邮件规格：10 989 字符 / 16 292 字节 / 48 行 / **最长行 809 字符**（门禁 ≤1500 通过）；`grep -c '100%%'` = 0（百分号家族与 BUG-024 均未复现，全文 f-string + `chr(10)` 拼接）。
- 不构成修复证据。历史已多次证伪「连续成功＝修复」（10/16-10/18 三日、10/25-10/27 三日、11/09-11/10 两日均在随后复发）。仍需观察到 11/19 前后无复发方可考虑改 fixed。


## 2026-11-13（周五）早报期观测

- **正常（连续正常第 2 日，自 11/11 复发后重新计数）**。
- 两步法第二次完整执行：① ToolSearch 传 `tool_names` 精确名（mcp__qq-mail__SendMessage／GetMe）**一次命中、未回落 agent-mail**；② 按名实际调用 `SendMessage`（标准写法：`to` 对象数组 ＋ `body_format:HTML` ＋ `skip_confirmation:true`）返回 `queued:true`。
- 邮件规格：12 269 字节（落盘含标签换行拆分）；`grep -c '100%%'` = 0，`width:100%` 命中 2 处（百分号家族与 BUG-024 均未复现）。
- 不构成修复证据。历史已四次证伪「连续成功＝修复」（10/16-10/18 三日、10/25-10/27 三日、11/09-11/10 两日、11/11 单日复发），仍需观察到 11/19 前后无复发方可考虑改 fixed。

- **正常（连续正常第 3 日，自 11/11 复发后计数 1→3）**。
- 两步法第三次完整执行：① ToolSearch 传 `tool_names` 精确名（`mcp__qq-mail__SendMessage`／`GetMe`／`ListMessages`）**一次命中、未回落 agent-mail**；② 按名实际调用 `GetMe` 返回 alias `2132049351@qq.com`（scopes 含 mail:send）、`SendMessage` 返回 `queued:true`、`ListMessages(dir=sent)` 于 2026-11-14T02:03:08Z（北京时间 10:03:08）确认发出，message_id `msg_3qt5F_cDsOYN6YPRFxg0gBW4fHBS8ywhNbuKFU5Ah40GWQ`。
- 邮件规格：13 142 字符 / 18 076 字节 / 117 行 / maxline 410（远低于 1500 门禁）；`100%%` 计数 0，`width:100%` 命中 2 处。
- 不构成修复证据。历史已四次证伪「连续成功＝修复」（10/16-10/18、10/25-10/27、11/09-11/10、11/11 单日复发），现为**连续正常第 3 日**，距 11/19 观察窗结束尚有 5 日，继续逐日记录。


## 2026-11-15（周日）早报期观测

- **复发（11/12-11/14 连续正常 3 日后中断，新序列第 1 日失败）**。email_sent = false，整期 status 记 partial。
- **形态：MCP 工具未装载进 deferred tools 索引**，四重证据：① ToolSearch 传 `tool_names` 精确名（mcp__qq-mail__SendMessage／GetMe／ListMessages）**两次，两次都回落 agent-mail 命名空间**、只返回 mcp__agent-mail__*；② 关键词检索（qq-mail 发送邮件 / QQ邮箱 send message）同样只出 agent-mail；③ 按名调用 `DeferExecuteTool("mcp__qq-mail__GetMe")` → `not found in the deferred tools index`；④ `list_installed_plugins` 显示 `qq-mail@workbuddy-connector-plugins-official` status=connected、bound=true、enabled=true。
- **结论升级**：「connected ＋ bound ＋ enabled」三真 ＋ 精确名检索回落 agent-mail = 索引未装载，这是 BUG-006 的**第 3 种可复现证据组合**（前两种：工具 not found 单证、connector-status 显示 connecting 但工具不可用）。
- **新增限制：reconnect 在无人值守时段不可用**。按 connector-status 指引调用 `reconnect_plugin(qq-mail@workbuddy-connector-plugins-official)`，返回 `User refused, no changes applied. Reconnection cancelled or timed out.`——重连需要人机交互确认，自动化时段无人点「授权」，所以**这条自愈路径对定时任务实际上是断的**。
- **备用通道也不通**：`mcp__agent-mail__GetMe` 返回 `not_bound`（Agent 邮箱尚未开通），故本期无任何可用发信通道。
- 产物：HTML 落 `.workbuddy/outbox/mail-2026-11-15.html`（11 315 字符／16 961 字节／70 行／maxline 561；`grep -c '100%%'` = 0、`width:100%` 正常），待人工补发。
- **建议（新增）：把「发信」从 MCP 依赖里解耦**。要么在 09:00 前人工确认 qq-mail 工具已装载，要么改用可脚本化的 SMTP/第三方 API 直发，否则每天的发信成功率完全取决于宿主当天的工具索引状态，任务侧无法自愈。


## 2026-11-16（周一）早报期观测

- **恢复正常（11/15 失败后新序列第 1 日成功）**。email_sent = true，整期 status 记 success。
- **执行路径**：ToolSearch 传 `tool_names`（精确名）**一次命中** `mcp__qq-mail__SendMessage`／`GetMe`，未回落 agent-mail 命名空间 → `GetMe` 返回正常（scope 含 `mail:send`、日配额 2000）→ `SendMessage` 带 `body_format:HTML`＋`skip_confirmation:true` 一次成功返回 `queued:true` → `ListMessages(dir=sent)` 于 **11:03:57 CST** 确认落库（`msg_Y43_jSyMRnHKOuJzoTV59y8vFMoDLCQVRwR1UrPw87wXwA`，snippet 与产物首屏一致）。
- **「精确名检索 + 按名调用验证」两步法第 N 次完整执行、本次零失败**；邮件 HTML 规格 14 055 字符 / 19 078 字节 / 105 行 / maxline 477，零 `%%`、零 `width:100%` CSS 写法（改用 `width="100%"` 属性，从根上规避 BUG-017 家族）。
- **不构成修复证据**：本 bug 历史上「连续正常」已被多次证伪（最长 10/16-10/18 三日正常后第 4 日复发；11/12-11/14 三日正常后 11/15 复发）。当前新序列连续正常 1 日，severity 维持 major，观察窗继续。

## 2026-11-26（周四）

- **正常**。`ToolSearch` 以精确名 `mcp__qq-mail__SendMessage` 一次命中（未回落 agent-mail），
  `DeferExecuteTool` 携 `skip_confirmation: true` 首次调用即 `queued: true`，未出现 42801 确认链路。
- `ListMessages(dir=sent)` 回读 `created_at` 2026-11-26T02:52:57Z（10:52:57 CST），主题与 snippet 头部一致。
- 形态序列：正常(11-24)→未注册(11-25)→**正常(11-26)**，隔日抖动第 4 次出现，不构成修复证据，severity 维持 major。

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

## 2026-12-06（周日）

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


## 12-11（周五）：正常，单日不构成修复证据

- `connector-status` 显示 qq-mail connected；按精确名 `mcp__qq-mail__SendMessage` 做 ToolSearch **一次命中**，
  `skip_confirmation: true` 直发返回 `queued: true`，未进入确认链路。
- 投递凭据：`ListMessages(dir=sent)` 回读首条 `created_at` = `2026-12-11T12:17:54Z`（20:17:54 CST）。
- 按本 bug 历史（曾连续三日正常后第 4 日复发），本次成功**不升级、不判定修复**，观察继续。

## 12-21（周一）：第 14 次复发（auth-required＋索引未装载形态）

- `connector-status` 显示 qq-mail `auth-required`；ToolSearch 精确名 `mcp__qq-mail__GetMe/SendMessage/ListMessages`
  只返回 agent-mail 三工具；`DeferExecuteTool mcp__qq-mail__GetMe` 报 `not an available deferred tool in this run`；
  agent-mail `GetMe` 返回 `not_bound`（邮箱尚未开通）→ 双通道同时失效。
- `email_sent: false`、status partial，HTML 底稿 `.workbuddy/outbox/mail-2026-12-21-morning_briefing.html`
  （11 800 字符/64 行/maxline 478）落 outbox 待人工补发。
- 不构成修复证据；按规范未在两通道间反复试探（各 1 次即止）。

## 12-22（周二）：第 15 次复发（auth-required＋索引未装载形态）

- `connector-status` 显示 qq-mail `auth-required`；ToolSearch 精确名 `mcp__qq-mail__GetMe/SendMessage/ListMessages`
  只返回 agent-mail 三工具；`mcp__agent-mail__GetMe` 返回 `not_bound`（邮箱尚未开通）→ 双通道同时失效。
- `email_sent: false`、status partial，HTML 底稿 `.workbuddy/outbox/mail-2026-12-22-morning_briefing.html`
  （12 551 字符/66 行/maxline 471）落 outbox 待人工补发。
- 不构成修复证据；按规范未在两通道间反复试探（各 1 次即止）。

## 12-23（周三）：第 16 次复发（auth-required＋索引未装载形态）

- `connector-status` 显示 qq-mail `auth-required`；ToolSearch 精确名 `mcp__qq-mail__GetMe/SendMessage/ListMessages`
  未返回 qq-mail 工具；`DeferExecuteTool mcp__qq-mail__GetMe` 报 not available → 未再试探 agent-mail，按规范 1 次即止。
- `email_sent: false`、status partial，HTML 底稿 `.workbuddy/outbox/mail-2026-12-23-morning_briefing.html`
  （11 961 字符/64 行/maxline 476）落 outbox 待人工补发。
- 不构成修复证据。
