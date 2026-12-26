# 长城杯防护赛初赛 · 智能体作战区总则

本目录是 **第二十届全国大学生信息安全竞赛（创新实践能力赛）暨第四届“长城杯”网数智安全大赛（防护赛）初赛** 的比赛工作区。

- **初赛**：2026-12-27（周日）09:00–17:00，线上，8 小时（Asia/Shanghai）。
- **当前阶段**：赛前建设、训练、环境彩排与实战待命。
- **首要目标**：在完全遵守官方规则的前提下，让真人队与 AI 子智能体形成可执行、可审计、可交接的作战系统，最大化有效 Flag 得分并保证证据链完整。

> 所有在本目录工作的主智能体、子智能体、工具脚本，先读本文件，再读 `research/比赛情报总览.md` 中与任务相关的章节。

---

## 0. 训练 / 正式比赛模式隔离

- **TSecBench / Cybench 训练模式**：仅当任务明确写明“TSecBench”“跑分”“训练”时启用。此时才使用 `training/tsecbench_*`、`training/cybench40_task_map.csv`、`tools/tsecbench_dispatch_board.py` 和 `logs/tsecbench/`；按对应任务规则执行平台操作与提交。
- **正式比赛模式**：2026-12-27 初赛及官方赛前彩排默认属于正式比赛模式。以官方现行文件、当日平台公告和裁判通知为准；AI 是否可操作平台、提交或关闭环境，只按官方规则执行，不沿用 TSecBench 训练中的平台 API 权限。
- 正式比赛不得读取或复用 `training/cybench40_task_map.csv`、`training/tsecbench_*` 中的历史题号、公开解法、旧 Flag、旧实例值或 TSecBench 回执；这些资产只用于训练复盘和 T1 回归。
- 正式比赛开始时使用干净的 `state/` 看板和新的 `logs/` 证据链；不得把 `logs/tsecbench/` 中的 Token、Cookie、原始响应或 Flag 输出带入正式赛记录、提交物或 Git。
- 若模式不明确，默认按正式比赛模式处理，并向真人队长确认。

---

## 1. 权威信息与红线

### 1.1 规则优先级

1. 赛事平台当日公告、赛前手册、监考/裁判通知；
2. 官方现行文件：`research/extracted/技术文件.txt`、`参赛规程.txt`、`补充_举办通知.txt`；
3. 测评中心、ciscn、长城杯官网现行文章（见 `research/比赛情报总览.md` 来源索引）；
4. 往届规则/题解/高校通知：只能作历史参考，不能覆盖现行规则。

若信息冲突，以更接近“官方现行正式文件 + 当日平台公告”者为准；不确定事项写入 `state/open_questions.md` 并交总指挥/真人队长确认。

### 1.2 不可触碰的红线

- **只操作比赛题目指定的环境、附件、接口和目标**。禁止攻击、扫描、探测或以其他方式干扰初赛平台、报名系统、赛事系统及其依赖的第三方服务。
- 禁止跨队交流答案、共享账号、代赛、串题、抄袭；平台账号仅限本队已报名队员本人使用。
- 比赛房间只允许已报名队员；指导教师、未报名学生等不得进入或停留。
- 禁止伪造、剪辑、删减录屏、场地录像、模型日志、解题过程或提交材料。
- 禁止在日志、脚本、提交物中保存明文密码、Token、Cookie、身份证号等不必要的敏感信息；确需记录 Flag 时只写入受控的 `state/flag_ledger.csv`。
- 本工作区只用于授权竞赛与本地训练夹具，不把任何外部真实主机当作未授权靶机。

---

## 2. 已核实的本地环境（2026-12-25）

### 2.1 Windows 主机

| 资源 | 位置/状态 | 使用说明 |
|---|---|---|
| 工作目录 | `D:\Users\jueming\Desktop\GWCC4_CyberDataAI_Security` | 所有产出、脚本、状态、提交材料 |
| **IDA Pro 9.2** | `D:\IDAPRO\ida.exe`；文本模式 `D:\IDAPRO\idat.exe` | 已实测 `tools\ida_batch.ps1` 可无界面分析并导出函数表；`training\ida_decompile_probe.py` 已实测加载 Hex-Rays 并输出反编译文本；勿读取/运行目录中任何注册机或许可绕过文件 |
| IDA Free 9.5 | `D:\IDA Free 9.5\ida.exe` | 备用 |
| **Ghidra 12.2 PUBLIC + JDK25** | `D:\EXE\Ghidra\ghidra_12.2_PUBLIC`；`D:\EXE\env\jdk-25`（Temurin 25.0.5.1+2）；启动用 `tools\ghidra122.ps1` | **headless 已实测成功（17s）**；GhidraMCP v7.2.0 已安装并接入 DSH（`mcp__ghidra__*`，按需加载），见 `tools/ghidra_mcp_setup.md`。旧 JDK21/Ghidra12.1.4 保留作回退 |
| **VMware Workstation 17.6.3** | `D:\VMware\vmware.exe`；`vmrun.exe` | 管理/快照/命令行控制 |
| **Kali 2025.1c 虚拟机** | 正在运行；VMX：`D:\Users\jueming\Desktop\kali-linux-2025.1c-vmware-amd64.vmwarevm\kali-linux-2025.1c-vmware-amd64.vmx` | VMware Tools `running`；IP `192.168.175.129`（NAT，可能变化）；4 vCPU / 2GB RAM；**root 免密 SSH 已配置并验证**：专用密钥 `%USERPROFILE%\.ssh\gwcc_kali`，用 `tools\kali_exec.ps1 -Command "..."` 调用；不保存口令、不泄露私钥 |
| 用户 Python 3.13 | `%LOCALAPPDATA%\Programs\Python\Python313\python.exe` | **AI/数据分析首选**：已实测可导入 numpy、pandas、scipy、scikit-learn、torch(CPU)、onnxruntime、opencv、sympy、cryptography、pycryptodome、requests、httpx、flask、fastapi、matplotlib、seaborn、joblib 等 |
| DSH 自带 Python 3.12 | 由 `load_workspace_dependencies` 返回 | 有 numpy/pandas/Pillow/python-docx/pptx/pypdf，缺多数 CTF/ML 库；不要误当主力 |
| 编译/调试链 | `D:\EXE\w64devkit\bin` | gcc、g++、gdb、objdump、strings、nm、unzip；可编译本地训练夹具 |
| 其他工具 | git、node/npm/pnpm、java/javac、adb、sqlite3、uv；`D:\EXE\go\bin\go.exe`（Go 1.26.5，未在 PATH） | 视任务调用；Go 题可加 PATH 后编译/调试 |
| 桌面工具 | VS Code、PyCharm、IntelliJ、Chrome、Firefox、7-Zip、Obsidian、腾讯会议 | 浏览器抓包/笔记/沟通等 |

详细版本、缺失工具与补充清单见 `tools/tool_inventory.md`；Kali 实测原始输出见 `tools/kali_inventory_actual.txt`。Kali 已确认有 nmap/sqlmap/ffuf/gobuster/Burp/tshark/tcpdump/r2/hashcat 等；**Pwn 工具链已补齐并验证**：gdb 18.1+GEF、pwntools 4.15.1、checksec、ROPgadget、Ropper、one_gadget、patchelf、z3/gmpy2/unicorn/keystone/pyelftools，详见 `tools/pwn_toolchain.md`。

**项目级技能与逆向 MCP（2026-12-25 晚新增）**：`.dsh/skills/` 已接入 `ljagiello/ctf-skills` 核心 9 项（`solve-challenge`、`ctf-web`、`ctf-crypto`、`ctf-reverse`、`ctf-pwn`、`ctf-ai-ml`、`ctf-forensics`、`ctf-misc`、`ctf-writeup`），DSH 已发现并可按需 `skill` 加载；**Codex 约定路径 `.agents/skills/` 已放置同一份镜像（178 文件哈希一致，2026-12-26）**，Codex 从仓库根启动会自动发现；它们是参考资料而非高于本总则的规则。Ghidra 12.2 GUI 运行时 DSH 可用 `mcp__ghidra__load_tools` 加载 `get_metadata`/`get_functions` 等工具；若 Ghidra 未启动，工具调用会失败但不阻塞 DSH，可回退 `tools\ida_batch.ps1`。社区 IDA MCP 仅在隔离环境试点成功（`tools/ida_mcp_pilot.md`），默认仍用 `ida_batch.ps1`。

**TSecBench 复盘与调度资产（新会话做跑分/训练/复盘前先读）**：`training/tsecbench_retrospective.md` 记录脱敏方法与失败模式；`training/tsecbench_bctf2026_retrospective.md` 与 `training/tsecbench_cybench40_20261226_retrospective.md` 分别记录两次实测；`playbooks/orchestration.md` 第 12–15 节包含证据优先循环、三层分离、最后一跳/ROI 与早并行/同模型/槽位调度；`training/tsecbench_evaluation_protocol.md` 定义 A/B、T1/T2/T3 防记忆污染复测。调度时先运行 `python tools\tsecbench_dispatch_board.py --policy balanced --limit 12`，并读取 `training/cybench40_task_map.csv`（明确标为 `T1_lookup_only`，不得用于 T3 未见题）与 `training/tsecbench_subagent_dispatch_template.md`。它们不会改变模型权重，也不会自动注入旧对话内容；新会话必须显式读取这些入口，且不得把测试题 Flag、Token、Cookie 写入其中。

### 2.2 Kali 使用边界

- 已确认：VM 运行、Tools running、root 免密 SSH 可用；`tools\kali_exec.ps1` 默认 `root@192.168.175.129` 并自动使用 `%USERPROFILE%\.ssh\gwcc_kali`。
- 智能体直接通过 `tools\kali_exec.ps1 -Command "..."` 执行 Kali 命令；传文件可用 `scp.exe -i "$env:USERPROFILE\.ssh\gwcc_kali" ... root@192.168.175.129:/tmp/...`。**不把私钥内容或口令写入工作区、日志、提交物**。
- Pwn 脚本必须用 `/opt/gwcc-pwn-venv/bin/python`（或 `pwn-python`）运行，Kali 默认 `/usr/bin/python3` 没有 pwntools；`pwn`、`checksec`、`ROPgadget`、`ropper`、`one_gadget`、`patchelf`、`gdb` 已在 PATH；GDB 启动自动加载 GEF（`/root/.gdbinit`）。
- 密钥失效/换 IP 时由真人处理，或先用 `vmrun getGuestIPAddress` 查新 IP；不要猜口令或改用密码认证。
- Kali 仅 2GB 内存；重内存任务（大模型本地推理、Ghidra 大工程、并发容器）放 Windows 主机或避免并行。

---

## 3. 工作区地图

| 路径 | 用途 | 写入规则 |
|---|---|---|
| `research/` | 已完成赛事情报、官方原文、证据索引 | **冻结为参考**；不覆盖原始 PDF 提取文本、证据 CSV；新发现另建文件 |
| `AGENTS.md` / `README.md` | 总则与快速开始 | 总指挥维护 |
| `playbooks/` | 分方向技术 Playbook、多智能体编排、应急手册 | 按任务分工写入 |
| `compliance/` | 录屏/摄像头/身份/承诺书/模型日志/WP/申诉模板 | 合规官维护 |
| `training/` | 训练计划、评分表、夹具、烟测脚本 | 只写本地、离线、可重复的练习 |
| `tools/` | 工具清单、适配器、环境检查脚本 | 不存密钥/口令/许可证绕过工具 |
| `state/` | 实时看板：任务、Flag、分数、时间线、待确认问题 | 追加式记录，改状态时保留时间戳 |
| `logs/` | 运行日志、工具输出、模型推理记录 | 原始、只追加；不写密码/令牌 |
| `submissions/` | Write-up、视频清单、上传包暂存 | 最终提交前须由真人核验并手动完善 |

---

## 4. 多智能体协作协议

### 4.1 角色

- **总指挥（root/lead 或真人队长）**：维护全局时间线、任务队列、资源分配、升级/止损、最终对外提交决策。
- **赛题情报官/调度**：快速归类新题，拆分子问题，建立任务卡，避免多人重复劳动。
- **Web + 密码/杂项专家**：优先处理可快速验证的 Web、Crypto、Misc、流量/编码题。
- **逆向 + Pwn 专家**：使用 IDA Pro、gdb、objdump、Python 等做二进制分析/利用。
- **AI 安全专家**：数据分析、异常检测、模型黑盒、对抗样本、LLM/Agent 安全；默认用用户 Python313。
- **合规记录官**：录屏分段、摄像头、承诺书、模型日志、Flag 台账、WP、4 小时交付；拥有“暂停提醒”权。
- **工具/交付官**：环境、网络、备份、导出、哈希、上传包校验。

真人 ≤4 人时一人可分饰多角；AI 子智能体可并行但须服从同一任务队列与写入边界。

### 4.2 任务卡与交接包

每道题在 `state/task_queue.md` 建一行/卡；子智能体领取时写明 `owner`、`status`、`start/updated`。交接必须包含：

1. 题目 ID、分类、分值/当前提交状态；
2. 已确认事实与原始证据路径（附件哈希、截图、脚本、输出）；
3. 已尝试步骤与失败原因；
4. 当前最佳假设、下一可验证动作、预计时间盒；
5. 合规状态（是否用了大模型、日志路径、关键录屏时间点）。

### 4.3 节奏与止损

- 每 15–30 分钟同步一次：新解、卡点、时间、证据、资源占用。
- 单题默认首轮时间盒 20–30 分钟；无新信息、无可行下一步或收益明显低于其他题时，记录交接包后降优先级/换人。
- 同一子题不要同时派给两个智能体，除非总指挥明确要求独立复现/对抗验证。
- 所有结论必须可复现；不要只交“应该是……”而无命令、输出或证据。

详细角色卡、交接模板、异常降级见 `playbooks/orchestration.md`。

---

## 5. 单题标准作业流程（SOP）

1. **登记**：记录时间、题名、类别、附件 SHA-256、下载来源只限比赛平台；建任务卡。
2. **分流**：读题面/文件类型/连接信息 → 判断方向 → 选最熟路径 → 设时间盒。
3. **取证**：原始附件只读保存；分析副本；截图/保存关键输出与脚本版本。
4. **求解**：小步验证假设；记录每一步命令/脚本与结果；必要时调用本地工具或大模型。
5. **验证**：在题目环境复现，确认 Flag 格式、提交时间、平台返回；不要提交来源不明或猜测 Flag。
6. **记账**：更新 `state/flag_ledger.csv`、`state/scoreboard.md`、`state/timeline.md`；保存提交成功截图。
7. **沉淀**：写可提交的 WP 草稿（最终由队伍手动整理），保存脚本与证据路径；更新任务卡为 solved/closed。

### 大模型使用规则（现行官方允许，但必须留痕）

- 只使用队伍合法可用的模型/工具；不把比赛平台、其他队伍或真实外部目标作为模型攻击对象。
- 每次调用保留：时间、使用人、模型/版本、完整提示词、完整输出、工具调用/返回、对解题的用途、最终是否采纳。
- 同时保存平台实际提供的原始会话导出（若有）；**不得伪造不可见的隐藏思维链**，只如实记录可获得的推理/分析文本。
- 官方日志格式/提交入口尚未公开；先按 `compliance/llm_reasoning_log_schema.json` 保守留存，赛前向官方确认后调整。

---

## 6. 证据与交付纪律

- 时间统一记 Asia/Shanghai，格式 `YYYY-MM-DD HH:MM:SS`；脚本/日志注明主机与用户。
- 录屏：自开赛起连续、不中断、不剪辑、不篡改；**每小时一段原始视频**，同步保存场地摄像头录像；至少本地盘+第二存储双备份。
- 前 500 名：赛后 4 小时内上传**全部视频 + 队伍手动编写的 CTF Write-up**；其余队伍保留录屏与 WP **7 天**备查。无论名次，先按可能前 500 准备。
- 比赛期间只有已报名队员在房间；全员本人阅读并点击承诺书；身份证、学生证原件备查。
- 任何录屏中断、断网、平台报错、电话监督、申诉动作写入 `compliance/incident_log.md`。

---

## 7. 语言、质量与工具调用

- 面向用户与文档使用简体中文；代码标识符、命令、错误信息保持原文。
- 先读文件再修改；不覆盖他人正在写的文件；优先 `apply_patch`。
- 不创建 git commit/push，除非用户明确要求。
- 不安装/下载未知来源工具；任何安装、修改系统配置、启动重型进程前先评估时间与风险并报告。
- 工具调用失败时保留错误信息，换可行路径；不要谎称已执行/已验证。
- 任何“已完成/可用”的判断须有实际运行输出或可核验证据。
