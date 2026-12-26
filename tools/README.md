# 工具与适配器索引

| 文件 | 用途 |
|---|---|
| `tool_inventory.md` / `.json` | 2026-12-25 实际盘点：本机、IDA/Ghidra、Python、Kali 状态、缺口优先级、烟测结果 |
| `env_check.ps1` / `env_check_pkgs.py` | 队友 clone 后的一键环境体检：仓库完整性、Git、Python/包、工具链、IDA/Ghidra/JDK、Kali 密钥；输出 PASS/WARN/FAIL/SKIP 并把 Markdown 报告写入 `logs/env_check_<host>_<time>.md`；可选 `-CheckKali`、`-CheckVpn`、`-RunSmoke` |
| `ida_batch.ps1` | IDA Pro 文本模式批处理封装；默认运行 `training\ida_probe.py`，也可 `-Script` 指定自定义 IDAPython |
| `kali_exec.ps1` | 仅用 SSH 密钥/agent 的非交互执行器；默认 `root@192.168.175.129` + `%USERPROFILE%\.ssh\gwcc_kali`；不保存/输入口令 |
| `vpn_guard.ps1` | 经 `kali_exec.ps1` 对靶场健康端点做一次有界检查；成功退出 0，失败/超时退出 1，供赛前检查与断线熔断使用 |
| `kali_setup.md` | 已完成的 root 免密配置状态、验证命令与运维注意 |
| `kali_inventory_actual.txt` | 2026-12-25 14:38 在 Kali 内实际运行的只读工具/依赖盘点原始输出 |
| `pwn_toolchain.md` | Kali Pwn 工具链安装清单、调用方式、版本与端到端验证记录 |
| `pwn_toolchain_check_actual.txt` | Pwn 全项烟测原始输出（ret2win/checksec/ROP/one_gadget/GEF/Python栈） |
| `kali_inventory.sh` | 配好通道后在 Kali 内运行的只读工具/依赖清单脚本 |
| `ghidra122.ps1` | 用 JDK25 启动 Ghidra12.2 GUI，可选 `-ProjectPath <gpr>` |
| `ghidra_mcp_setup.md` | JDK25、Ghidra12.2、GhidraMCP v7.2.0、bridge 安装/验收/回退与 DSH 调用说明 |
| `mcp/ghidra-mcp-bundle/` | DSH 配置型 MCP bundle（`@local/gwcc-ghidra-mcp@1.0.0`），已安装并实测 `mcp__ghidra__*` |
| `ida_mcp_pilot.md` | 社区 IDA MCP 在 IDA9.2 的隔离试点结果、风险与回退 |
| `ctf_skills_integration.md` | `ljagiello/ctf-skills` 核心9项接入来源、哈希、frontmatter、动态加载验收与回退 |

## 快速自检

```powershell
# 一键环境体检（队友 clone 后首选；报告写入 logs/）
.\tools\env_check.ps1

# IDA Pro（已验证）
.\tools\ida_batch.ps1 -InputFile .\training\fixtures\ida_smoke.exe

# AI 离线烟测（已验证）
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" training\smoke_ai.py

# Kali（root 免密已配置并验证）
.\tools\kali_exec.ps1 -Command "id; hostname; uname -sr"

# 靶场 VPN 有界健康检查（成功退出 0；断线/超时退出 1，供赛前与赛中熔断）
.\tools\vpn_guard.ps1 -TimeoutSec 5

# Ghidra12.2 GUI（自动使用 JDK25；打开项目后 MCP 服务 127.0.0.1:8089）
.\tools\ghidra122.ps1 -ProjectPath "D:\path\to\project.gpr"
```
