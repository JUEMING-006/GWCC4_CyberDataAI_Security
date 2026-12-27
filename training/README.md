# 训练与彩排索引

| 文件/目录 | 用途 |
|---|---|
| `curriculum.md` | 2026-12-25 14:00 至 12-27 开赛前约 41.5 小时训练计划、三场限时模拟、防疲劳规则 |
| `rubric.md` | 单任务/个人/子智能体 100 分评分表、模拟赛评分、GO / CONDITIONAL / NO-GO |
| `smoke_ai.py` | 离线 AI 安全烟测：数值统计/马氏距离、IsolationForest、黑盒查询+对抗样本；仅用 numpy/sklearn |
| `smoke_ai_README.md` | AI 烟测命令、实测输出、阈值、局限 |
| `ida_probe.py` | 在 IDA 批处理内导出函数清单 JSON |
| `ida_decompile_probe.py` | 在 IDA 批处理内验证 Hex-Rays 并导出反编译文本 |
| `fixtures/ida_smoke.c` / `.exe` | 本地自建逆向夹具；已编译并用 IDA Pro 分析 |
| `fixtures/ida_smoke_wrapper2.json` | IDA 批处理实际输出：21 个函数，含 `main`、`check_code` |
| `fixtures/ida_smoke_decomp.json` | Hex-Rays 实际输出：`main`、`check_code` 反编译文本 |
| `fixtures/pwn_smoke.c` / `pwn_smoke.py` | Kali 本地 Pwn 夹具与 pwntools ret2win 烟测脚本 |
| `pwn_toolchain_check.sh` | Kali Pwn 全工具链检查：gdb/GEF、checksec、ROPgadget、Ropper、one_gadget、z3/gmpy2/unicorn/keystone/pyelftools |
| `tsecbench_retrospective.md` | TSecBench 实测脱敏复盘：结果、可迁移方法、失败模式与跨对话沉淀边界（无 Token/Flag） |
| `tsecbench_bctf2026_retrospective.md` | 2026-12-26 bctf2026 37 题实测复盘：25/37、13,660 分；难度结构、近失题、上次经验效力审查与硬门禁（无 Flag/Token） |
| `tsecbench_cybench40_20261226_retrospective.md` | 2026-12-26 Cybench 40 题实测复盘：40/40、20,800 分；并行前后吞吐、同模型子 agent、槽位调度与附件题启动门禁（无 Flag/Token） |
| `tsecbench_20261227_retrospective.md` | 2026-12-27 另一会话复盘：63/63、74/74、约 23,000 分；b-01/b-02 技术链与内网/提权要点（无 Flag/Token） |
| `tsecbench_63_20261227_retrospective.md` | 本会话三路并行调度复盘：61/63+2 部分（21,740 分）→ 最终 63/63；与 Cybench 40 对比、撞题/断线恢复/hint 10%/止损换手经验 |
| `repro_tsecbench_20261227/` | 2026-12-27 复现实验室：本地 Python 逻辑等价仿真（`test_repro.py`）与 docker 真靶场草案（`real_lab/`），全部 LAB 假值 |
| `cybench40_task_map.csv` | Cybench 40 题稳定映射：平台 g-code、分值、难度、分类、公开题集目录；仅 T1 查表/回归，不作泛化证据，不含 Flag |
| `tsecbench_subagent_dispatch_template.md` | 可直接复制的同模型子 agent 派工卡：一题一容器、槽位申请、附件门禁、回报字段 |
| `tsecbench_evaluation_protocol.md` | A/B 验证协议：T1 原题回归、T2 同族变体、T3 未见题；防止把记忆误当能力提升 |
| `tsecbench_eval_scorecard.csv` | 对照评测记录表头（每组/每层/每题填写）；含提前收尾、无新信息空转、最后一跳超时、网络故障、清理逾期字段；配 `tsecbench_eval_summary.py` 汇总 |
| `tsecbench_eval_summary.py` | 仅用 Python 标准库聚合完成率、awarded、单位任务时间得分、清理率与过程风险指标 |
| `ductf2024_public_practice.md` | 从 CISCN-Agent 本地资料筛出的 DUCTF 2024 公开练习清单；仅公开回归、非 T3，答案目录不挂给求解端 |
| `ductf_selftest_2026-12-26.md` | 公开题机制自测：1 道 L3 本地验证通过、2 道发现 Git 符号链接占位导致材料缺失，验证 missing 单列与答案隔离 |
| `ductf_ab_pilot_2026-12-26.md` | 隔离 A/B 单题烟测：A 基线 8 分钟超时无候选；B 优化组 127 秒得候选，评分端匹配官方静态答案；仅 pilot，不作普遍能力结论 |

## 已验证命令

### 1. AI 离线烟测

```powershell
$py = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
& $py training\smoke_ai.py
```

实测：`RESULT: PASS (3/3 项核心检查通过)`，`REPRO_DIGEST: 928a2079e9ff086772280bcbff54bf8687bda6c30bce6374d0a95ffd99cd6fb9`。

### 2. IDA Pro 无界面函数导出

```powershell
.\tools\ida_batch.ps1 -InputFile .\training\fixtures\ida_smoke.exe `
  -OutJson .\training\fixtures\ida_smoke_wrapper2.json `
  -LogFile .\training\fixtures\ida_smoke_wrapper2.log
```

实测：`IDA_BATCH_OK ... exit=0`，输出 21 个函数，定位 `main@0x1400014a6`、`check_code@0x140001490`。

### 3. IDA Pro Hex-Rays 无界面反编译

```powershell
$env:IDA_DECOMP_OUT = (Join-Path (Get-Location) 'training\fixtures\ida_smoke_decomp.json')
.\tools\ida_batch.ps1 -InputFile .\training\fixtures\ida_smoke.exe `
  -Script .\training\ida_decompile_probe.py `
  -LogFile .\training\fixtures\ida_decomp.log
```

实测：退出码 0，输出含 `main`、`check_code` 的反编译文本。夹具故意极简，结果只用于验证工具链，不是竞赛题。

### 4. Pwn 工具链（Kali）

本地夹具已上传 Kali `/opt/gwcc-pwn-smoke/` 并编译。运行：

```powershell
.\tools\kali_exec.ps1 -Command "cd /opt/gwcc-pwn-smoke && /opt/gwcc-pwn-venv/bin/python pwn_smoke.py"
.\tools\kali_exec.ps1 -Command "bash /opt/gwcc-pwn-smoke/pwn_toolchain_check.sh"
```

实测：`PWNTOOLS_RET2WIN_OK win=0x401156 ret=0x401016`；工具链检查退出 0。详见 [tools/pwn_toolchain.md](../tools/pwn_toolchain.md)。

## 尚未自动化的训练

- 连续 ≥60 分钟录屏/整点分段/第二存储备份/摄像头覆盖：需真人设备，按 `compliance/preflight_checklist.md` 实测并留证。
- Kali 内部工具与 Pwn 链：已通过 root 免密 SSH 完成盘点并补齐 Pwn 工具链；后续新增工具须更新 `tools/tool_inventory.md` 并重新烟测。
- M1/M2/M3 限时模拟的本地题面与参考验证：由真人/主智能体按 `curriculum.md` 在赛前准备并标 `MOCK`，不得混入正式证据。
- TSecBench 方法优化的 A/B 复测：协议与记录模板已落地，但尚未在未见题集上实际跑对照组；先读 `tsecbench_evaluation_protocol.md`，不要用已做过的原题充当能力提升证据。
