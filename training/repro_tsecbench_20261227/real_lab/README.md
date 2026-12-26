# 真实 PHP/Flask 靶场草案（未在本机验证）

> 本机没有 PHP/Docker，且 Kali 当前不可达，因此 `docker-compose.yml` 未实际运行。
> 已验证的是 `../test_repro.py` 的 Python 逻辑等价仿真。

## 组成

- `vuln_services.php`：与原题同构的 LFI 源码（单次 `str_replace`、大小写敏感协议过滤、fallback include）。
- `docker-compose.yml`：PHP 7.4 + nginx 的最小 Web 靶场草案。
- 面板可直接使用 `../panel_lab.py`（Flask）。
- 跳板机可用任意本地 SSH 容器，配置 `admin` 弱口令并放置 `flag{LAB-...}` 假 Flag。

## 建议的验证顺序

1. `docker compose up -d`
2. 访问 `http://127.0.0.1:8081/services.php?lang=....//....//....//....//etc/passwd`
3. 用 `../exploit_chain.py` 的 session 上传思路（把 base 换成真实 Web 端口）验证包含执行
4. 启动 `python ../panel_lab.py --port 8080`，验证 `/api/config` 与弱口令登录

## 注意

- 所有 Flag/口令均为 `LAB` 占位值。
- 若把 Web 容器挂到自定义网络，请自行调整 `docker-compose.yml` 中的端口与卷路径。
