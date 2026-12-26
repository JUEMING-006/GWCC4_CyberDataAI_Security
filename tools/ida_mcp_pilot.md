# IDA Pro 9.2 社区 MCP 隔离试点记录

> 时间：2026-12-25 20:35 左右（Asia/Shanghai）  
> 结论：**社区 `ida-pro-mcp` main 的 `idalib-mcp --stdio` 可在本机 IDA Pro 9.2 工作，已完成真实 MCP 握手与函数查询；暂不替换默认 `ida_batch.ps1`，未改 DSH profile。**

## 1. 试点环境

- 全部在 `%TEMP%\gwcc_ida_mcp_pilot`：隔离 venv、隔离 APPDATA/LOCALAPPDATA/TEMP、夹具副本。
- 未运行 `--install`，未改 `D:\IDAPRO`、系统 Python、用户 `ida-config.json`、DSH profile。
- 安装路径：
  - PyPI `ida-pro-mcp==1.4.0` 会拉到 `mcp==2.4.1` 并报 `No module named mcp.server.fastmcp`，且旧版不支持 `--stdio`/idalib；不可用。
  - GitHub main zip 安装得到 `ida-pro-mcp==2.0.0`，依赖 Hex-Rays 官方 PyPI `idapro==0.0.12`，支持 `idalib-mcp --stdio --profile`。
- 无需全局写 IDA 配置：新版 `idapro` 优先读环境变量 `IDADIR=D:\IDAPRO`；将 `APPDATA/LOCALAPPDATA/TEMP/TMP` 指向隔离目录即可。库版本自检输出 `(9, 2, 250717)`。

## 2. 烟测结果

- 用只读 profile（仅 `list_funcs`）启动 `python -m ida_pro_mcp.idalib_supervisor --stdio --max-workers 1 --profile ...`。
- MCP `initialize` 成功；`tools/list` 返回4项：`list_funcs`、`idb_open`、`idb_list`、`idb_close`。
- `idb_open(mode=force_headless, run_auto_analysis=true, build_caches=true, init_hexrays=true, idle_ttl_sec=30, preferred_session_id=pilot)`：
  - `success=true`，`auto_analysis_ready=true`，`hexrays_ready=true`，`imagebase=0x140000000`。
- `list_funcs(count=200)` 返回81个函数（含 `check_code 0x140001490`、`main 0x1400014a6`），`next_offset=null`。
- `idb_close(save=false)` 成功；supervisor 退出0，无残留 pilot python 进程。
- 证据在 `%TEMP%\gwcc_ida_mcp_pilot`：`PILOT_REPORT.md`、`smoke_transcript.json`、`readonly_profile.txt`、`dsh-mcp-template.yml` 等；这是临时证据，不写入比赛日志/提交。

## 3. 默认配置的风险

- 默认无 profile 时 `tools/list` 有66个工具，虽然 `py_eval/py_exec_file/dbg_start` 默认隐藏，但 `idb_save/rename/patch_asm/set_comments/patch` 等修改工具仍可用；若正式接入必须使用只读 profile 白名单。
- `idb_open` 会在输入文件旁生成 loose IDB 文件（`.id0/.id1/.id2/.nam/.til`）；只能传 `%TEMP%` 下的题目副本，绝不能直接打开比赛工作区原件。
- main zip 是移动目标，PyPI 1.4.0 当前不可用；若以后正式接入必须固定 commit/依赖锁和哈希。

## 4. 建议与回退

- **默认主路径仍是 `tools\ida_batch.ps1` + `idat.exe` + Hex-Rays**：已多次实测、依赖少、无后台服务。
- 仅当需要多轮交互式 `idalib` 查询/反编译/调试时，再按试点模板在隔离环境启动社区 `idalib-mcp`；可参考 `%TEMP%\gwcc_ida_mcp_pilot\dsh-mcp-template.yml` 作为 DSH stdio 配置草稿（不要直接照抄临时路径到正式 profile）。
- 不安装官方 `HexRaysSA/ida-mcp`：它要求 IDA≥9.4，本机9.2不兼容。
- 回退：终止命令行含 `gwcc_ida_mcp_pilot\venv-main` 的 pilot python 并删除临时目录；不影响现有 IDA 批处理。
