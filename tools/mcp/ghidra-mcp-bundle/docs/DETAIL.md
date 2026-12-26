# Ghidra MCP 本地逆向连接

- 本机安装：Ghidra 12.2 PUBLIC + Temurin JDK 25；GhidraMCP 扩展 v7.2.0；bridge `C:\Users\jueming\.local\bin\bridge-mcp-ghidra.exe`。
- 使用前先在 Windows 桌面启动 Ghidra 12.2 GUI 并打开测试/题目项目，确认 `http://127.0.0.1:8089/check_connection` 返回 `status: ok`。
- DSH 通过 stdio 启动 bridge；工具名形如 `mcp__ghidra__*`。`toolLoading: on-demand`，需要先用 `mcp__ghidra__load_tools` 加载工具。
- 该服务可修改 Ghidra 数据库；只对题目副本或临时项目操作，不要直接打开正式证据原件。Ghidra 不可用时可回退到 `tools\ida_batch.ps1` 或现有 IDA Pro。
