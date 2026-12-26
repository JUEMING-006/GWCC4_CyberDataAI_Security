# 证据目录、命名、哈希与备份规范（内部执行口径）

> 目的：让 2026-12-27 09:00–17:00 的录屏、场地摄像头、每台比赛机摄像头、截图、脚本、模型日志、WP 和提交回执形成可核验、可交接、可直接打包的证据链。  
> 性质：本规范的目录名、ASCII 命名、字段、哈希和双备份是**队伍内部保守控制**；官方硬要求见 [README.md](./README.md) 第 1 节。官方未公布上传入口、允许的压缩格式和是否要求哈希清单，相关项保持“待官方确认、先按保守模板”。

## 1. 两套位置：基线模板与比赛证据分开

- **基线模板**：本工作区 `compliance/`，保存空白模板、Schema 和规范；除 `compliance/incident_log.md` 作为事件记录入口外，不把真实比赛证据直接写在这里。
- **比赛证据根目录**：放在容量充足的独立盘，例如 `D:\EVIDENCE\GWCC4_<TEAM_CODE>_20261227\`；同一目录结构原样镜像到第二块物理盘。`<TEAM_CODE>` 用队伍自定的纯 ASCII 编号（不要用姓名、学号、证件号或空格）。路径只使用 ASCII 字母、数字、下划线、连字符，避免中文路径在录制/上传工具中乱码。

```text
GWCC4_<TEAM_CODE>_20261227/
├─ 00_CONTROL/                    # 规则、名单、承诺记录、提交回执、值班记录
│  ├─ official_notices/           # 官方通知原文/截图及来源时间
│  ├─ commitment_identity/        # 承诺与身份核验记录；不存不必要的证件影像
│  └─ submissions/                # 提交清单、上传完成截图、邮件/站务回执
├─ 10_VIDEO/
│  ├─ ROOM/R01/                   # 场地摄像头原始分段（R01、R02…）
│  ├─ SCREEN/M01/                 # 每台用机屏幕原始分段（M01、M02…）
│  └─ CAM/M01/                    # 每台用机摄像头若独立成流则放此；已合成在屏幕流时在清单说明
├─ 20_LLM/
│  ├─ raw/M01/                    # 平台原始导出/API 原始响应/可见输出原始截图，不改写
│  └─ normalized/                 # 按 Schema 汇总的日志 JSON；与 raw 交叉引用
├─ 30_WORK/
│  ├─ screenshots/M01/            # 原始 PNG 截图
│  ├─ scripts/M01/CH-<id>/        # 各题脚本版本，执行版本冻结
│  ├─ runs/                       # 每次运行的命令、输出、退出码、输入/输出哈希
│  └─ flag_receipts/              # 仅放提交回执/截图；Flag 事实台账只写受控的 state/flag_ledger.csv
├─ 40_WRITEUP/                    # 队员手动编写的 WP 工作稿、定稿、导出件
├─ 50_INCIDENTS/                  # compliance/incident_log.md 的同步备份及附件
├─ 60_DELIVERY/                   # 仅放交付暂存副本；原件仍在上面各目录
├─ manifest.csv                   # 证据元数据清单（只追加/受控更新）
└─ MANIFEST.sha256                # 根目录及已封存文件的 SHA-256 清单
```

> `M01…` 只代表**已报名的参赛队员及其主用比赛机**，`R01…` 代表场地摄像头；在 `00_CONTROL/` 的设备映射表中写明机位位置、画面覆盖范围、录制工具和实际保存路径。不要把未参赛人员编入设备/成员表。若一台机器由多人依次使用，仍按机器编号记录并在值班记录写明实际使用人。

## 2. 时间与分段

1. 所有显示给队友的日志时间统一写北京时间，建议 `YYYY-MM-DD HH:MM:SS` 或 RFC 3339 `2026-12-27T09:00:00+08:00`；文件名用无冒号形式 `YYYYMMDDTHHMMSS+0800`。
2. 官方只写“每小时一段原始视频”。内部建议正式小时段按北京时间整点对齐：`09:00–10:00、…、16:00–17:00` 共八段。为降低 09:00 才启动的风险，内部建议不晚于 08:00 启动最终连续录制，早于开赛的整点段标 `PRE`（例如 `08:00–09:00`），同样原样保留；它不是“测试文件”。
3. 正式段采用左闭右开 `[START, END)`，自动切段间隔 3600 秒；文件的实际起止以录制器写入/落盘时间和清单为准。不得为了凑整点或凑一小时手动停开、裁剪、拼接。若实际边界有秒级偏差，如实写入清单。
4. 每路独立原始流都保留：场地摄像头录像必须同步保存；每台用机的屏幕流必须保存；每台用机摄像头若独立成流则单独保存，若与屏幕流合成为一个原始文件则在 `manifest.csv` 的 `notes` 写明“摄像头画面已包含在该原始文件，无独立文件”，不得另造文件。前 500 名提交的“全部视频”按最全口径纳入所有实际存在的流。

## 3. 命名规范

### 3.1 原始视频（每小时段）

格式：

```text
<START>__<END>__<STREAM>__<DEVICE_ID>__<PHASE><NN>.<原扩展名>
```

示例（仅示意名称，不是已存在证据）：

```text
20261227T080000+0800__20261227T090000+0800__ROOM__R01__PRE01.mp4
20261227T090000+0800__20261227T100000+0800__ROOM__R01__MATCH01.mp4
20261227T090000+0800__20261227T100000+0800__SCREEN__M01__MATCH01.mp4
20261227T100000+0800__20261227T110000+0800__CAM__M01__MATCH02.mp4
```

- `STREAM` 仅用 `ROOM`、`SCREEN`、`CAM`；`DEVICE_ID` 为 `R01…` 或 `M01…`。
- `PHASE`：赛前连续段 `PRE`，正式比赛段 `MATCH`；`NN` 为两位序号，`MATCH01` 对应 09:00–10:00，`MATCH08` 对应 16:00–17:00。
- 扩展名保持录制器原始格式（如 `.mp4/.mkv`）；不转码、不重封装、不删音轨。若录制器不能按模板命名，**保留其原始文件名和原目录不改**，在 `manifest.csv` 中用 `standard_alias` 映射标准名；严禁为了改名移动/覆盖正在录制的文件。

### 3.2 截图

格式：`<YYYYMMDDTHHMMSS+0800>__SHOT__<Mxx>__CH-<id>__S<NN>__<slug>.png`

- `CH-<id>` 用平台题号或内部稳定编号（ASCII 化，如 `CH-001`）；`S<NN>` 为本题截图序号；`slug` 用短 ASCII 关键词（如 `flag_accepted`、`server_banner`）。
- 保留原始未标注 PNG；需要圈画时另存 `...__ANNOT.png`，不得覆盖原件。截图包含足够上下文（平台题面/时间/终端输出/返回），但不要拍入密码、Token、Cookie 或无关个人信息。截图是辅助，不替代连续录屏和完整模型原始日志。

### 3.3 脚本与运行记录

- 脚本目录：`30_WORK/scripts/M01/CH-<id>/`。执行版本冻结为 `YYYYMMDDTHHMMSS+0800__SCRIPT__M01__CH-<id>__v<NN>__<slug>.<ext>`；修改就升版本，不能边跑边改同一个“最终脚本”。小文件也计算 SHA-256。
- 每次运行建 `30_WORK/runs/20261227T...__RUN__M01__CH-<id>__R<NN>/`，至少包含：`command.txt`（实际命令、工作目录、解释器/版本、参数）、`stdout.txt`、`stderr.txt`、`exit_code.txt`、`env_sanitized.txt`（只留复现所需变量，剔除密钥）、输入附件与输出文件的 SHA-256。原始附件只读，分析用副本。WP 的复现命令必须与冻结脚本/运行记录对得上。

### 3.4 大模型日志

- `session_id` 建议格式：`LLM-YYYYMMDD-HHMMSS-<Mxx>-<NN>`，例如 `LLM-20261227-090512-M01-001`。
- 原始文件放 `20_LLM/raw/M01/`：优先保留平台“导出会话/下载 JSON/原始 API 响应”；原文件名与格式不改。统一在 `manifest.csv` 及日志的 `raw_exports` 中登记 `artifact_id`、相对路径、SHA-256、取得时间。原始截图只是补充，不能替代可得的结构化原始导出。
- 规范化日志放 `20_LLM/normalized/<session_id>.json`，字段严格按 [llm_reasoning_log_schema.json](./llm_reasoning_log_schema.json)；人读工作稿可另存 `...__NOTES__<session_id>.md`。规范化文件不得覆盖或替代原始导出。
- 只记录平台实际暴露给队伍的输入、输出、工具调用/返回和可见推理摘要；平台未暴露的隐藏思维链不猜测、不补写，按 Schema 标 `not_exposed`、`hidden_chain_of_thought_included=false`。手工从屏幕抄录要如实标 `manual_copy`；原始导出可核对时用 `raw_export`。

### 3.5 Write-up、Flag 与事件附件

- WP：`40_WRITEUP/WP_<TEAM_CODE>_20261227_manual_v01.md`；人工修改升 `v02…`；定稿冻结 `WP_<TEAM_CODE>_20261227_manual_final.md` 并计算哈希。若官方要求 PDF/其他格式，再由人工导出同名副本并保留 Markdown 原稿；官方未要求前不声称某种格式已获认可。WP 内容由队员本人手动编写。
- Flag 台账：按工作区总则只写入受控的 `state/flag_ledger.csv`，本规范不另建第二份 Flag 台账；平台返回与提交回执截图放 `30_WORK/flag_receipts/`。`submitted_at_platform` 只抄平台实际显示/回执时间，没显示则如实注明“平台未显示”，本地时间另记；不得编造。
- 事件附件：`50_INCIDENTS/attachments/<YYYYMMDDTHHMMSS+0800>__INC-<NNN>__<type>__<slug>.<ext>`；`type` 如 `recording_gap`、`network_down`、`platform_error`、`phone_supervision`、`appeal_receipt`。事件记录见 [incident_log.md](./incident_log.md)。

## 4. 哈希规范（SHA-256）

- 所有哈希用 **SHA-256、小写十六进制、64 字符**；算法与格式固定，不混用 MD5。
- 对**已关闭、不再写入**的文件计算。正在录制的文件长度持续变化，其哈希不是最终值，不能登记为封存哈希。
- `MANIFEST.sha256` 每行格式为：`<64位小写sha256><两个空格><相对根目录的POSIX路径>`；只收录封存原件与原始导出，不把 `MANIFEST.sha256` 自身列入，避免循环。可另存每段小清单，最后合并全量清单。
- `manifest.csv` 记录元数据而非替代哈希，建议列：`evidence_id,category,standard_alias,relative_path,device_or_member,phase,start_time,end_time,timezone,bytes,sha256,source_copy,backup_copy,status,notes`。时间用带 `+08:00` 的 RFC 3339；`status` 如 `final_closed`、`raw_export`、`incident_attachment`。不把未知值写成 0 或猜测值，可留空并在 notes 说明。
- 哈希时机：① 每段关闭后立刻算源盘哈希；② 复制到备份盘后算副本哈希并比对；③ 17:00 后合并全量清单；④ 上传前对暂存副本再核验。提交后在回执中记录提交文件清单、大小和总清单哈希（若官方入口只显示部分信息，记录实际可见内容）。

### 4.1 Windows PowerShell 参考命令

在 PowerShell 7 中执行；先把示例根目录改成实际证据根目录。**仅对已关闭文件运行。**

```powershell
$root = 'D:\EVIDENCE\GWCC4_TEAMCODE_20261227'

# 生成或刷新全量 SHA-256 清单（清单编码 ASCII；路径为相对根目录的 POSIX 形式）
Get-ChildItem -LiteralPath $root -Recurse -File |
  Where-Object { $_.Name -ne 'MANIFEST.sha256' } |
  Sort-Object FullName |
  ForEach-Object {
    $rel = [System.IO.Path]::GetRelativePath($root, $_.FullName) -replace '\\','/'
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLowerInvariant()
    '{0}  {1}' -f $hash, $rel
  } |
  Set-Content -LiteralPath (Join-Path $root 'MANIFEST.sha256') -Encoding ascii
```

```powershell
# 只读复核：逐个重算并报告不一致/缺失
$root = 'D:\EVIDENCE\GWCC4_TEAMCODE_20261227'
$bad = 0
Get-Content -LiteralPath (Join-Path $root 'MANIFEST.sha256') | ForEach-Object {
  if ($_ -match '^([0-9a-f]{64})  (.+)$') {
    $expected = $Matches[1]; $rel = $Matches[2]
    $path = Join-Path $root $rel
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { Write-Host "MISSING $rel"; $bad++ }
    else {
      $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant()
      if ($actual -ne $expected) { Write-Host "MISMATCH $rel"; $bad++ }
    }
  }
}
Write-Host "Verification problems: $bad"
```

- 备份时用 `Copy-Item -LiteralPath <源> -Destination <副本>`（或录制工具/备份工具自带的校验复制），**不用 `Move-Item`**；先保留源，再校验副本。示例单文件比较：`(Get-FileHash -Algorithm SHA256 -LiteralPath $src).Hash -eq (Get-FileHash -Algorithm SHA256 -LiteralPath $dst).Hash`。
- 若哈希不一致：保留源、目标及错误记录，不覆盖唯一副本、不修改原件；从确认正确的副本重新复制并记录事件。若源文件本身损坏，原样保留并记入事件日志，不转码“修复”后冒充原始录屏。

## 5. 双备份与交接

| 时点 | 动作 | 验收 |
|---|---|---|
| 录制中 | 源盘持续写入；每整点段关闭后立即复制到第二块物理盘 | 两盘均存在；已关闭段 SHA-256 一致；剩余空间充足 |
| 模型原始导出/截图/脚本关闭时 | 原始件只读保存；尽快复制到备份盘 | 原件路径、哈希、取得时间登记；不改写原件 |
| 17:00 收尾 | 最后一段关闭→哈希→复制→全量清单 | 所有流/所有小时段清点；缺失或中断如实记事件 |
| 交付前 | 从已封存原件复制到 `60_DELIVERY/` 暂存并校验 | 交付暂存不改原件；上传完成后保留回执与清单 |
| 留存期 | 两块独立副本离线/妥善保管，定期只读核验 | 至少到 2027-01-03 17:00；前 500 名也保留原件至官方确认 |

- **两副本原则**：至少源盘＋第二块物理盘；不要把原始文件只放同一块盘的不同文件夹，不要把云盘同步当作唯一备份。可另加第三离线副本；云盘只按官方指定方式在赛后提交时使用。
- **只追加/不改写**：原件可设只读属性降低误改风险；更正说明另写事件日志或清单备注，不覆盖原始内容、不重命名覆盖、不清理“失败/中断”记录。
- **安全**：证据包含人脸、声音、屏幕、可能含 Flag，按队伍内部受控资料管理；不向无关人员公开分享。日志中剔除密码、Token、Cookie、证件号码等不必要的敏感信息；Flag 只写入受控台账、WP 和官方要求的材料。

## 6. 交付包清点（前 500 名按此准备；其他队伍留存同样适用）

1. `10_VIDEO/`：场地、每台用机屏幕及独立摄像头流的全部原始小时段；保留实际文件名/格式；含早于开赛的连续 `PRE` 段。核对总数＝各流段数之和，每段有哈希、备份副本可读。
2. `40_WRITEUP/`：队员手动编写的最终 WP（至少含每题环境、分析、利用、验证、Flag 提交时间、复现命令）；保留版本记录。
3. `20_LLM/`：使用大模型时，按官方最终确认的格式/入口提交完整日志；在未确认前保留原始导出、可见记录、规范化 JSON/模板及哈希清单，内部按不晚于 21:00 备齐。
4. `manifest.csv`、`MANIFEST.sha256`、提交说明与回执：内部交付证据；官方是否要求一并上传待确认。提交后在 `00_CONTROL/submissions/` 保存实际回执。
5. 原件与备份继续保留；上传/提交成功不等于可以删除原始件。7 天留存至少至 **2027-01-03 17:00**。
