# 大模型使用与推理分析日志 · 队伍内部保守模板

> **重要：这不是官方已公布的日志格式。** 截至 2026-12-25，现行《初赛技术文件》“三、（五）”只规定：参赛队伍可使用大模型答题，同时需上传队伍**完整推理分析日志文件**供裁判参考；官方字段、格式、上传入口、截止时间、是否压缩尚未公布。本模板及配套 [llm_reasoning_log_schema.json](./llm_reasoning_log_schema.json) 是**待官方确认前的保守留痕方案**，不得写成“官方要求字段/官方模板”。  
> **真实性底线**：只记录平台实际向队伍暴露的输入、输出、工具调用/返回及可见推理摘要。平台不显示的隐藏思维链无法由队伍如实导出，统一标 `not_exposed`、`hidden_chain_of_thought_included=false`；不猜测、不补写、不把最终答案伪装成隐藏推理，也不为“看起来完整”而生成假日志。平台若确实显示“思考过程/推理摘要”，逐字保留并标明它只是平台实际展示的层级。

## 0. 使用流程

1. **先保原始**：每次比赛相关调用后，优先导出平台原始会话/下载 JSON/保存 API 原始响应或截图到 `20_LLM/raw/<Mxx>/`，原件只读不改。不能导出时如实记 `raw_export_availability=not_available`，逐次保存实际可见内容并注明采集方式。
2. **同步登记**：在本模板工作副本按会话追加；所有比赛相关调用均记，包括失败、超时、重试、被放弃的方案和工具循环。没有原始记录支持的时间、版本或隐藏内容不猜。
3. **定稿映射**：把每个会话按配套 Schema 写成 `20_LLM/normalized/<session_id>.json`，用 JSON Schema Draft 2020-12 校验器校验；原始导出保留在 `raw/`，两者用 `raw_exports` 和 `raw_locator` 相互定位。
4. **封存与提交**：生成 `MANIFEST.sha256`，原始导出、规范化 JSON、人读稿一并备份；按官方最终确认的格式/入口提交并留回执。**只要使用大模型就履行该义务，不以前 500 名为前提。**

## 1. 封面与完整性声明

| 字段 | 填写内容 |
|---|---|
| 日志标题 | 第四届“长城杯”防护赛初赛 · 队伍大模型使用与推理分析日志 |
| 队伍名称 / 报名编号 | `<队伍名>` / `<报名编号，如平台有；未知填 null>` |
| 记录范围开始 `record_window.started_at` | `2026-12-__T__:__:__+08:00`（实际开始记录时间） |
| 记录范围结束 `record_window.ended_at` | `2026-12-__T__:__:__+08:00`（实际封存时间） |
| 时区 / 比赛日 | `Asia/Shanghai` / `2026-12-27` |
| 汇总人 `compilation.compiled_by` / 时间 | `<Mxx>` / `2026-12-__T__:__:__+08:00` |
| Schema 版本 | `1.0.0-team-internal` |
| 官方格式状态 `official_format.status` | `pending_official`（若赛务已明确，改 `confirmed` 并填参考） |
| 官方来源/答复记录 `official_format.reference` | `<答复人/渠道、北京时间、原文/截图路径；未公布则填 null>` |
| 完整性清单 `integrity_manifest_path` | `MANIFEST.sha256`（实际相对路径） |
| 本日志自身哈希 | 生成清单后另记于清单/回执，**不写入自身内容** |

**固定声明 `notice`（保留）**：本日志为队伍内部保守模板，不是官方已公布格式；仅记录平台实际暴露给队伍的内容与真实操作，不包含、不猜测、不伪造不可见的隐藏思维链。

**定稿前逐项本人核对（由汇总人/各使用者确认后才在 Schema 中置 `completeness_attested=true`）**：

- [ ] 所有已知的比赛相关大模型使用均已登记，包括赛前准备、赛中答题、赛后处理比赛材料时实际发生的调用；不把无关私人对话混入。
- [ ] 每次调用的完整提示/输入、完整实际输出、工具调用及返回、错误/重试均已记录；长内容用 `raw_locator` 指向原始导出，不用摘要代替原文。
- [ ] 原始导出/截图确实存在才登记并计算 SHA-256；没有的标 `not_available`，没有编造文件、路径或哈希。
- [ ] `hidden_chain_of_thought_included=false`；未把模型最终答案、队伍自己的推测或事后编写的解释冒充隐藏思维链。
- [ ] 所有时间均为真实可得的北京时间（`+08:00`）；未知字段填 `null`/空并在 `visibility_notes` 说明，不猜。
- [ ] 已由至少一名队员复核 JSON 校验通过、原始件与规范化文件均备份。

`fidelity.notes`：`<说明平台可见性限制、缺失导出原因、无法确定结束时间等；无则留空字符串>`

## 2. 队伍成员与模型使用总览

### 2.1 已报名队员（与承诺/身份记录编号一致）

| member_id | 姓名 | 内部角色（可选） |
|---|---|---|
| M01 |  |  |
| M02（如实际报名） |  |  |
| M03（如实际报名） |  |  |
| M04（如实际报名） |  |  |

> 只列已报名参赛队员；删除未使用的空行。不写密码、Token、身份证号。

### 2.2 会话总览（每个 `session_id` 一行，按真实开始时间排序）

| session_id | 使用人 | phase | 开始（+08:00） | 结束（未知写 null） | 平台/模型/版本 | 关联题号 | 用途 | 原始导出状态 | 事件数 |
|---|---|---|---|---|---|---|---|---|---|
| `LLM-20261227-______-M__-01` |  |  |  |  |  |  |  | preserved / not_available |  |

## 3. 单会话记录（每个真实会话复制本节一块）

### 3.1 会话身份与平台

| Schema 字段 | 实际填写 |
|---|---|
| `session_id` | `LLM-YYYYMMDD-HHMMSS-Mxx-NN`（唯一，与原始文件对应） |
| `member_id` | `M__`（实际操作并使用该会话的已报名队员） |
| `phase` | `pre_match` / `during_match` / `post_match`（三选一） |
| `started_at` / `ended_at` | `____-__-__T__:__:__+08:00` / `...` 或 `null`（未知原因写入 `visibility_notes`） |
| `purpose` | `<真实用途，例如“CH-012 附件格式分析”“脚本报错排查”；不夸大、不隐瞒模型参与>` |
| `related_challenge_ids` | `["CH-___"]`；未对应题目填 `[]` 并说明用途 |
| `platform.provider` | `<服务提供方，按实际显示>` |
| `platform.product` | `<网页/应用/API/IDE 助手/CLI Agent 等实际产品>` |
| `platform.model_display_name` | `<平台实际显示名称>` |
| `platform.model_version_or_snapshot` | `<实际显示/返回的版本；看不到填 null>` |
| `platform.access_channel` | `web_chat` / `desktop_app` / `api` / `ide_assistant` / `cli_agent` / `other` |
| `platform.endpoint_or_url` | `<实际合法服务地址或 null；不含凭据>` |
| `parameters` | `<实际显示的 temperature、max_tokens、工具开关等；未知留 {}，不猜>` |
| `visibility_notes` | `<平台未显示的字段/工具是否可见/结束时间未知等；无则空>` |

### 3.2 原始来源 `raw_export_availability` 与 `raw_exports`

| 字段 | 填写 |
|---|---|
| `raw_export_availability` | `preserved` / `not_available`（二选一；preserved 至少列 1 项原始件） |

| artifact_id | kind | relative_path | sha256（64 位小写） | captured_at（+08:00） | media_type / bytes |
|---|---|---|---|---|---|
| RAW-___-01 | platform_export / api_dump / screenshot / screen_recording / input_attachment / output_attachment / other | `20_LLM/raw/...` |  |  |  |

> 没有原始导出时写 `not_available`，本表留空并在事件 `capture_method` 如实标 `screen_capture`/`manual_copy`/`team_record`。原始截图不是“完整导出”的替代品，但可作为实际可见内容的证据。

### 3.3 推理可见性 `reasoning_exposure`（必须按实际选，不得默认“有完整推理”）

- [ ] `not_exposed`：平台未向队伍显示或导出内部推理；仅记录实际可见输入、最终输出及工具活动。  
- [ ] `summary_only`：平台仅显示/导出了平台生成的推理摘要；逐字记录为 `model_output` 事件、`channel=reasoning_summary`，不能称其为完整隐藏 CoT。  
- [ ] `full_reasoning_exposed`：平台明确向队伍展示了完整推理内容；逐字记录为 `model_output` 事件、`channel=exposed_reasoning`；仍需保留原始导出。  
- [ ] `unknown`：确实无法判断；在 `statement` 说明，不得猜作已包含。  

`captured_event_ids`：`[<仅填真实捕获的可见推理摘要/暴露推理事件的 event_id，如 "E0003">]`（`not_exposed` 时必须为空 `[]`）  
`hidden_chain_of_thought_included`：`false`（固定）  
`statement`：`<如实说明；例：平台未向队伍暴露隐藏思维链，本日志仅含实际可见输入、输出及工具记录。>`

### 3.4 事件记录 `events`（按真实发生顺序，一条不漏；每个事件复制一块）

> `event_id` 用 `E0001…`，`seq` 从 1 递增。`kind`：`user_input`（本人/队伍输入）、`visible_instruction`（平台实际可见的系统/界面指令）、`model_output`（模型实际输出，必须填 `channel`）、`tool_call`、`tool_result`、`system_event`、`error`。  
> `capture_method`：`raw_export`、`api_dump`、`screen_capture`、`manual_copy`、`team_record`。`content` 逐字/原样保留完整内容，不用“略”“见总结”代替；较长时同样填完整或直接指向原始件并保留原文。工具调用/返回必须记录实际可见的原始参数/结果，不编造未显示的内部执行。

```text
#### E0001
- seq：1
- timestamp：2026-12-27T__:__:__+08:00
- kind：user_input / visible_instruction / model_output / tool_call / tool_result / system_event / error
- channel（仅 model_output 必填）：final_answer / reasoning_summary / exposed_reasoning / status_message / other
- capture_method：raw_export / api_dump / screen_capture / manual_copy / team_record
- raw_locator：<原始相对路径 + JSON Pointer/时间戳/截图编号；没有填 null>
- attachments（如有）：<artifact_id、路径、SHA-256；否则写“无”>
- notes（可选）：<仅记采集说明；不在这里补写模型“应该想过什么”>

【完整实际内容，逐字粘贴于此；不要摘要、不要补写】
```

```text
#### E0002
- seq：2
- timestamp：2026-12-27T__:__:__+08:00
- kind：model_output
- channel：final_answer / reasoning_summary / exposed_reasoning / status_message / other
- capture_method：raw_export
- raw_locator：<原始相对路径 + JSON Pointer/时间戳>
- attachments（如有）：<...>
- notes（可选）：<...>

【完整实际内容，逐字粘贴于此】
```

> 后续每个事件继续追加 `E0003`、`E0004`……。若平台显示“思考摘要”，单独作为 `model_output`＋`reasoning_summary` 事件放在实际出现的位置，再记录最终回答；若没有显示，不创建该事件，只填 `reasoning_exposure.status=not_exposed`。重试则保留原失败事件及重试事件，不删除失败记录。

## 4. 与规范化 JSON 的字段映射

| 本模板位置 | JSON 路径 | 注意 |
|---|---|---|
| 第 1 节封面 | 根对象 `notice`、`official_format`、`record_window`、`compilation`、`team` | `schema_version` 固定 `1.0.0-team-internal` |
| 完整性声明 | `fidelity.hidden_chain_of_thought_included`、`unavailable_content_policy`、`completeness_attested`、`notes` | 前三项为固定真实性约束，不能为通过校验而谎填 |
| 第 2.1 节 | `team.members[]` | `member_id` 为 `M01…`，仅已报名队员 |
| 第 3.1 节 | `sessions[].{session_id,member_id,phase,started_at,ended_at,purpose,related_challenge_ids,platform,parameters,visibility_notes}` | 数组顺序按实际开始时间；`ended_at` 未知用 `null` |
| 第 3.2 节 | `sessions[].raw_export_availability`、`raw_exports[]` | `preserved` 至少一项原始件；`not_available` 时数组为空 |
| 第 3.3 节 | `sessions[].reasoning_exposure` | `captured_event_ids` 只引用真实可见推理摘要/暴露推理事件 |
| 第 3.4 节 | `sessions[].events[]` | `content` 可为字符串或原始 JSON 对象/数组；`raw_locator` 可空；`attachments[]` 同 artifact 结构 |

**校验示例（实际路径替换后执行）**：

```powershell
python -c "import json,jsonschema; s=json.load(open(r'compliance\llm_reasoning_log_schema.json',encoding='utf-8')); d=json.load(open(r'20_LLM\normalized\LLM-20261227-090512-M01-001.json',encoding='utf-8')); jsonschema.Draft202012Validator(s).validate(d); print('schema_ok')"
```

校验通过只说明结构符合队伍内部模板，**不证明内容真实完整，也不代表官方已认可该格式**。最终提交时按官方确认的字段映射/格式转换，保留本规范化件和原始件；若官方要求不同格式，以官方为准并在 `official_format.reference` 登记。
