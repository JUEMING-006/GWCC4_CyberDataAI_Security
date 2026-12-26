# Kali 自动化接入状态与验证

> 更新时间：2026-12-25 14:38（Asia/Shanghai）  
> 状态：**已完成并验证**。主机 → Kali `root@192.168.175.129` 的免密 SSH 可用。

## 1. 已完成的配置

- 在 Windows 主机生成专用 Ed25519 密钥：`%USERPROFILE%\.ssh\gwcc_kali`（公钥同名 `.pub`，注释 `gwcc-kali-automation`）。
- 通过 VMware Tools 将公钥写入 Kali 的 `/root/.ssh/authorized_keys`，并设置 `/root/.ssh` 为 700、授权文件为 600。
- 未把口令写入任何工作区文件、脚本或环境变量；后续全部使用密钥认证。
- `tools/kali_exec.ps1` 默认目标已改为 `root@192.168.175.129`，默认自动使用上述密钥并启用 `BatchMode=yes`、`IdentitiesOnly=yes`，不会提示或保存密码。
- 实测普通用户/非 root 密钥此前不可用；root 密钥现已成功执行 `id`、`uname -a`，并完成 `tools/kali_inventory.sh`。

## 2. 立即验证命令

```powershell
# 1) 免密执行与身份验证
.\tools\kali_exec.ps1 -Command "id; hostname; uname -sr"

# 2) 查看已采集的 Kali 内部工具实测清单
Get-Content .\tools\kali_inventory_actual.txt

# 3) 需要时重新运行只读盘点
scp.exe -i "$env:USERPROFILE\.ssh\gwcc_kali" -o BatchMode=yes -o IdentitiesOnly=yes tools\kali_inventory.sh root@192.168.175.129:/tmp/gwcc_kali_inventory.sh
.\tools\kali_exec.ps1 -Command "bash /tmp/gwcc_kali_inventory.sh"
```

预期第一项返回 `uid=0(root)`、`kali`、`Linux 6.12.13-amd64`。

## 3. 安全与运维注意

- 该密钥等同 Kali root 自动化权限：不要提交到 git、不要发到群里或放进比赛上传包。
- 如果 Kali 重装/恢复快照导致公钥丢失，需要由真人在 Kali 内重新加入 `gwcc_kali.pub`；智能体不会猜口令。
- Kali IP 由 VMware NAT DHCP 分配，当前 `192.168.175.129`；如重启后变化，先用 `D:\VMware\vmrun.exe -T ws getGuestIPAddress <VMX>` 查询，再调整 `kali_exec.ps1 -Target root@新IP`。
- Kali 仅 2GB RAM，重内存任务放 Windows；Kali 优先承担 Web/流量/网络/轻量调试。
- 当前 Kali 工具实测与缺口见 `tools/tool_inventory.md`；`gdb/pwntools/z3/gmpy2/patchelf` 等尚未安装，后续补齐需走 Kali apt/pip 并记录版本。
