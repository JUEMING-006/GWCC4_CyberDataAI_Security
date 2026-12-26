# Kali Pwn 工具链安装与验证记录

> 完成时间：2026-12-25 15:00（Asia/Shanghai）  
> 状态：**已安装并通过端到端验证**。全部位于 Kali 虚拟机；Windows 主机未改系统 Python。

## 1. 已安装组件

| 组件 | 版本 | 位置/调用方式 | 来源 |
|---|---|---|---|
| pwntools | 4.15.1 | `/opt/gwcc-pwn-venv`；`/usr/local/bin/pwn`、`pwn-python`、`asm`、`cyclic`、`shellcraft` 等 | PyPI，隔离 venv |
| checksec | pwntools 4.15.1 内置 | `/usr/local/bin/checksec` 或 `pwn checksec` | PyPI |
| GDB | 18.1-3 | `/usr/bin/gdb`，内嵌 Python 3.14.6 | Kali apt |
| GEF | 最新 main（下载 445 KB；SHA-256 `40d89f460930337f5253e5ad436a998fc284942a60bb98875f286f2f6bcd721c`） | `/opt/gef.py`，`/root/.gdbinit` 自动加载；实测 90 commands loaded | GitHub hugsy/gef |
| gdbserver | 18.1-3 | `/usr/bin/gdbserver` | Kali apt |
| libc6-dbg | 2.43-9 | GDB 可加载 libc 调试符号 | Kali apt |
| patchelf | 0.18.0（系统）/ 0.19.3（venv） | `/usr/bin/patchelf`；venv 内也有 `patchelf` | Kali apt / PyPI |
| ROPgadget | 7.7 | `/usr/local/bin/ROPgadget` | PyPI |
| Ropper | 1.13.13 | `/usr/bin/ropper` | Kali apt |
| one_gadget | 2.1.1 | `/usr/local/bin/one_gadget` | RubyGems |
| z3-solver | 5.5.0.0 | venv 内 `import z3`；`/usr/local/bin/z3` | PyPI |
| gmpy2 | 2.3.2 | venv 内 `import gmpy2` | PyPI |
| unicorn | 2.1.4 | venv 内 `import unicorn` | PyPI |
| keystone-engine | 0.9.2 | venv 内 `import keystone` | PyPI |
| capstone | 5.0.5 | 系统包，venv `--system-site-packages` 可见 | Kali 系统/PyPI |
| pyelftools | 0.33 | venv `from elftools...` | PyPI |
| 编译链 | gcc/g++/make/nasm 已存在 | Kali `/usr/bin` | 系统已有 |

## 2. 使用约定

### 在 Kali 中跑 Pwn Python

```bash
/opt/gwcc-pwn-venv/bin/python solve.py
# 或
pwn-python solve.py
```

> Kali 默认 `/usr/bin/python3` 未安装 pwntools；必须使用 venv Python 或 `pwn-python`。`pwn`/`checksec`/`ROPgadget`/`z3` 已链接到 `/usr/local/bin`，可直接从 PATH 调用。

### 从 Windows 调用

```powershell
.\tools\kali_exec.ps1 -Command "pwn version; checksec --file=/opt/gwcc-pwn-smoke/pwn_smoke; ROPgadget --binary /opt/gwcc-pwn-smoke/pwn_smoke --only 'pop|ret'"
```

### GDB + GEF

```bash
gdb -q ./chall
gef> checksec
gef> vmmap
gef> telescope $rsp 20
```

`/root/.gdbinit` 已写入 `source /opt/gef.py`。选择 GEF 作为默认插件，未安装 pwndbg，避免两个插件同时加载冲突；如需 pwndbg，后续只能二选一。

### 典型 Pwn 命令

```bash
checksec --file=./chall
ROPgadget --binary ./chall --only "pop|ret"
ropper --file ./chall --search "pop rdi; ret"
one_gadget /lib/x86_64-linux-gnu/libc.so.6
patchelf --print-interpreter ./chall
pwn checksec ./chall
pwn cyclic 200
```

## 3. 端到端验证结果

验证夹具为本地自建 `training/fixtures/pwn_smoke.c`（64 字节缓冲区 + `win()`，故意保留栈溢出，仅用于训练），在 Kali `/opt/gwcc-pwn-smoke/pwn_smoke` 编译运行。

### 3.1 pwntools 实际利用

`training/pwn_smoke.py` 使用 `ELF`、`ROP`、`process`、`p64`，向本地进程发送 72 字节填充 + `ret` + `win` 地址，成功执行 `win()`：

```text
PWNTOOLS_RET2WIN_OK win=0x401156 ret=0x401016
```

### 3.2 checksec

```text
Arch:       amd64-64-little
RELRO:      Partial RELRO
Stack:      No canary found
NX:         NX enabled
PIE:        No PIE (0x400000)
Stripped:   No
```

### 3.3 ROPgadget / Ropper / one_gadget

- ROPgadget 识别 `pop rbp ; ret @ 0x40113d`、`ret @ 0x401016`，共 3 个唯一 gadget；
- Ropper 识别 `0x401016: ret;` 等 gadget；
- one_gadget 对 Kali glibc 输出 `0xe014f execve("/bin/sh", r9, r10)`（libc 版本相关，仅证明工具可用）。
- patchelf 对副本执行 `--set-rpath '$ORIGIN'` 后回读为 `$ORIGIN`，改写链路可用。

### 3.4 GDB + GEF

```text
GEF for linux ready, type `gef' to start, `gef config' to configure
Canary : ✘   NX : ✓   PIE : ✘
```

GEF 的 `checksec` 命令在 GDB batch 模式下成功执行。
另用 `gdb -batch -ex start -ex "info registers rip"` 实测可启动并停到 `_start`，GEF 正常加载。

### 3.5 Python 栈

```text
python 3.14.6
pwntools 4.15.1
z3 5.5.0
gmpy2 2.3.2
capstone 5.0.5
unicorn 2.1.4
keystone 0.9.2
pyelftools 0.33
Z3_GMPY2_UNICORN_KEYSTONE_CAPSTONE_OK
PWN_TOOLCHAIN_CHECK_DONE
```

- z3 实际解方程 \(x^2=49, x>0\) 得 7；
- gmpy2 验证模逆与模幂；
- keystone 汇编 `mov eax,0x1337; ret` → capstone 反汇编核对 → unicorn 模拟执行，EAX 实测 `0x1337`；
- pyelftools 解析 ELF，确认 x86-64 且符号表含 `win`。

完整原始输出：

- `tools/pwn_toolchain_check_actual.txt`（全项验证）
- `tools/pwn_smoke_result.txt`（pwntools ret2win）
- `tools/pwn_install_pip_core.log`、`tools/pwn_install_apt.log`、`tools/pwn_install_apt_dbg.log`、`tools/pwn_install_apt_ropper.log`、`tools/pwn_install_one_gadget.log`

## 4. 说明与已知限制

- 安装使用隔离 venv `/opt/gwcc-pwn-venv`（`--system-site-packages`），没有污染系统 Python；`pwn-python` 指向该 venv。
- Ropper 的 PyPI 包依赖 `filebytes` 旧版，在 Python 3.14 下 `ast.Str` 被移除导致构建失败；改用 Kali apt 的 `ropper` 原生包，已验证 1.13.13 可用。
- `pwntools` 运行非交互 SSH 时可能打印 `_curses.error: setupterm...` 警告；设置 `TERM=xterm` 即消失，不影响功能。
- GDB 首次运行会读取 `/root/.gdbinit` 自动加载 GEF；非交互测试用 `TERM=xterm gdb -q -batch ...`。
- Kali 仅 2GB RAM；大内存符号执行/angr（未安装）或大规模堆调试需注意内存。
- 未安装 pwndbg、angr、qiling、libc-database、pwninit；当前核心 Pwn 工作流已闭环，以上为可选增强。
