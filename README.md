# GWCC4 CyberDataAI Security · 初赛智能体作战工作区

本目录已从“赛事情报研究区”升级为 **长城杯防护赛初赛智能体协同工作区**。目标：把真人队 + 多个 AI 子智能体 + 本机 IDA Pro/Ghidra + VMware Kali + Python AI 工具组织成一套可执行、可交接、可审计的 8 小时作战系统。

> **比赛**：2026-12-27（周日）09:00–17:00，线上，8 小时，Asia/Shanghai。  
> **当前状态**：环境与训练脚手架已落地；IDA Pro 无界面分析/反编译、AI 离线烟测、Kali root 免密自动化、Kali Pwn 工具链与 ret2win、**JDK25 + Ghidra12.2 + GhidraMCP v7.2.0 的 DSH 端到端调用**、**9 个 CTF 项目技能动态加载**均已验证通过；真实录屏/备份彩排与官方未知项确认待完成。

**最新战备结论**：见 [state/readiness_report.md](state/readiness_report.md)（CONDITIONAL GO）。

**新会话 / 队友交接**：先读 [HANDOFF.md](HANDOFF.md)，其中包含新对话启动提示、可打包内容、必须排除的凭证/证据以及本机依赖说明。

## 1. 先读哪几份

| 顺序 | 文件 | 作用 |
|---:|---|---|
| 1 | [AGENTS.md](AGENTS.md) | 所有智能体的总则：规则红线、环境地图、角色、SOP、证据纪律 |
| 2 | [比赛情报总览](research/比赛情报总览.md) | 现行官方规则、晋级公式、往届考情、待确认事项 |
| 3 | [多智能体 8 小时作战手册](playbooks/orchestration.md) | 角色/权限/合并、任务锁、交接卡、15/30/60 分钟节奏、异常降级 |
| 4 | [AI 执行手册](playbooks/ai_execution.md) | 队友 AI 会话统一入口：必读顺序、硬门禁、执行循环、可复制的启动提示词 |
| 5 | [工具盘点与缺口](tools/tool_inventory.md) | 本机/Kali/Python 实际可用工具、缺失项与补齐优先级 |
| 6 | [约 40 小时训练课程表](training/curriculum.md) 与 [评分表](training/rubric.md) | 从现在到开赛的逐小时计划、三场模拟、GO/NO-GO |

## 2. 五大方向 Playbook

- [技术核心：密码学及杂项 / Web / 逆向 / Pwn](playbooks/tech_core.md)
- [AI 安全：数据分析 / 异常检测 / 模型黑盒 / 对抗样本 / 模型窃取 / 溯源 / LLM 与 Agent](playbooks/ai_security.md)
- [多智能体协同与全赛程调度](playbooks/orchestration.md)

## 3. 合规与交付

入口：[compliance/README.md](compliance/README.md)。

- [赛前/赛中/赛后检查单](compliance/preflight_checklist.md)
- [证据命名与哈希备份规范](compliance/evidence_naming.md)
- [大模型推理日志 Schema](compliance/llm_reasoning_log_schema.json) 与 [模板](compliance/llm_reasoning_log_template.md)
- [手动 Write-up 模板](compliance/writeup_template.md)
- [异常/电话监督/申诉记录](compliance/incident_log.md)
- [身份核验与承诺书](compliance/commitment_and_identity.md)

实时状态模板在 [state/](state/README.md)：任务队列、Flag 台账、计分板、时间线、待确认问题、角色登记、任务锁。

## 4. 已验证的本地能力

| 能力 | 实测结果 |
|---|---|
| **IDA Pro 9.2 无界面分析** | `tools/ida_batch.ps1` 批处理分析自建夹具 `training/fixtures/ida_smoke.exe`，退出 0，导出 21 个函数，定位 `main`、`check_code` |
| **IDA Pro Hex-Rays** | `training/ida_decompile_probe.py` 在 `idat` 内加载 Hex-Rays 并输出反编译文本 |
| **AI 安全离线烟测** | 用户 Python 3.13 运行 `training/smoke_ai.py`：`PASS (3/3)`，固定种子/摘要，进程级禁网 |
| **Kali Pwn 工具链** | gdb 18.1+GEF、pwntools 4.15.1、checksec、ROPgadget 7.7、Ropper 1.13.13、one_gadget 2.1.1、patchelf、z3/gmpy2/unicorn/keystone/pyelftools 全部安装；本地 ret2win 实测 `PWNTOOLS_RET2WIN_OK` |
| **用户 Python AI 栈** | numpy/pandas/scipy/scikit-learn/torch(CPU)/onnxruntime/opencv/sympy/transformers/openai 等可导入 |
| **Ghidra 12.2 + JDK25 + MCP** | 已升级至 Ghidra12.2 PUBLIC / Temurin JDK25；headless 分析夹具成功；GhidraMCP v7.2.0 扩展+bridge 已装，DSH 通过 `mcp__ghidra__get_metadata`/`get_functions` 实际查询成功；详见 [tools/ghidra_mcp_setup.md](tools/ghidra_mcp_setup.md) |
| **项目技能包** | `.dsh/skills/`（DSH）与 `.agents/skills/`（Codex，同一份 9 项镜像）已接入 `ljagiello/ctf-skills` 核心 9 项；DSH 已发现并成功加载 `ctf-writeup`；详见 [tools/ctf_skills_integration.md](tools/ctf_skills_integration.md) |
| **社区 IDA MCP 试点** | 隔离环境 `idalib-mcp --stdio` 在 IDA9.2 上握手/查询成功；默认仍保留 `ida_batch.ps1`，详见 [tools/ida_mcp_pilot.md](tools/ida_mcp_pilot.md) |
| **VMware / Kali** | **root 免密 SSH 已配置并验证**：`tools/kali_exec.ps1 -Command "id"` 返回 `uid=0(root)`；已盘点 Kali 内 nmap/sqlmap/ffuf/gobuster/Burp/tshark/tcpdump/r2/hashcat 等 |

复现命令见 [training/README.md](training/README.md) 与 [tools/README.md](tools/README.md)。

## 5. 还需要什么：按优先级

### P0 · 今天完成

1. ~~**Kali 自动化通道**~~：**已完成并验证**。专用密钥 `%USERPROFILE%\.ssh\gwcc_kali`；内部盘点见 [tools/kali_inventory_actual.txt](tools/kali_inventory_actual.txt)，使用说明见 [tools/kali_setup.md](tools/kali_setup.md)。
2. **录屏/摄像头/备份彩排**：独立录屏软件或相机、场地摄像头、第二块物理盘/可靠第二存储；实测 ≥60 分钟连续录屏、整点分段、双备份可读。
3. **官方未知项**：[state/open_questions.md](state/open_questions.md) 中平台网址/登录、理论题、分值/动态分、大模型日志格式/入口、WP/视频提交入口，由队长向学校管理员/官方群确认。
4. **大模型留痕链路**：选定可导出完整会话的模型入口，实测“提示→输出→原始导出→SHA-256→规范化日志”，比赛日实时写入。

### P1 · 建议补齐（先确认 Kali 是否已有）

- Web/流量：Kali 已有 Burp、sqlmap、ffuf、gobuster、whatweb、httpx、nmap、tshark、tcpdump、r2 等，可直接经 `kali_exec.ps1` 调用；Windows 原生同类工具仍缺。
- Pwn/逆向：**Kali 核心 Pwn 链已补齐并验证**（[tools/pwn_toolchain.md](tools/pwn_toolchain.md)）；Windows 侧纯 Python 扩展仍可选装隔离 `.venv-ctf`，不影响 Kali 主攻。GDB 默认加载 GEF；未装 pwndbg 以避免插件冲突。
- Ghidra 已升级到12.2+JDK25并接入 MCP；官方 Hex-Rays IDA MCP 要求 IDA≥9.4，本机9.2不适用；社区 IDA MCP 仅作备选试点。
- 若 Kali 暂不可用，可在工作区建隔离 `.venv-ctf` 安装纯 Python 扩展，不改系统 Python；装完冻结版本并烟测。

### P2 · AI 可选增强

- 现有 sklearn/torch/onnxruntime 足够做通用表格分析、异常检测、黑盒探测、对抗样本。
- 若题目给 XGBoost/LightGBM 模型或需要可解释性，临时在隔离环境装 `xgboost`/`lightgbm`/`statsmodels`/`shap`/`lime`；本机当前未装。
- 不建议赛前临时搭本地大模型：主机无 CUDA，Kali 仅 2GB 内存。

## 6. 多智能体如何启动

- 先看 [“多智能体全策”说明](playbooks/agents_explainer.md)：它不是官方术语，也不需要从零搭平台；DSH 已提供子智能体调度，工作区提供角色、规范和评估。
- 本工作区已用 5 个并行子智能体完成：工具盘点、四大技术方向 Playbook、AI 安全 Playbook+烟测、合规证据链、编排与训练评分；另保留前期 3 个情报子智能体成果。
- 比赛日由总指挥按 [playbooks/orchestration.md](playbooks/orchestration.md) 派发任务卡；所有子智能体先读 `AGENTS.md`，领取任务时登记 `state/task_queue.md` 与 `state/agent_registry.md`，交接必须带证据路径、已试步骤、下一步与合规状态。
- AI 子智能体不持有平台账号、不代点承诺书、不直接提交 Flag；账号操作、Flag 提交与最终材料由已报名真人完成，并保留平台回执。

## 7. 目录速览

```text
AGENTS.md              总则（所有智能体必读）
README.md              本文件
research/              已冻结的赛事情报、官方原文、证据索引
playbooks/             tech_core.md / ai_security.md / orchestration.md
compliance/            检查单、日志 Schema、WP 模板、异常与申诉
training/              curriculum / rubric / smoke_ai / IDA 夹具
tools/                 工具清单、IDA/Kali 适配器
state/                 实时任务、Flag、计分、时间线、待确认问题
logs/                  运行日志与模型记录（比赛日使用）
submissions/           Write-up/视频/日志/上传包暂存
```

> 重要：所有训练材料均为本地/合成夹具，不是正式赛题；旧题解/往届 flag 不得当作本届答案。工作区文档是队内执行方案，不替代官方规则与裁判通知。
