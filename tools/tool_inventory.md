# 比赛工具盘点与缺口清单

> 盘点时间：2026-12-25 14:00–14:15（Asia/Shanghai）。仅做只读检查与本地夹具烟测；未安装系统软件、未猜密码、未登录 Kali 内部。机器可读版本见 `tools/tool_inventory.json`。

## 1. 结论摘要

| 能力 | 状态 | 结论 |
|---|---|---|
| 逆向主工具 IDA Pro 9.2 | **可用，已烟测** | `D:\IDAPRO\ida.exe` / `idat.exe`；批处理导出 21 个函数并定位 `main`、`check_code`；Hex-Rays 无界面反编译成功返回文本 |
| Ghidra 12.2 + JDK25 + GhidraMCP | **已升级并端到端验证** | `D:\EXE\Ghidra\ghidra_12.2_PUBLIC` + `D:\EXE\env\jdk-25`；headless 分析17s成功；GhidraMCP v7.2.0 扩展+bridge，DSH `mcp__ghidra__*` 实测读取 `ida_smoke.exe` 元数据与 `check_code` 反编译；见 `tools/ghidra_mcp_setup.md` |
| DSH 项目技能与 IDA MCP | **已接入/试点成功** | `.dsh/skills/` 核心9个 `ctf-*` 技能已被 DSH 发现并可加载；社区 `ida-pro-mcp main / idalib-mcp --stdio` 在隔离环境对 IDA9.2 实测成功，默认仍用 `ida_batch.ps1`；见 `tools/ida_mcp_pilot.md` |
| Python AI/数据栈 | **可用，已实测** | 用户 Python 3.13 已装 numpy/pandas/scipy/sklearn/torch(CPU)/onnxruntime/opencv/sympy/transformers/openai 等；AI 离线烟测 3/3 PASS |
| Python CTF/Pwn 扩展 | **Kali 已补齐**；Windows 仍缺 | Kali `/opt/gwcc-pwn-venv` 已装 pwntools 4.15.1、z3 5.5、gmpy2 2.3.2、unicorn 2.1.4、keystone 0.9.2、pyelftools 0.33、ROPGadget 7.7；Windows 用户 Python 仍缺这些库 |
| Windows 编译/调试 | 可用 | w64devkit 的 gcc/g++/gdb/objdump/strings/nm 均在 PATH；Go 1.26.5 在 D 盘未入 PATH |
| VMware/Kali | **自动化已打通并验证** | root 专用密钥 `%USERPROFILE%\.ssh\gwcc_kali`；`tools/kali_exec.ps1` 默认免密 root，已实测 `id`、`uname`、完整盘点 |
| Web/流量/Pwn 工具 | **Kali 已确认并补齐 Pwn 链** | Web/流量：nmap 7.95、masscan、sqlmap 1.9.2、ffuf 2.1.0、gobuster、Burp、tcpdump 4.99.5、tshark 4.4.4、r2 5.9.8、hashcat 6.2.6；Pwn：gdb 18.1+GEF、pwntools 4.15.1、checksec、ROPgadget、Ropper、one_gadget、patchelf、z3/gmpy2/unicorn/keystone/pyelftools |
| 录屏/场地摄像头/备份盘 | **未由本脚本验证** | 必须由真人实际测试 ≥60 分钟连续录屏、整点分段、第二存储备份；这是 P0 合规项 |

## 2. Windows 主机

### 2.1 逆向、编译、调试

| 工具 | 路径/版本 | 状态与说明 |
|---|---|---|
| IDA Pro 9.2 | `D:\IDAPRO\ida.exe`，文件版本 9.2.25.0718；`D:\IDAPRO\idat.exe` | 已验证无界面批处理；`tools\ida_batch.ps1` 封装 |
| IDA Hex-Rays | `D:\IDAPRO\plugins\hexrays.dll` 等 | 日志显示 Hex-Rays Decompiler 9.2 加载；`training\ida_decompile_probe.py` 输出 `main/check_code` 反编译文本 |
| IDA Free 9.5 | `D:\IDA Free 9.5\ida.exe` | 备用，能力弱于 Pro |
| Ghidra 12.2 PUBLIC | `D:\EXE\Ghidra\ghidra_12.2_PUBLIC` | 2026-12-25 升级；`support\analyzeHeadless.bat` 已实测成功；`application.java.min=25`；GUI 用 `tools\ghidra122.ps1` |
| GhidraMCP | v7.2.0 | 扩展在 `%APPDATA%\ghidra\ghidra_12.2_PUBLIC\Extensions\GhidraMCP`；bridge `C:\Users\jueming\.local\bin\bridge-mcp-ghidra.exe`；已装入 DSH bundle `tools\mcp\ghidra-mcp-bundle` |
| Ghidra 12.1.4 / JDK21（回退） | `D:\EXE\Ghidra\ghidra_12.1.4_PUBLIC` / `D:\EXE\env\jdk-21` | 原目录未改，保留回退；不是当前主路径 |
| gcc/g++ | `D:\EXE\w64devkit\bin\gcc.exe`、`g++.exe`，GCC/G++ 16.1.0 | 已用 gcc 编译本地 `ida_smoke.exe`；同目录还有 make/cmake/ninja |
| gdb | `D:\EXE\w64devkit\bin\gdb.exe`，GDB/gdbserver 17.2 | 在 PATH；可调试本机 PE/自带符号夹具 |
| objdump/strings/nm | `D:\EXE\w64devkit\bin\` | 在 PATH，用于快速静态侦察 |
| Go | `D:\EXE\go\bin\go.exe`，go1.26.5 windows/amd64 | 未在 PATH；遇 Go 二进制可临时加入 PATH |
| JDK | PATH 中 java/javac；`D:\EXE\env\jdk-25\bin\java.exe` Temurin 25.0.5.1+2（Ghidra12.2必需）；`D:\EXE\env\jdk-21\bin\java.exe` Temurin21.0.13（回退） | `tools\ghidra122.ps1` 仅在当前进程设置 JDK25，不改系统 JAVA_HOME |

### 2.2 Python

**用户 Python 3.13.14**：`%LOCALAPPDATA%\Programs\Python\Python313\python.exe`（本机主力）。

已实际 import 验证：

- 数据/AI：numpy 2.5.1、pandas 3.0.5、scipy 1.18.0、scikit-learn 1.9.0、torch 2.13.0+cpu、onnxruntime 1.32.0、opencv 5.1.0、sympy 1.14.0、matplotlib 3.11.1、seaborn 0.13.2、joblib 1.5.3；
- 密码/网络：cryptography 50.0.0、pycryptodome 4.2.0、requests 2.34.2、httpx 0.28.1、flask 3.1.3、fastapi 0.141.1；
- 其他：Pillow 12.3.0、PyYAML 6.0.3；pip 元数据确认 transformers 5.15.0、openai 2.52.0。

**DSH 自带 Python 3.12.14**：有 numpy/pandas/Pillow/python-docx/pptx/pypdf；缺 sklearn/torch/cryptography/pwntools 等，只用于文档/环境辅助。

**未安装（用户 Python313 pip 查询为空）**：xgboost、lightgbm、statsmodels、shap、lime、pwntools、z3-solver、gmpy2、capstone、unicorn、keystone-engine、pefile、pyelftools、lief、frida、r2pipe。注意：这不等同于 Kali 内也没有。

### 2.3 桌面与其他

- 浏览器：Google Chrome、Mozilla Firefox、Microsoft Edge；可做 Web 手工测试/DevTools。
- 编辑器/IDE：VS Code 1.150、PyCharm 2026.2、IntelliJ IDEA 2026.2、Obsidian。
- 压缩：7-Zip 23.01；`unzip.exe` 来自 w64devkit。
- 其他：git 2.56、Node 24.18、npm/pnpm、adb、sqlite3、uv、ffmpeg/ffprobe（N-127222）、BusyBox wget/nc/xxd/base64/哈希；Git 自带 OpenSSL 4.1.0、GnuPG 2.4.9 位于 `D:\EXE\env\Git\usr\bin`，未入 PATH，需全路径调用；MSVC `cl.exe` 19.51 位于 BuildTools，需先加载 `vcvars64.bat`。
- 内存实测：主机总内存约 15.34 GiB，采样时空闲约 1.36 GiB；重反编译、并发容器、本地模型前先查内存，避免把主机拖入交换。

## 3. Kali 虚拟机

| 项目 | 实测值 |
|---|---|
| VMware | Workstation 17.6.3，`D:\VMware\vmware.exe` / `vmrun.exe` |
| VMX | `D:\Users\jueming\Desktop\kali-linux-2025.1c-vmware-amd64.vmwarevm\kali-linux-2025.1c-vmware-amd64.vmx` |
| 状态 | 正在运行；`vmrun checkToolsState` = `running` |
| 系统 | Kali GNU/Linux Rolling 2025.1c，内核 6.12.13-amd64（来自 VMX guestInfo） |
| 配置 | 4 vCPU、2048 MB RAM、NAT、磁盘 `...-000005.vmdk` |
| 网络 | `vmrun getGuestIPAddress` = `192.168.175.129`；ICMP 2/2、RTT 1–2ms；34 个常见 TCP 端口探测仅 22 开放，SSH banner `SSH-2.0-OpenSSH_9.9p1 Debian-3` |
| 自动化 | **已打通**：专用 Ed25519 密钥 `%USERPROFILE%\.ssh\gwcc_kali` 已写入 `/root/.ssh/authorized_keys`；`ssh -i ... root@192.168.175.129` 免密返回 `uid=0(root)`；`tools/kali_exec.ps1` 默认即可用 |

**Kali 内部工具清单已实际核验**，完整原始输出见 `tools/kali_inventory_actual.txt`。已确认：nmap、masscan、netcat/nc、socat、curl、wget、tcpdump、tshark、wireshark、sqlmap、ffuf、gobuster、dirb、nikto、whatweb、httpx、burpsuite、python3 3.14.6、pip、objdump/readelf/strings/nm、radare2/r2、openssl、gpg、hashcat、john、hydra、medusa、binwalk、exiftool、autopsy、fls/icat、git、7z/unzip/xz、sqlite3。

**Kali Pwn 工具链已于 15:00 补齐并验证**：gdb 18.1 + GEF、gdbserver、libc6-dbg、pwntools 4.15.1（`/opt/gwcc-pwn-venv`，`pwn-python`/`pwn`/`checksec`）、ROPgadget 7.7、Ropper 1.13.13、one_gadget 2.1.1、patchelf 0.18/0.19、z3 5.5、gmpy2 2.3.2、unicorn 2.1.4、keystone 0.9.2、pyelftools 0.33。详见 `tools/pwn_toolchain.md`。

**Kali 仍未安装**：lldb、pwndbg（为避免与 GEF 冲突，选 GEF）、angr、qiling、frida、jadx、apktool、jq、sklearn/torch/onnxruntime/opencv/joblib/seaborn/statsmodels。Kali 有 cryptography、sympy、numpy、pandas、scipy、capstone、pefile、requests、httpx、flask、fastapi、PIL、matplotlib。

## 4. 缺口与补齐优先级（面向 12-27 初赛）

### P0：今天必须补齐/演练

1. ~~打通 Kali 安全自动化~~：**已完成（14:38）**。root 专用密钥已配置并验证；`tools/kali_inventory_actual.txt` 为真实清单。后续按 `tools/kali_setup.md` 运维，勿泄露私钥。
2. **录屏与备份链路**：确认录屏软件、摄像头、麦克风/画面、第二块物理盘或可靠第二存储；实测 ≥60 分钟连续录屏、每小时分段、双备份可读。现有工具盘点不能替代这项演练。
3. **平台/手册未知项**：`state/open_questions.md` 的 Q01–Q06 由队长向官方确认；平台未公布前不要猜网址。
4. **大模型日志链路**：选定比赛允许的模型入口，实测一次“提示→输出→原始导出→哈希→规范化日志”；若用 DSH/API，保存可导出的完整会话。

### P1：若 Kali 已有则直接用；若没有，选装到 Windows 本地隔离环境

- **Web**：Burp Suite / OWASP ZAP（浏览器手工+代理）、sqlmap、ffuf、gobuster、whatweb、nuclei；最小替代：Chrome DevTools + `requests/httpx` + Python 脚本。
- **网络/流量**：nmap、masscan（仅题给目标）、Wireshark/tshark、tcpdump、scapy；最小替代：`tshark`/`tcpdump` 若在 Kali 可用，或 Python 标准库/pyshark（未装）。
- **Pwn**：**Kali 核心链已补齐并实测 ret2win**；如后续需要 Windows IDE 内做纯静态 pwntools 分析，可另建 `.venv-ctf`，当前不影响 Kali 主攻。
- **逆向补充**：Ghidra12.2+JDK25+GhidraMCP已装并实测，可作为 IDA 的第二意见/交互式 MCP；x64dbg/WinDbg 未确认安装；IDA 仍覆盖主需求。
- **密码/杂项**：Python cryptography/pycryptodome/sympy 已够基础；SageMath、z3、gmpy2 优先在 Kali/隔离 venv 确认。CyberChef 可用浏览器离线版（未确认本地文件）。

### P2：AI 可选增强（不阻塞当前）

- 用户 Python 已有 sklearn/torch/onnxruntime，可跑 `training/smoke_ai.py`。
- 第三届曾出现 XGBoost 模型；本机未装 `xgboost`。若本届附件含 XGBoost/Booster 模型，可临时在隔离 venv 安装 `xgboost`（及按需 `lightgbm statsmodels shap lime`）。当前不装也能用 sklearn 的 HistGradientBoosting/RandomForest/IsolationForest 完成通用训练。
- 不建议赛前下载大型本地 LLM；2GB Kali 不适合，Windows CPU 推理成本高。优先使用已批准、可完整留痕的模型入口。

## 5. 已验证烟测

| 烟测 | 命令 | 结果 |
|---|---|---|
| IDA 函数导出 | `.\tools\ida_batch.ps1 -InputFile .\training\fixtures\ida_smoke.exe -OutJson .\training\fixtures\ida_smoke_wrapper2.json -LogFile .\training\fixtures\ida_smoke_wrapper2.log` | `IDA_BATCH_OK ... exit=0`，21 个函数，含 `main@0x1400014a6`、`check_code@0x140001490` |
| IDA Hex-Rays | `training\ida_decompile_probe.py`（经 `ida_batch.ps1 -Script`） | 输出 `ida_smoke_decomp.json`，含 `main`/`check_code` 反编译文本 |
| AI 离线烟测 | `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" training\smoke_ai.py` | `RESULT: PASS (3/3)`，固定种子，REPRO_DIGEST `928a2079...` |
| Kali 适配器失败路径 | `.\tools\kali_exec.ps1 -Command 'echo KALI_OK'` | 退出 255；明确提示需配置密钥，没有提示输入/保存口令 |
| Kali 免密成功路径 | `.\tools\kali_exec.ps1 -Command "id; hostname; uname -sr"` | 退出 0：`uid=0(root)`、`kali`、`Linux 6.12.13-amd64` |
| Kali 内部盘点 | `tools/kali_inventory.sh` 经 scp 上传后执行 | 退出 0；结果见 `tools/kali_inventory_actual.txt` |
| Pwn 工具链 | `training/pwn_toolchain_check.sh` + `training/pwn_smoke.py`（Kali `/opt/gwcc-pwn-smoke`） | 全项 exit0；pwntools ret2win `PWNTOOLS_RET2WIN_OK`，checksec/ROPgadget/Ropper/one_gadget/GEF/z3/gmpy2/unicorn/keystone/pyelftools 均通过；见 `tools/pwn_toolchain.md` |
| Ghidra12.2 + JDK25 | `support\analyzeHeadless.bat` 对夹具临时副本 | 退出0，17秒，Analysis/Import succeeded |
| GhidraMCP v7.2.0 | DSH `mcp__ghidra__load_tools` → `get_metadata` / `get_functions` | MCP初始化成功，230工具；`get_metadata` 返回 `function_count=115`，`get_functions("check_code")` 返回 `in_ECX == 0x1337`；见 `tools/ghidra_mcp_setup.md` |
| 项目 CTF 技能 | `skill("ctf-writeup")`；`available_skills` 列出9项 | 9个目录被 DSH 发现，`ctf-writeup` 成功加载正文；见 `tools/ctf_skills_integration.md` |
| 社区 IDA MCP | 隔离 `idalib-mcp --stdio` + 只读 profile | 握手成功，81个函数，`check_code`/`main`可读；未写入默认 DSH profile；见 `tools/ida_mcp_pilot.md` |

> 注意：`idat.exe -v` 在本机返回退出码 2（Library initialization failed），GUI `-v` 也可能不退出；不要用 `-v` 判断可用性。应以实际 `idat -A -S ...` 批处理成功、输出函数表与 Hex-Rays 文本为准（已实测）。

## 6. 仍需真人操作的两件事

1. ~~配置 Kali 自动化~~：**已完成并验证**（见 `tools/kali_setup.md` 与 `tools/kali_inventory_actual.txt`）。
2. ~~补齐 Kali Pwn 工具链~~：**已完成并验证**（见 `tools/pwn_toolchain.md`）。Windows 侧纯 Python Pwn 扩展仍可选；Kali 已足以承担初赛 Pwn 主攻。
