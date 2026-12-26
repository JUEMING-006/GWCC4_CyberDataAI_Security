# 新会话 / 队友交接入口

> 本文件用于把当前工作区的方法、复盘和工具交给**新会话**或**队友**。  
> 重要：工作区文档不会自动进入新会话上下文；新会话必须显式读取本文件列出的入口。模型权重不会因本次复盘改变。
>
> **模式选择**：TSecBench/Cybench 训练才使用训练映射、训练日志和训练平台流程；2026-12-27 正式初赛默认按正式比赛模式，忽略 `training/cybench40_task_map.csv`、`training/tsecbench_*` 中的历史题号/解法/旧 Flag 与 `logs/tsecbench/`，以官方规则和 `playbooks/ai_execution.md` 为准。

## 1. 同工作区开新对话

新会话请先发送下面这段启动提示（按实际任务替换最后一行）：

```text
请先读取本工作区的 AGENTS.md 和 HANDOFF.md，再读取：
0. playbooks/ai_execution.md（AI 执行手册：硬门禁、执行循环、启动提示词）
1. training/tsecbench_bctf2026_retrospective.md
2. training/tsecbench_cybench40_20261226_retrospective.md
3. playbooks/orchestration.md 第 12–15 节
4. training/tsecbench_evaluation_protocol.md
5. training/tsecbench_subagent_dispatch_template.md
6. training/cybench40_task_map.csv（仅 T1 查表/回归，T3 未见题禁用）
7. tools/tsecbench_dispatch_board.py 与 tools/tsecbench_dispatch_board.md（运行 TSecBench 时）
8. tools/vpn_guard.ps1（需要检查靶场连通性时）

执行时遵守第 14–15 节硬门禁：先读静态证据；拿到强原语后先列最后一跳清单；低分值题限时；验证/并发接口熔断；TSecBench 跑分尽早启用三路同模型子 agent，一题一容器、完成后立即提交并 close；T1 映射不得作为 T3 泛化证据；只有平台或我明确结束才收尾。
本次任务：<在这里写具体任务>
```

正式比赛启动时，建议把最后一行写成：

```text
今天是正式比赛，不是 TSecBench 训练；按 AGENTS.md、HANDOFF.md、playbooks/ai_execution.md 和官方规则执行。不要使用 training/cybench40_task_map.csv、training/tsecbench_* 历史题解或 logs/tsecbench/ 旧证据。
```

同工作区的新会话可以复用：

- `AGENTS.md`、`README.md` 中的规则、环境和角色约定；
- `.dsh/skills/`（DSH）与 `.agents/skills/`（Codex）下的项目级 CTF 技能；
- `playbooks/`、`training/`、`tools/`、`compliance/` 中的方法、脚本和模板。

## 2. 打包给队友：可以带走的

推荐打包以下内容（保留相对目录结构）：

- `AGENTS.md`、`README.md`、`HANDOFF.md`
- `.dsh/skills/` 与 `.agents/skills/`：项目级 CTF 技能（DSH 从根目录启动读前者；Codex 从仓库根启动自动扫描后者）
- `playbooks/`：尤其是 `orchestration.md` 第 12、14、15 节
- `training/`：`tsecbench_retrospective.md`、`tsecbench_bctf2026_retrospective.md`、`tsecbench_cybench40_20261226_retrospective.md`、`tsecbench_subagent_dispatch_template.md`、`cybench40_task_map.csv`、`tsecbench_evaluation_protocol.md`、`tsecbench_eval_scorecard.csv`、`tsecbench_eval_summary.py` 等
- `tools/`：`kali_exec.ps1`、`vpn_guard.ps1`、`tsecbench_dispatch_board.py`、`tsecbench_dispatch_board.md` 及工具说明/模板
- `compliance/` 与 `state/README.md`、`state/verification_levels.md` 等模板性文件

这些文件提供的是**方法、检查表、脚本和评测口径**，不是题目答案或模型权重。

## 3. 打包前必须排除/脱敏的内容

不要把真实比赛/靶场凭证和未脱敏证据直接发给队友：

- `state/flag_ledger.csv`（Flag 台账）
- `logs/`（尤其是 `logs/tsecbench/` 下的 Cookie、Token、原始响应、平台回执、flag 输出）
- 任何 `.ovpn`、VPN 配置、私钥、`.pem`、`.key`、Cookie/Token 文件
- 平台 `BENCHMARK_TOKEN`、账号密码、会话 Cookie
- 队友无权使用的平台账号或队伍内部账号

如果确实要共享某道题的过程证据，请另建**脱敏副本**：去掉 Flag、Token、Cookie、密码、VPN 配置、平台账号和与本队无关的信息，再打包；不要直接把整个工作区压缩发送。

## 4. 哪些东西不会随文件夹自动带走

| 依赖 | 是否随工作区打包 | 队友需要做什么 |
|---|---|---|
| 方法/复盘/检查表/模板 | 是 | 新会话显式读取 `HANDOFF.md` 和入口文件 |
| `.dsh/skills` / `.agents/skills` 项目技能 | 是 | DSH 从根目录启动读 `.dsh/skills`；Codex 从仓库根启动自动发现 `.agents/skills` |
| IDA Pro / Ghidra / JDK / Kali VM | 否 | 按 `tools/` 文档在本机安装或配置 |
| Ghidra MCP、宿主 profile 配置 | 否（属于本机/本 profile） | 按 `tools/ghidra_mcp_setup.md` 重新配置 |
| Python 第三方包（如逆向/OCR/区块链库） | 否（属于本机环境） | 按脚本依赖在隔离环境安装并烟测 |
| Kali SSH 密钥、`tools/kali_exec.ps1` 的默认主机 | 否（密钥不在工作区） | 队友生成自己的密钥，使用 `-Target`/`-IdentityFile` 或更新本地配置 |
| VPN 配置与网络 | 否 | 队友使用自己的合法接入配置，并先跑 `vpn_guard.ps1` 验证 |
| 模型权重/隐式记忆 | 否 | 不会因本工作区文件改变；不要把文档当作能力提升证明 |

## 5. 队友上手验收

clone 后先在仓库根目录运行一键环境体检（默认本地只读、不联网）：

```powershell
.\tools\env_check.ps1
```

它检查仓库内容、Git、Python 与常用包、本机工具链、IDA/Ghidra/JDK、Kali SSH 密钥等，在控制台输出 PASS/WARN/FAIL/SKIP，并把 Markdown 情况报告写入 `logs/env_check_<主机名>_<时间>.md`。退出码 0 表示“可移植基线 OK”（无 FAIL），WARN 项按自己的角色补齐即可。需要追加有界网络探测或烟测时：

```powershell
.\tools\env_check.ps1 -CheckKali -CheckVpn -RunSmoke
```

其余手动检查：

```powershell
# 1. 检查项目技能是否存在
Get-ChildItem .\.dsh\skills, .\.agents\skills

# 2. 检查复盘和评分模板
Test-Path .\training\tsecbench_bctf2026_retrospective.md
python .\training\tsecbench_eval_summary.py .\training\tsecbench_eval_scorecard.csv

# 3. 如已有合法 VPN，先做只读健康检查（断线应返回非 0）
.\tools\vpn_guard.ps1 -TimeoutSec 5
```

上述文件/命令能运行，只说明**方法与工具包可移植**；是否能实际取分仍取决于队友本机的工具、网络、靶场授权和实时题目。

## 6. 使用边界

- 新会话或队友只应操作本次任务明确授权的靶场/题目环境，不把历史题目的目标地址、Token 或账号当成可复用资产。
- 历史复盘中的题目编号、分值和打法用于方法训练；不要把旧 Flag 或旧实例值提交到新比赛。
- 能力是否真的提升，仍需按 `training/tsecbench_evaluation_protocol.md` 做 T2/T3 未见题 A/B；本工作区只完成了方法与工具沉淀。

## 7. 用 GitHub 私有仓库协作

推荐用 **Private 仓库 + 队友作为 Collaborator**，但必须从**干净的白名单目录**新建仓库，不要在当前工作区直接 `git init && git add .`：

- 当前工作区的 `logs/`、`state/flag_ledger.csv`、Cookie/Token 文件、VPN 配置和历史回执不能进入 Git 历史；
- 即使之后删除文件，已提交过的 Git 历史仍可能保留内容，所以不要先提交再清理。

建议在新目录中只复制 `HANDOFF.md` 第 2 节列出的白名单文件/目录，并放入以下 `.gitignore`：

```gitignore
logs/
state/flag_ledger.csv
*.ovpn
*.key
*.pem
*.cookie
*.cookies
*.token
.env
__pycache__/
*.pyc
```

提交前检查：

```powershell
git status --short
git diff --cached --stat
# 人工检查暂存文件；不要只看 .gitignore，要确认 logs/、凭证和 Flag 未进入暂存区
```

推送使用本人的 Git Credential Manager 或 SSH key，不把 GitHub Token、密码写进仓库或文档。队友拉取后：

```powershell
git clone <私有仓库地址> gwcc4-handoff
cd gwcc4-handoff
# 阅读 HANDOFF.md，并按本机环境重新配置 Kali/IDA/Ghidra/Python/VPN
```

仓库提供的是方法与脚本；Kali SSH 密钥、VPN 配置、IDA/Ghidra/JDK、Python 依赖、Ghidra MCP 和平台凭证仍需队友各自配置。
