# Ghidra 12.2 + JDK25 + GhidraMCP v7.2.0 安装与验收

> 完成时间：2026-12-25 20:46（Asia/Shanghai）  
> 状态：**已安装、已接入 DSH，并通过 DSH 工具实际调用验证**。JDK21 与 Ghidra 12.1.4 保留作回退。

## 1. 版本与路径

| 组件 | 版本 | 路径/说明 |
|---|---|---|
| Temurin JDK25 | 25.0.5.1+2 LTS | `D:\EXE\env\jdk-25`；官方 zip 大小 141,295,462，SHA-256 `849d380ab0a64d9098e7d3a2de28beb73841c3b255c8284f019ccd8748c5eb5b` |
| Ghidra | 12.2 PUBLIC | `D:\EXE\Ghidra\ghidra_12.2_PUBLIC`；官方资产 `ghidra_12.2_PUBLIC_20261016.zip`，SHA-256 `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`；`application.java.min=25` |
| GhidraMCP 扩展 | v7.2.0 | 安装到 `%APPDATA%\ghidra\ghidra_12.2_PUBLIC\Extensions\GhidraMCP`；扩展 zip SHA-256 `6aed5fa7fa7e1ed206cc9de92c9729253de661caf5c78f5a80a84ca49f5e2a94` |
| GhidraMCP bridge | 7.2.0 | uv tool 安装，`C:\Users\jueming\.local\bin\bridge-mcp-ghidra.exe`；wheel SHA-256 `f463ebba87b724a25369d9161631291c4f61e6ed07795535ac055523cfbbc4ac` |
| 回退 JDK/Ghidra | JDK21.0.13 / Ghidra12.1.4 | 原路径未改动：`D:\EXE\env\jdk-21`、`D:\EXE\Ghidra\ghidra_12.1.4_PUBLIC` |

下载源：JDK 使用 Adoptium API 同名校验包（因 GitHub release 直连不稳，从清华 TUNA Adoptium 镜像取同一文件，SHA-256 与官方一致）；Ghidra 官方资产通过镜像下载，SHA-256 与 GitHub release API/官方说明一致；GhidraMCP 资产从 GitHub API 官方 release 下载并核对摘要。

## 2. 验证结果

### 2.1 JDK25

```text
openjdk version "25.0.5.1" 2026-11-17 LTS
OpenJDK Runtime Environment Temurin-25.0.5.1+2
javac 25.0.5.1
```

### 2.2 Ghidra 12.2 headless

用 JDK25 对本地夹具 `training\fixtures\ida_smoke.exe` 的临时副本执行 `support\analyzeHeadless.bat`：

```text
Analysis succeeded ... Import succeeded
exit=0，Total Time 17 secs
```

注意：analyzeHeadless 的项目父目录必须预先存在，否则报 `Directory not found`。

### 2.3 GhidraMCP HTTP/GUI

启动 Ghidra GUI 并打开测试项目后：

```text
http://127.0.0.1:8089/check_connection
{"status":"ok","server_kind":"gui","version":"7.2.0"}

/mcp/health:
ghidra_version=12.2, java_version=25.0.5.1, endpoint_count=224, connected=true
```

扩展安装后启动 GUI 已自动监听（实际使用的 GUI 进程端口为 8089；如旧进程占用端口，插件可能改选 8090，先确认端口）。只对临时/题目副本项目使用，避免改动正式证据原件。

### 2.4 bridge stdio 真握手

用官方 `mcp` Python 客户端启动 `bridge-mcp-ghidra.exe --transport stdio --no-lazy`：

```text
MCP_INIT_OK ghidra-mcp
TOOLS_COUNT 230 HAS_GET_METADATA True
GET_METADATA_OK True True is_error=False
GET_CHECK_CODE_OK True True is_error=False
```

### 2.5 DSH 实际调用

- 配置型 bundle：[tools/mcp/ghidra-mcp-bundle](mcp/ghidra-mcp-bundle/)；`plugin_manager install_bundle` 返回 `enabled=true, application=applied`，注册包 `@local/gwcc-ghidra-mcp@1.0.0`。
- 工具按需加载：先调用 `mcp__ghidra__load_tools(["get_metadata","get_functions"])`，然后直接调用：
  - `mcp__ghidra__get_metadata` 返回 `ida_smoke.exe`、`function_count=115`、`base_address=140000000`；
  - `mcp__ghidra__get_functions(functions="check_code", fields="signature,entry_point,decompiled_code")` 返回 `int check_code(int value)` 与 `return (int)(in_ECX == 0x1337);`。
- 结论：DSH → MCP stdio → GhidraMCP HTTP → Ghidra GUI 的端到端链路已跑通。

## 3. 使用方式

1. 启动 Ghidra 12.2 GUI（自动使用 JDK25）：

```powershell
# 可选：传一个 .gpr 项目文件，启动后直接打开 CodeBrowser
.\tools\ghidra122.ps1 -ProjectPath "D:\path\to\project.gpr"
# 或仅启动项目管理器
.\tools\ghidra122.ps1
```

2. 确认服务：

```powershell
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8089/check_connection).Content
```

3. 在 DSH 会话中使用：

```text
先调用 mcp__ghidra__load_tools，加载 get_metadata、get_functions、disassemble_function 等所需工具；
再调用 mcp__ghidra__get_functions / mcp__ghidra__disassemble_function。
```

- DSH bundle 配置在 `tools/mcp/ghidra-mcp-bundle/cordis.patch.yml`，`toolLoading: on-demand`、`failOnStartupError: false`，Ghidra 未开时不会阻塞 DSH 启动，但调用会报连接错误。
- 若 GUI 使用其他端口，改 bundle 中 `GHIDRA_MCP_URL` 并重载该插件；或者关闭残留旧 Ghidra 进程后重新启动到 8089。
- bridge 会读取 GhidraMCP 的自动发现/默认端口；当前已验证 8089 连接成功。
- 不建议把 `GHIDRA_MCP_ALLOW_SCRIPTS` 打开；默认关闭任意脚本执行端点。
- 只对题目副本/临时项目做写操作（rename/comment/patch）；原件只读保存。需要自动/批量无 GUI 逆向时仍可用 `tools\ida_batch.ps1` 或 `support\analyzeHeadless.bat`。

## 4. 回退

- DSH 侧：在 Plugins 中停用/移除 `@local/gwcc-ghidra-mcp`，或直接使用现有 `tools\ida_batch.ps1`；Ghidra 不可用不影响 IDA Pro 9.2。
- Ghidra/JDK：删除 `D:\EXE\Ghidra\ghidra_12.2_PUBLIC` 与 `D:\EXE\env\jdk-25` 可回到原 JDK21/Ghidra12.1.4；原目录未改。
- 扩展在用户 Ghidra 配置目录 `Extensions\GhidraMCP`，移除该目录即可；bridge 用 `uv tool uninstall ghidra-mcp-bridge` 卸载。
- 当前用于烟测的 Ghidra 项目位于 `%TEMP%\gwcc_tsecbench_trial\ghidra_smoke`，不是比赛证据；关闭 GUI 后可删除临时目录。
