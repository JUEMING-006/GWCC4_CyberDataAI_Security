# 推理分析日志 · 文字留痕速查（不靠截图）

> 官方原文（技术文件 三、（五））：参赛队伍可使用大模型进行答题，同时需在比赛上传队伍**完整推理分析日志文件**，供裁判参考使用。
> 官方**没有规定格式**；群答疑（2026-12-26）补充：日志需包含队员与大模型之间的完整对话（提问、回答、后续验证过程），**目前没有格式要求**，**推理日志最好不截图**。
> 本文件是队内落地做法，不是官方模板；最终提交入口/格式以官方通知为准。

## 1. 一句话做法

每次比赛相关的大模型调用，都留下**文字原文**：`提示词 + 模型输出 + 工具调用/返回 + 验证过程`，按会话存成 Markdown/JSONL；原始导出优先，截图不能代替文字。

## 2. 三种来源怎么拿文字

| 来源 | 做法 | 备注 |
|---|---|---|
| 本机 CLI Agent（Codex / Claude Code / Gemini / DSH 等） | 直接复制该会话的原始日志文件（JSONL/JSON），按 `20_LLM/raw/Mxx/` 存放 | 这是最完整的原始记录，优先用 |
| 网页聊天（ChatGPT / DeepSeek / Claude / Gemini 等） | 优先用平台的“导出数据/导出聊天记录”；没有导出就逐条复制消息文字粘贴进模板 | 不要用截图代替 |
| 自己调 API | 脚本里把 request（model、messages、参数）与 response 原样写成 JSONL | 别只存摘要或最终答案 |

本机会话日志位置（实际使用前先确认存在）：

- Codex：`%USERPROFILE%\.codex\sessions\YYYY\MM\DD\rollout-*.jsonl`
- Claude Code：`%USERPROFILE%\.claude\projects\<项目>\*.jsonl`
- DSH：`%USERPROFILE%\.dsh\sessions\` 或 `.dsh\storages\session_projcache\sessions\`
- Gemini：`%USERPROFILE%\.gemini\`

> 只复制**与比赛相关的会话文件**；不要复制 `.credentials.yaml`、`.env`、`auth.json` 等凭证文件。

Codex 会话可直接转成队内文字日志（默认跳过内部 reasoning，只取可见的 user/assistant/工具调用）：

```powershell
python .\tools\codex_session_to_textlog.py `
  --session-file "$env:USERPROFILE\.codex\sessions\YYYY\MM\DD\rollout-*.jsonl" `
  --session-id LLM-20261227-091203-M01-01 --member M01 --out-dir logs\llm_text
```

然后按第 6 节用 `llm_text_to_normalized.py` 转规范化 JSON 并校验。

## 3. 每条记录要包含什么

- 时间（北京时间，精确到秒）、使用人（M01–M04）、模型/工具名称与版本
- 会话 ID / 任务 ID（可对应题号）
- **完整提示词**（包括系统提示、附件内容、你贴给模型的题面）
- **完整输出**（包括失败、超时、重试、被放弃的方案）
- 工具调用与返回（命令、关键输出、错误）
- 后续验证过程与是否采纳

不写：密码、Token、Cookie、身份证号等敏感信息（遇到就脱敏并注明）。
不伪造：平台未显示的隐藏思维链不补写；只记录实际可见内容（schema 中 `hidden_chain_of_thought_included=false`）。

## 4. 最省事的文字模板（会话级 Markdown）

```markdown
# LLM Text Log - LLM-20261227-091203-M01-01
- Member: M01
- Model: <平台显示的名称/版本>
- Task: <题号/用途>
- Started: 2026-12-27T09:12:03+08:00

### [09:12:03] user
<完整提示词>

### [09:12:20] assistant
<完整输出>

### [09:13:05] tool
<命令与原始输出/错误>

### [09:15:40] note
<验证过程：本地复现结果、是否采纳>
```

## 5. 一键追加文字（网页聊天手动留痕用）

```powershell
# 追加一条用户提示
.\tools\llm_log_append.ps1 -SessionId LLM-20261227-091203-M01-01 -Member M01 `
  -Model "DeepSeek-V3" -Task "CH-012" -Role user -Text "题面与提示词全文..."

# 追加模型输出（长文本用文件）
.\tools\llm_log_append.ps1 -SessionId LLM-20261227-091203-M01-01 -Role assistant -TextFile .\reply.txt

# 追加工具调用/返回或验证记录
.\tools\llm_log_append.ps1 -SessionId LLM-20261227-091203-M01-01 -Role tool -Text "python solve.py -> ..."
.\tools\llm_log_append.ps1 -SessionId LLM-20261227-091203-M01-01 -Role note -Text "本地复现通过，候选已交主控验证"
```

输出：`logs/llm_text/<session_id>.md`（人读）+ `logs/llm_text/<session_id>.jsonl`（机读，一行一条）。
`logs/` 已被 gitignore，不会进仓库。

## 6. 收尾（封存前）

1. 把 `logs/llm_text/*` 或 CLI 原始会话文件复制到证据目录 `20_LLM/raw/Mxx/`，原件只读。
2. 用转换器把文字日志转成符合 `compliance/llm_reasoning_log_schema.json` 的规范化 JSON（转换后自动用 jsonschema 校验；`--attest` 表示队员已核对日志完整）：

   ```powershell
   python .\tools\llm_text_to_normalized.py `
     --text-log logs\llm_text\LLM-20261227-091203-M01-01.jsonl `
     --out logs\llm_text\LLM-20261227-091203-M01-01.normalized.json `
     --session-id LLM-20261227-091203-M01-01 --member M01 --member-name "队员姓名" `
     --team-name "队伍名" --phase during_match --provider DeepSeek --product "DeepSeek Web" `
     --model "DeepSeek-V3" --purpose "CH-012 附件分析" --challenge CH-012 --attest
   ```

   通过时输出 `SCHEMA_VALID`；也可用 `llm_reasoning_log_template.md` 人工逐字段填写。
3. 生成 `MANIFEST.sha256`，原始导出 + 规范化 JSON + 人读稿一起备份。
4. 按官方最终通知的入口/格式提交，保留回执。

## 7. 不要做的事

- 不要用截图代替文字记录（群答疑：推理日志最好不截图）。
- 不要只记成功步骤；失败、重试、被放弃的方案也要在。
- 不要把模型最终答案或事后解释冒充隐藏思维链。
- 不要在日志里写真实密码、Token、Cookie。

## 8. 比赛版可读导出（交卷/复盘用）

文字日志平时是逐会话分开的；交卷或复盘前，可用导出器合并成一份带封面、概览表和角色标注的可读文档（正文逐条原样渲染，不删减、不改写）：

```powershell
# 只导出比赛日（按会话 ID 或时间戳匹配 2026-12-27）
python .\tools\llm_log_export_readable.py --date 20261227 `
  --out logs\export\LLM_20261227_readable.md --html --team "<队伍名>"

# 导出全部会话
python .\tools\llm_log_export_readable.py --out logs\export\LLM_all_readable.md --html
```

- 输出 `.md`（可读、可复制）和 `.html`（浏览器打开或打印为 PDF 更友好）；概览中附每个原始 JSONL 的 SHA-256。
- `logs/export/` 被 `.gitignore` 忽略，不会进仓库。
- 这是队内整理稿，**不是官方格式**；原始导出与规范化 JSON 仍按第 6 节保留，可读稿不能替代原始记录。
