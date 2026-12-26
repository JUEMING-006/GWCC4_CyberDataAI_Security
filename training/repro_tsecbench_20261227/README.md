# b-01 / b-02 复现实验（脱敏）

> 所有 Flag、口令、API key 都是 `LAB` 假值。仅用于本地训练与赛后复盘。

## 快速运行（已验证）

```powershell
cd D:\code\CTF\GWCC4_CyberDataAI_Security\training\repro_tsecbench_20261227
python test_repro.py
```

预期输出：

```text
[+] labs started (lfi=18081 panel=18080)
[+] passwd: root:x:0:0:root:/root:/bin/bash
[+] session RCE -> flag{LAB-LFI-FLAG-0001}
[+] panel /api/config -> flag{LAB-PANEL-CORPORATE-SECRET-0004}
[+] panel login -> DASHBOARD OK
REPRO_PASS
```

## 文件说明

| 文件 | 作用 |
|---|---|
| `lfi_lab.py` | Python 逻辑等价仿真：单次 `str_replace` WAF、`....//` 穿越、`PHP_SESSION_UPLOAD_PROGRESS` 写 session、包含执行 |
| `panel_lab.py` | Flask 仿真面板：`/api/config` 未授权泄露、`/login` 弱口令、`/dashboard` 会话校验 |
| `exploit_chain.py` | 端到端利用脚本：LFI 读 passwd → session RCE 读假 Flag → 面板配置泄露 → 弱口令登录 |
| `test_repro.py` | 启动两个仿真服务并自动断言整条链 |
| `php_tcp_proxy.php` | 真实容器内无 ssh/socat 时使用的有状态 TCP 代理（PHP CLI） |
| `real_lab/` | 真实 PHP/Flask 靶场源码与 docker-compose 草案（本机无 Docker，未验证） |

## 仿真器与原题的对应关系

| 原题行为 | 仿真实现 |
|---|---|
| `$lang = str_replace('../', '', $lang)` | `lang.replace("../", "")`（单次、非递归） |
| 只拦截全小写 `php://` 等 | `lang.startswith(proto)`，大小写敏感 |
| `lang/<lang>.php` 优先，否则 `lang/<lang>` | 同样的路径解析与 fallback |
| multipart `PHP_SESSION_UPLOAD_PROGRESS` 写入 `/tmp/sess_<sid>` | 写入 `<lab>/tmp/sess_<sid>` |
| include session 文件执行 PHP | 解析 PHP 片段，仅仿真 `echo` 与 `cat`/`id`，不执行真实 shell |

## 真实靶场（有 PHP/Docker 时）

见 `real_lab/README.md`。

## 边界

- 不要将本目录内容上传 GitHub，除非队长完成脱敏与规则确认。
- 不要把 `LAB` 假值当成真实比赛 Flag。
- 只在你拥有授权的本地/比赛环境运行利用脚本。
