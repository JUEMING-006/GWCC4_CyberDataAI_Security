# 长城杯防护赛初赛 · 技术核心 Playbook

> 适用：**2026-12-27 09:00–17:00（北京时间，8 小时团队赛）**；覆盖现行初赛技术文件中的密码学及杂项、Web 安全、逆向工程、Pwn 四类。  
> 依据：`research/比赛情报总览.md`、`research/extracted/技术文件.txt`（2026-12-17 现行版）。平台、题量、分值与动态计分规则尚未公开，一律以赛时手册/页面为准，不套用往届公式。  
> 授权边界：以下命令、探测与利用**仅限题目明确提供的附件、实例、容器和 HOST:PORT**；不得扫描、攻击或干扰赛事平台、报名系统及其第三方依赖。  
> 当前距开赛约两天：优先练熟可迁移基础、脚本和留痕；进阶点只准备“识别 + 最小实验 + 止损”，不要在赛场从零硬啃。工具清单为优先级建议，赛前用 `command -v` 或本机试跑核验；缺项用同节替代，不在赛场临时装包。

## 0. 全队通用作战协议

### 0.1 两日优先级与 8 小时取分节奏

| 优先级 | 开赛前必须彩排的内容 | 赛场上的使用条件 |
|---|---|---|
| **P0 稳分** | 建目录/哈希/命令留痕；编码与 RSA/ECDSA 非重放；Web 信息收集、SQLi、越权、上传、源码到汇点；IDA 字符串/交叉引用、x64dbg/strace；pwntools 栈/格式化与 libc 泄漏 | 任何题先做 P0；15 分钟内形成可验证假设 |
| **P1 迁移** | 已知 libc 的 tcache 堆、常见反调试/自解密 dump、缓存键与依赖版本检查、HTTP/1.1 原始请求发送器 | 题面/源码/版本给足线索，且 P0 已清或有人空闲 |
| **P2 进阶** | 格/后量子、侧信道、自定义 VM、多进程、请求走私、供应链 0day、竞争、虚拟化逃逸：只熟悉术语、检查表和启动脚本 | 有现成脚手架、明确设备/协议、已知 CVE 或高置信信号；无首步进展即止损 |

- **09:00–09:20**：全员读题、建题卡，抢做一眼能确认的编码/签到/模板题；登记题号、分值、解出数、负责人、时限。
- **09:20–12:00**：先拿稳分；每题只保留 1–2 个并行假设，每个假设必须有可观察判据；命中后立即脚本化并提交已验证 Flag。
- **12:00–12:15**：轮休但**录屏不停**；核对已提交 Flag/时间、脚本能否复跑、日志是否连续、是否有部分 Flag。
- **12:15–15:30**：主攻能形成完整链的题和进阶分支；每 30–40 分钟同步一次题卡，避免两人重复劳动。
- **15:30–16:30**：收尾与收割：多问/多阶段题补齐，复核本地与远端差异，不启动没有首步的新坑。
- **16:30–17:00**：只做验证、提交、归档；确认最后一次有效提交时间，录屏保持到结束。

### 0.2 证据、复现与日志（从第一条命令开始）

```powershell
# Windows 本机：每题独立目录，原件只读保存
$src = 'FILE'; $D = 'work\PWN-01'
New-Item -ItemType Directory -Force "$D\orig","$D\scripts","$D\artifacts","$D\logs" | Out-Null
Copy-Item -LiteralPath $src -Destination "$D\orig\chall.orig"
Get-FileHash "$D\orig\chall.orig" -Algorithm SHA256 | Tee-Object "$D\logs\sha256.txt"
```

```bash
# VMware Kali：生成 runlog.sh；之后用 "$D/logs/runlog.sh" <命令> <参数...>，勿把密码/Token 放命令行
mkdir -p "$D/logs"
printf '%s\n' '#!/usr/bin/env bash' 'set -o pipefail' \
  '{ date -Is; printf "%q " "$@"; echo; "$@"; rc=$?; echo "[exit=$rc]"; exit "$rc"; } 2>&1 | tee -a "$(dirname "$0")/cmd.log"' > "$D/logs/runlog.sh"
chmod +x "$D/logs/runlog.sh"
```

- **原件不可改**：二进制补丁、脚本改写、解包都写副本；补丁必须记录“文件 SHA-256 + 偏移 + 原字节 + 新字节 + 验证结果”。
- **每步可复现**：脚本固定输入/随机种子（如需要）、依赖版本、目标地址/端口；至少保留一份从干净原件到 Flag 的 `solve.py`/`solve.sh`。
- **证据优先于记忆**：保存原始响应/抓包/内存 dump/崩溃 core/调试器截图；截图只是补充，关键结论同时保留文本日志。Cookie/Authorization/密码等敏感值脱敏，不把口令/Token 写入命令行或提交物。
- **模型使用留痕**：按现行规则，允许大模型答题但需提交完整推理分析日志（格式/入口以官方通知为准）；每个子智能体保存题号、时间、提示词、实际响应、工具调用及返回、采纳与否。只记录平台真实提供的记录，不伪造隐藏思维链；最终 Write-up 由队员手写。
- **Flag 纪律**：不猜 Flag、不爆破 Flag、不提交未验证格式；本地验证后远端复跑，按队内 SOP 记入 `state/flag_ledger.csv` 并保存提交截图与时间。出现多个部分分时先交已验证部分。
- **交接三行**：`已证实（证据路径）｜当前假设与下一步命令｜阻塞点与已排除方向`；接手人先复跑最小命令，不从头重做。

### 0.3 通用止损线与分工

- 同一假设 **20 分钟**无新证据 → 发题卡求第二意见；基础题 **40 分钟**不能稳定复现 → 换人；进阶题 **30–45 分钟**没有首步/可利用原语 → 停损，除非全队同意且有明确新线索。
- 4 人建议：Web+Crypto、Reverse+Pwn、AI+数据（其他文件另述）、指挥/运维兼日志/WP；缺人时按强项动态补位。题卡以 `state/task_queue.md` 为准；子智能体只做**有界子问题**（单文件/单假设/单脚本），返回证据和可复跑命令，不直接操作赛事平台、不代替队员提交。
- 优先级按“实际分值 × 自身命中率 × 剩余时间”决定；若赛时仍动态降分，早交稳分题；不要用旧届公式估算。

## 1. 密码学及杂项（Crypto / Misc）

### 1.1 题目识别信号

- 文本/附件为可见字符、Base 家族、转义串、二维码、压缩包、图片隐写或未知二进制头；题干只给一串数字/文件/若干样本。
- 公钥密码：出现 `n,e,c`、多组模数、`p,q` 提示、椭圆曲线参数 `(p,a,b,G,n)`、签名 `(r,s)`、同余/多项式/矩阵。
- 对称/序列：hex/base64 密文块、IV/nonce/counter、明文格式头、加密/解密 oracle、重复密钥流、LFSR/反馈多项式、国密 OID/常量。
- 进阶：大维矩阵/多项式环/小误差/小范数（格/LWE/NTRU/后量子）；多组 trace/功耗/时间/缓存样本（侧信道）；实现泄漏或错误注入。
- 杂项：pcap/日志/镜像/压缩包/文档元数据/未知编码，可能要求还原隐藏层或取证后得到密钥。

### 1.2 前 5 分钟分流

1. 建题卡：哈希、文件类型、长度、题面全部常量、Flag 格式、输入输出示例、是否有远端 oracle。
2. 先剥可逆编码，不把 Base64/hex/URL/压缩误判为“加密”；逐层记录 `输入 → 变换 → 输出`，防止叠层迷路。
3. 判断密码家族：数论参数→RSA/ECC；块/流/oracle→对称；签名/证书→认证；矩阵/多项式→格/PQ；trace→侧信道；pcap/文件→杂项取证。
4. 用已知结构做零成本判据：ECB 相同块、流密码 nonce 重用、同一 RSA 模数/公因数、ECDSA 相同 `r`、SM4/SM3 常量、AES S-box/TEA delta。
5. 先查“实现缺陷”再想“破标准算法”：小指数/共享因子/重用 nonce/弱随机/填充 oracle 的命中率远高于正面攻破标准算法。

### 1.3 标准解题流程

1. **建模**：写下已知量、未知量、关系式、每个量的字节序/位宽/模数；先做一页推导，再写脚本。
2. **剥壳/解码**：Python/CyberChef 逐层解码；压缩包先 `7z l`/`file`/`binwalk` 看结构，不直接覆盖原件。
3. **按家族做最小验证**：

| 家族 | 第一判据与最小攻击 | 交付证据 |
|---|---|---|
| RSA/数论 | 多模数求 gcd；小 `e` 直接开根；近素数/Fermat、Wiener、小根/Coppersmith；需要格时先看参数是否小 | 因子/私钥、明文整数、验证 `pow(m,e,n)==c` |
| ECC/签名/认证 | 同一 nonce 重用看相同 `r`；弱/有偏 nonce 用格；检查曲线参数、哈希截断、验签逻辑；MAC 比较是否可区分/长度扩展 | 恢复的 `k/d`，用私钥重签或解密验证 |
| 对称/序列 | ECB 块重放/拼接；CBC 位翻转/填充 oracle；CTR/nonce 重用异或已知明文；LFSR 用 Berlekamp–Massey | 解密脚本、明文、逐字节差异表 |
| 国产密码 | 先认 SM2/SM3/SM4 常量/OID/库调用；查模式、IV、padding、SM2 随机数重用、接口误用 | 用 `gmssl`/库重算的测试向量 |
| 格/后量子 | 认 LWE/NTRU/RLWE/Kyber/Dilithium 风格参数或题给格基；从题面脚手架跑 LLL/BKZ/小根/泄漏恢复；标准原语本身不正面硬破 | 可复跑 Sage 脚本、约化结果/密钥/明文 |
| 侧信道 | 检查 trace 数、采样长度、是否可对齐、是否给了功耗模型；先画平均 trace/找泄漏点，再做相关性/模板/时序统计 | 候选密钥字节的分数曲线、跨 trace 稳定性 |
| 杂项/取证 | `file`/元数据/归档/字符串；pcap 先协议层级再追踪流；日志按时间线关联；隐写先看通道和文件尾 | 原始对象哈希、提取命令、还原链 |

4. **脚本化验证**：解码/解密后检查 Flag 格式并反向验证；oracle 题固定查询预算与日志，只对题给实例；最后把手工步骤收敛为 `solve.py`。

```python
# crypto_triage.py —— 仅处理题目附件；RSA 共享因子与小指数开根
from math import gcd
from sympy import integer_nthroot

def shared_factor(moduli):
    for i in range(len(moduli)):
        for j in range(i + 1, len(moduli)):
            g = gcd(moduli[i], moduli[j])
            if 1 < g < moduli[i]:
                return g, moduli[i] // g, moduli[j] // g
    return None

def small_e_root(c, e):
    r, exact = integer_nthroot(c, e)
    return int(r) if exact else None

# ECDSA 同一曲线、同一 nonce 导致 r 相同（z 为按曲线阶截断后的哈希整数）：
# k = ((z1 - z2) * pow(s1 - s2, -1, n)) % n
# d = ((s1 * k - z1) * pow(r, -1, n)) % n
```

- **格/后量子最小实验**：在 Kali 的 Sage 环境确认 `Matrix(ZZ,...).LLL()` 可用；只对题给低维实例/脚手架动手，记录维度、模数、界和约化前后范数，不以“装了很多格攻击库”代替建模。
- **侧信道最小实验**：先对齐 trace；若题给首轮 S-box 功耗模型，可对每个密钥猜测 `g`、采样点 `t` 计算 `corrcoef(traces[:,t], [(Sbox[p ^ g]).bit_count() for p in plaintexts])`，比较正确字节的峰值是否稳定复现；时序题先做分布图/重复实验再下结论。

### 1.4 优先工具与替代

- **Windows 本机**：Python 3（`sympy`、`pycryptodome`、`gmpy2`、`numpy`、`z3-solver`）、CyberChef（离线页面）、7-Zip、Wireshark、VS Code；IDA Pro 9.2 用于定位二进制中的密码例程/常量。
- **VMware Kali**：`sage`（格/数论/ECC）、`hashcat`/`john`（仅题给哈希/压缩包）、`exiftool`、`binwalk`、`foremost`、`tshark`、`zsteg`、`gdb`；Python 虚拟环境预装 `pwntools`、`Crypto`、`sympy`、`numpy`。
- **替代**：没有 Sage 时，RSA/ECC 小问题用 Python `pow`/`sympy`，LLL 用 Kali 的 Sage 或 `fpylll`；没有 CyberChef 时用 Python `base64`/`codecs`/`zlib`；Windows 缺库时在 Kali 运行脚本，不临时联网装包。

### 1.5 常见坑

- Base64 误识别、重复解码不记录、字节序（大/小端）与位宽混淆；RSA 的 `c` 可能需 CRT 合并或按字节分段。
- ECDSA 公式忘记 `z` 截断/曲线阶；把签名验证通过当作私钥安全；标准算法正常但库误用（固定 nonce、低熵随机、无认证模式）。
- oracle 题被限流/状态变化后仍重复同一请求；没有保存响应导致无法写 WP；外部查询（如因子库）未确认赛时是否允许联网。
- 格/侧信道参数看错（误差界、模数、迹长度、对齐偏移）比算法不会更常见；先画图/量纲检查再跑重型工具。

### 1.6 止损与换人

- 15 分钟仍在猜编码层 → 用 CyberChef 的 Magic/手动分层并请队友交叉看题面；30 分钟无明确数学关系 → 换人或暂时搁置。
- RSA/ECC/对称题 30 分钟内没有一条可验证泄漏或数学判据 → 停止盲写脚本，交给擅长数论者；格/PQ/侧信道 25–30 分钟无脚手架可跑或首步不明 → 直接止损，不为“前沿考点”耗掉稳分时间。

### 1.7 可交给子智能体的精确提示模板

```text
你是密码学及杂项解题子智能体。只分析题号 [ID] 的授权附件与题面，不访问赛事平台，不提交 Flag。
输入：题面全文=[粘贴]；文件路径=[PATH]；SHA-256=[HASH]；已知 Flag 格式=[FORMAT]；可用环境=Windows 本机 + VMware Kali + Python/Sage。
任务：先列 3 个按命中率排序的假设及每个假设的判据；再执行最小验证，输出可直接复跑的 solve.py 或推导脚本。
约束：原件只读；每条命令、输出、退出码写入 [ARTIFACT_DIR]/logs；不得爆破 Flag、不得对非题目目标发起请求；失败也保留负结果。
返回格式：1) 结论与证据路径；2) 假设/已排除方向；3) 脚本与运行命令；4) 未解问题与建议止损时间。
```

## 2. Web 安全（Web）

### 2.1 题目识别信号

- 给 URL/域名/容器入口、源码包、HTTP 抓包、登录框、上传点、搜索/查询参数、JSON API、前端 JS、Cookie/JWT。
- 响应头出现网关/缓存/CDN/反代特征（`Server`、`X-Cache`、`Age`、`Via`、`CF-Cache-Status`），或题面强调“前端/后端不一致、缓存、代理”。
- 依赖清单（`package.json`、`pom.xml`、`requirements.txt`、`composer.lock`、镜像/Dockerfile）、组件版本、日志里只有请求无落盘文件（无文件攻击线索）。
- 源码中危险汇点：字符串拼接 SQL、`system/exec/eval`、`pickle/yaml.load`、模板拼接、文件路径/包含、反序列化、脚本引擎、JNDI/表达式解析。

### 2.2 前 5 分钟分流

1. 确认**唯一授权根地址**和实例范围；先看题面，不扫平台、不扫旁站、不扫共享第三方。
2. 浏览器手动走主流程 + Burp/curl 存基线：状态码、长度、响应体哈希、关键头、Set-Cookie、跳转；记录匿名/普通用户/管理员（题给）差异。
3. 从页面/JS 提取路由和参数：`robots.txt`、`sitemap.xml`、表单、`<script src>`、`fetch/axios` 路径、注释；若给源码，先读入口和鉴权中间件。
4. 按信号选分支：参数查询→SQLi/IDOR；上传→扩展名/MIME/路径；模板/表达式→SSTI/命令执行；登录/Token→会话/认证；依赖版本→组件/供应链；缓存/反代头→缓存/走私。
5. 先用无害证据证明：反射标记、布尔差异、A/B 身份越权、无害 `id`/`whoami` 输出；不直接删库、不写持久化后门、不碰非题目数据。

### 2.3 标准解题流程

```bash
# Kali：基线、技术栈与受控目录发现（替换占位符，保存全部原始输出）
curl -sS -i --max-time 10 "BASE_URL/" -o "$D/artifacts/home.txt"
whatweb -a 1 "BASE_URL" | tee "$D/artifacts/whatweb.txt"
ffuf -u "BASE_URL/FUZZ" -w "WORDLIST" -t THREADS -rate RATE \
  -mc 200,204,301,302,403 -of json -o "$D/artifacts/ffuf.json"
```

```python
# http_diff.py —— 只对题目实例做基线；日志中的 Cookie/Authorization/密码必须脱敏
import hashlib, requests
BASE_URL = "BASE_URL"
def snap(session, method, path, **kw):
    r = session.request(method, BASE_URL + path, allow_redirects=False, timeout=10, **kw)
    return {"status": r.status_code, "len": len(r.content),
            "sha256": hashlib.sha256(r.content).hexdigest(),
            "location": r.headers.get("Location"),
            "headers": {k: v for k, v in r.headers.items() if k.lower() not in ("set-cookie", "cookie", "authorization")}}
# 用法：a = snap(requests.Session(), "GET", "/api/item?id=1"); 保存 a 与对照响应
```

1. **攻击面与源码审查**：在 Kali 用 `rg -n "eval|exec|system|popen|render_template_string|pickle|yaml\\.load|unserialize|include|readfile|SELECT" SRC` 找汇点；从路由追到数据流和鉴权判断，区分“前端校验”与“服务端校验”。
2. **SQLi/NoSQLi**：单引号/布尔成对对照（`' and 1=1` vs `' and 1=2`）、排序/列数、错误/延时基线；确认后用手工最小 PoC，再决定是否用 `sqlmap --batch --level LEVEL --risk RISK --random-agent` 并保存输出；禁止堆叠写操作除非题目明确要求且可回滚。
3. **认证/授权/会话**：注册题给允许的账号 A/B；替换对象 ID、角色字段、Cookie/JWT；检查 `alg`、`kid`、签名、过期与刷新逻辑；越权以“同一接口 A 返回 200 而 B 返回 403/不同对象”取证。JWT 弱密钥只在本地离线字典测试，不攻击身份提供方。
4. **上传/命令执行/包含**：依次验证扩展名、Content-Type、文件头、路径解析和可达 URL；先用无害标记文件证明解析，再读题给 Flag 路径；模板/表达式/反序列化先做最小回显或时间证据，注意容器工作目录与权限。
5. **缓存/走私（仅专用题给实验端点）**：先记录 `Cache-Control`、`Vary`、`Age`、`X-Cache` 和缓存键；用无害 canary 测未键控头（如题面允许的转发头），确认只影响自己的挑战路径并立即清理。HTTP/1.1 请求走私仅在题面明确提供的反代实验环境测试，用 Burp Repeater（关闭自动更新 `Content-Length`）或原始 socket 发**一次**构造请求，观察连接复用/超时/后续响应错位；绝不向平台或共享上游发送走私/投毒探测。

```python
# raw_once.py —— 走私/协议题的最小原始请求发送器；payload 仅来自题给实验环境
import socket
def raw_once(host, port, request: bytes, timeout=5.0):
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(request); s.settimeout(timeout); out = b""
        try:
            while chunk := s.recv(65536): out += chunk
        except (TimeoutError, socket.timeout):
            pass
    return out
# 记录 request.hex()、响应原文、耗时；先用合法请求确认连接行为，再换题面提示的边界载荷
```

6. **供应链/组件/无文件**：从源码包或响应特征确定精确组件版本，核对题给变更/补丁差异、构建脚本、依赖混淆和恶意生命周期脚本；只读分析，不执行未知 `postinstall`。无文件线索优先查表达式/反序列化/脚本引擎/日志注入/内存马等“无新文件但能执行”的输入路径，记录请求→执行证据，不把普通上传缺失误判为无文件。综合利用时按“入口→鉴权绕过/注入→原语→读取 Flag”逐段验证并保存每段请求。

### 2.4 优先工具与替代

- **Windows 本机**：浏览器 DevTools、Burp Suite Community/Pro、curl.exe、Python `requests`/`httpx`、VS Code、7-Zip；IDA Pro 9.2 仅在需要分析随题原生组件/二进制中间件时使用。
- **VMware Kali**：`whatweb`、`ffuf`、`feroxbuster`、`sqlmap`、`jwt_tool`、`nikto`（小范围）、`rg`/Semgrep、`ysoserial`（仅题给 Java 反序列化实验）、Wireshark；源码 grep 与 HTTP 重放也可全在 Kali。
- **Python 替代**：无 Burp 时用 `requests.Session` 保存/重放原始请求；无 `jwt_tool` 时手工 base64url 解码并离线校验 HMAC；无 ffuf 时用小型自写词表循环并限速。赛前确认工具已离线可用，不在比赛时临时安装大型依赖。

### 2.5 常见坑

- 把扫描器结果当漏洞；未区分会话/重定向/Content-Length 变化；对动态页面用固定哈希误判；URL 编码、双写、分号/大小写差异没记录。
- SQLi 的 `--risk` 过高触发写操作或超时；上传只改后缀忽略 magic/二次渲染/路径；越权测试用错 Cookie；JWT 只解不验签。
- 缓存/走私探测污染其他队伍或平台；未确认实验边界就使用共享代理；供应链脚本直接在宿主机执行；无文件题误删日志或重启容器导致证据丢失。

### 2.6 止损与换人

- 10 分钟未画清入口/角色/数据流 → 请队友独立看题面与源码；30 分钟常见漏洞没有可复现差异 → 换假设或换人，不无界跑扫描器。
- 走私/缓存投毒/供应链/无文件：只有专用实验环境或强线索才启动；20–30 分钟没有可重复差分/版本证据 → 记录负结果并停损。不要为“高级名词”对生产式共享目标反复探测。

### 2.7 可交给子智能体的精确提示模板

```text
你是 Web 解题子智能体。只操作题号 [ID] 明确授权的实例 BASE_URL=[URL] 与题给账号；禁止扫描赛事平台/旁站/第三方服务，禁止提交 Flag。
输入：题面=[粘贴]；源码路径=[PATH]；测试账号说明=[ROLE_A/ROLE_B]；允许的请求预算=每分钟 [RATE] 次。
任务：用 [ARTIFACT_DIR]/logs 留痕；先给数据流与 3 个按命中率排序的漏洞假设，再按最小验证执行；保存每个原始请求/响应、状态码、长度、哈希、时间。
要求：优先稳分漏洞；走私/缓存投毒/供应链/无文件仅当题面明确给出实验环境或源码证据时尝试；不做破坏性写操作。
返回格式：1) 已证实漏洞及证据路径；2) 原始请求与可复跑脚本；3) 误报排除/已试负结果；4) 是否达到止损条件与下一步。
```

## 3. 逆向工程（Reverse）

### 3.1 题目识别信号

- PE/ELF/脚本字节码/固件/文档宏；`strings` 有成功/失败/Flag 提示、校验逻辑、输入长度限制；文件被 UPX/高熵区/自解密 stub 保护。
- 导入表出现 `IsDebuggerPresent`、`CheckRemoteDebuggerPresent`、`NtQueryInformationProcess`、`ptrace`、`rdtsc`、`mprotect`/`VirtualProtect`、`CreateProcess`/`fork`/`socket`/共享内存。
- 大题面：自定义字节码、解释器分发循环、多进程/多线程 IPC、密码常量（AES S-box、TEA delta、RC4、SM3/SM4、哈希初值）、反调试/反 VM 分支。

### 3.2 前 5 分钟分流

1. **先静态、后动态**：算哈希，在 Kali 执行 `file`/`checksec`/`readelf -hS`，Windows 用 Detect It Easy/PE-bear 看架构、编译器、节区、导入表、熵和签名；未知样本**不在 Windows 宿主机直接运行**。
2. 搜索关键字符串与导入：`strings -n 6`（PE 可加 `-el`），在 IDA Pro 9.2 中 `Shift+F12` 定位提示串，`X` 查交叉引用，定位 `main`/校验函数并重命名。
3. 识别保护：高熵节 + 解密循环/`VirtualProtect` = 自解密；大量间接跳转/分发器 = VM；`fork/pipe` = 多进程；反调试 API/计时 = 反调试；`FindCrypt`/`signsrch` 或常量扫描 = 密码算法。
4. 判断目标：求正确输入/密钥、还原协议、解出密文、patch 验证逻辑还是 dump 解密后代码；为每条路径写一个可观察判据。
5. 动态只在**题给隔离环境/快照 VM**进行；先跑一次正常输入，保存 `strace -f -s 200 -o trace.log ./chall` 或 Procmon/x64dbg 日志，再决定断点。

### 3.3 标准解题流程

1. **IDA Pro 9.2 静态建模**：自动分析后重命名 `main`、输入函数、校验函数、全局缓冲区；查看反编译（若已装 Hex-Rays）或汇编/Graph；记录关键分支条件、循环边界、常量地址；在脚本中保存 IDA Python 导出结果。
2. **动态验证**：Windows PE 用 x64dbg/IDA debugger（隔离 VM 快照内）在成功/失败分支下断；Linux 用 `strace`/`ltrace`/`gdb`（pwndbg/gef）。只下少量有假设的断点；输入 `AAAA...` 观察比较对象/长度/返回值。
3. **反调试/反 VM**：记录检测点（API、PEB、时序、进程名/CPUID、`/proc/self/status`）。优先在副本中把条件跳转改到“未检测到”分支，或在调试器中改返回值/标志位；每个补丁记录文件偏移、原字节、新字节与重新计算的哈希。若校验影响解密，必须先证明补丁不改变真实算法路径。
4. **混淆/自解密还原**：定位解密循环与目标内存区；在解密完成后（`VirtualProtect`/`mprotect` 断点或向解密区写后）下断，dump 内存/重建镜像（x64dbg Scylla dump/IAT、Linux `gcore`/`process_vm_readv` 或 gdb `dump memory`）；静态反编译 dump 副本。脚本混淆先还原编码层，不直接运行可疑宏。
5. **自定义 VM**：找 dispatcher（循环取 opcode、switch/跳转表、更新 PC/栈/寄存器），导出 `opcode → handler 地址 → 语义` 表；从 IDA 用 `idautils.XrefsFrom`/`idc.get_operand_value` 或 `idc.get_bytes` 导出跳转表/字节码；用 Python 写解释器复现，而不是手工追每条指令。先确认 opcode 宽度、字节序、PC 初始化、是否加密字节码。
6. **多进程协同**：用 `strace -f -s 200 -xx -e trace=%process,%network,%ipc,read,write`、Procmon/Process Explorer/x64dbg 附加子进程、Frida hook `read/write/send/recv` 记录 IPC；画进程树与消息格式，抓父进程发给子进程的字节并转成 Python stub/重放器。若父进程只校验子结果，分别验证两个进程输入输出，别只盯主进程。
7. **密码算法识别与还原**：按常量/轮函数识别 AES/RC4/TEA/国密/哈希，确认输入输出、轮数、字节序、密钥扩展；用公开测试向量验证重实现，或让原程序对已知明文加密做 oracle；不凭一个 S-box 就断言算法。

```python
# vm_harness.py —— 自定义 VM 骨架：handler 必须由 IDA 反汇编逐个确认后填入
state = {"pc": 0, "regs": [0] * 16, "stack": [], "mem": bytearray(0x10000)}
def run(code: bytes, handlers: dict, limit: int = 1_000_000):
    for _ in range(limit):
        op = code[state["pc"]]; state["pc"] += 1
        handlers[op](state)          # 例：加法/异或/压栈/弹栈/条件跳转/输出
        if op == 0xFF:               # 以实际题目的 HALT opcode 为准
            return state
    raise RuntimeError("VM did not halt; check opcode width / encrypted bytecode")
# 用法：从 handler 表逐步补全 handlers；用题给输入对比原程序输出与中间状态
```

### 3.4 优先工具与替代

- **Windows 本机**：**IDA Pro 9.2**（首选静态分析、反汇编/可用时反编译、补丁副本、IDAPython）、x64dbg、Detect It Easy、PE-bear、Process Monitor/Process Explorer、API Monitor、HxD；Python `pefile`、`capstone`、`unicorn`、`z3-solver`、`frida-tools`。
- **VMware Kali**：Ghidra、`rizin`/`radare2`/Cutter、`objdump`、`readelf`、`gdb`+pwndbg/gef、`ltrace`、`strace`、`upx`、Frida、QEMU（仅题给固件/异构架构）；Ghidra 可替代 IDA 做免费反编译，x64dbg 可替代 IDA debugger 做 Windows 动态调试。
- **Python 替代**：无 IDA 脚本环境时用 `capstone` 反汇编 + `pefile`/`pyelftools` 解析元数据；小段解密/VM 用 `unicorn` 模拟，约束求解用 `z3-solver`；复杂控制流优先 Unicorn/Ghidra，而非纯手抄汇编。

### 3.5 常见坑

- 在宿主机双击未知样本；只改原文件不留副本；ASLR/重定位导致 IDA 地址与运行时地址混用；32/64 位调用约定、字符串编码（UTF-16LE）看错。
- 反调试使程序走假分支或时间检查失败；单步破坏自修改代码；把 packer stub 当真实逻辑；dump 后未修 IAT/入口点；多进程只调父进程/断错 PID。
- VM handler 共用尾部、变长 opcode、字节码加密或 PC 相对偏移未还原；密码算法字节序/轮数/密钥扩展错误；把诱饵 Flag 字符串当答案。

### 3.6 止损与换人

- 15 分钟找不到入口/字符串无交叉引用 → 换 Ghidra/rizin 快速对照或请队友看保护壳；30 分钟反调试反复崩 → 改静态补丁/模拟路线，另派一人并行。
- 自解密 30 分钟未 dump 到有效代码；自定义 VM 40 分钟仍无法写出 5 个以上 handler 语义；多进程 30 分钟未抓清 IPC → 记录已有地图并止损/换人。不要在两天内把“从零手写完整 devirtualizer”当默认计划。

### 3.7 可交给子智能体的精确提示模板

```text
你是逆向工程子智能体。只分析题号 [ID] 的授权文件 [PATH]（SHA-256=[HASH]）；禁止访问赛事平台，禁止在宿主机运行未知样本。
环境：Windows 本机 IDA Pro 9.2 + Python；VMware Kali（Ghidra/rizin/gdb/strace/Unicorn）；隔离 VM 快照可运行题给样本。
任务：先给出架构/保护/入口/关键函数地图；再验证一个最小假设（反调试/自解密/VM/多进程/密码例程之一），产出 IDAPython 或 Python 脚本与证据。
约束：原件只读，补丁写副本并记录偏移/原字节/新字节；每条命令和输出写 [ARTIFACT_DIR]/logs；不伪造运行结果。
返回格式：1) 静态与动态证据路径；2) 函数/偏移/常量表；3) 复跑步骤与脚本；4) 未解决项和止损建议。
```

## 4. Pwn（二进制漏洞利用）

### 4.1 题目识别信号

- 给 ELF/PE + `nc HOST PORT`/容器服务，菜单（create/edit/show/delete）、读入长度、`gets/read/scanf/printf`、`malloc/free`、协议包头/长度字段、线程/并发或题给 VM/QEMU 设备。
- `checksec` 显示栈溢出/无 Canary/NX 关闭、Partial RELRO、无 PIE 等；或堆题有 UAF/double free/off-by-null/重叠块；或格式化字符串直接 `printf(buf)`。
- 进阶信号：协议 magic/length/type 解析器、线程/共享状态、竞态窗口、题目给内核/虚拟化设备源码或 QEMU 启动脚本；要求“完整利用链”而非单点跳转。

### 4.2 前 5 分钟分流

1. 复制原件并哈希；Kali 执行 `file ./chall`、`checksec --file=./chall`、`ldd ./chall`、`strings -n 5 ./chall`；确认架构、libc/ld 版本、题给 libc 哈希。
2. 本地跑正常输入/菜单，记录 PID、输入输出；远端仅连接题给 `HOST:PORT` 做握手/菜单基线，不发扫描或洪水。
3. 快速归类：输入落到固定栈缓冲→栈；`malloc/free` 菜单→堆；用户串进 `printf`→格式化；长度/状态机→协议；线程/无锁共享→竞争；虚拟化设备→先确认题给环境/设备代码。
4. 查缓解：Canary、NX、PIE、RELRO、FORTIFY、seccomp；`seccomp-tools dump ./chall`（若适用）；决定 ret2win/ROP/ret2libc/heap/format 路线。
5. 记录首个小目标：泄露一个地址、控制返回地址、得到一次任意写、让竞态成功一次；不要一上来写“完整 shellcode”。

### 4.3 标准解题流程

```python
# solve.py —— pwntools 骨架（在 Kali 运行；HOST/PORT 只用题目给的服务）
from pwn import *
context.binary = ELF("./chall", checksec=False)
context.log_level = "debug"
HOST, PORT = "HOST", int("PORT")
def start():
    return remote(HOST, PORT)          # 本地调试改 process("./chall")
def menu(io, choice, data=None):
    io.sendlineafter(b"> ", str(choice).encode())
    if data is not None:
        io.send(data)
def solve():
    io = start()
    # 1) 用 cyclic/读回/越界读得到偏移或泄漏；2) 计算基址/目标；3) 发利用链；4) 读 Flag
    return io
if __name__ == "__main__":
    io = solve()
    io.interactive()
```

1. **本地环境对齐**：若题给 libc/ld，用匹配的 loader（如 `./ld-linux-x86-64.so.2 --library-path . ./chall`）或 `patchelf` 副本；记录 `ldd`、libc SHA-256、符号偏移；远端先泄漏再算基址，不把本地地址写死。
2. **栈**：`cyclic(256)` 定位偏移，确认崩溃地址；有 Canary 先找泄漏（格式化/越界读/题给后门）；有 PIE 先泄漏代码指针；无 NX 可测 shellcode，NX 开则用 ROP/ret2libc。ret2libc 常用 `pop rdi; ret` 调 `puts@plt` 泄漏 libc，返回 `main`，再算 `system` 与 `/bin/sh`；注意栈 16 字节对齐，必要时加一个 `ret` gadget。
3. **格式化字符串**：先 `%p.%p...` 找栈偏移与参数位置；用 `fmtstr_payload` 或手工 `%n` 写 GOT/返回地址/题给函数指针；有 NX/PIE/RELRO 时先泄漏再写；每次写入验证目标字节与可写性。
4. **堆**：确认 glibc 版本与分配器行为；用 pwndbg/gef 观察 chunk 元数据、tcache/fastbin/unsorted bin、safe-linking；按“泄漏（unsorted/overlap/越界读）→ 重叠块/任意写 → 控制流”搭链。glibc 2.34+ 已移除 `__malloc_hook/__free_hook`，优先考虑题给函数指针、exit handlers、stdout/FSOP、返回地址覆盖或题给 libc 的具体 gadget；不要照搬旧版本脚本。
5. **协议解析**：从题给源码/抓包还原帧格式与状态机，用 `struct.pack` 写消息构造器；检查长度加减、整数溢出、负数/截断、声明长度与实际读取不一致、类型混淆；每次只改变一个字段并记录响应，避免无界 fuzz 把服务打挂。
6. **条件竞争**：找无锁共享状态/TOCTOU/双重操作；用 `threading.Barrier` 让 2–N 个连接尽量同时命中题给服务，记录成功次数/总次数与单次请求量；只针对题目实例小规模验证，不制造流量洪泛或拒绝服务。

```python
# race_probe.py —— 只用于题目允许并发的服务；N 按题面小规模设置
import socket, threading
HOST, PORT, N = "HOST", int("PORT"), 2
barrier = threading.Barrier(N); results = []
def hit(i):
    s = socket.create_connection((HOST, PORT), timeout=5); s.settimeout(5)
    # 先按题目协议完成登录/准备，再在临界点前 barrier.wait()，随后 sendall(frame_i)
    barrier.wait(); s.sendall(b"FRAME_PLACEHOLDER"); results.append(s.recv(4096)); s.close()
threads = [threading.Thread(target=hit, args=(i,)) for i in range(N)]
[t.start() for t in threads]; [t.join() for t in threads]
```

7. **虚拟化逃逸**：仅当题面明确给出本地 QEMU/内核/设备与实验边界时启动。先读设备源码/启动参数，确认 MMIO/PIO/队列/越界或 UAF 面与宿主/客机版本；核对是否为精确版本已知 CVE 并复现题给 harness；本地快照验证后只对题给实例提交。两天内没有虚拟化/内核利用经验者只准备检查表，不默认投入主攻时间。
8. **完整链验证**：把交互收束为 `solve.py`，从干净进程复跑两次，保存远端交互 transcript、libc/偏移、Flag 与提交时间；若只有部分原语，保留脚本与内存证据，供队友接手。

### 4.4 优先工具与替代

- **Windows 本机**：IDA Pro 9.2（反编译/结构体/栈帧/交叉引用，分析 PE/ELF 均可）、Python 3 + `pwntools`（若本机安装受限则写包发送脚本）、`ROPgadget`/`one_gadget`（可在 Kali）；Windows 原生 PE 题用 x64dbg/WinDbg（隔离 VM）。
- **VMware Kali**：`pwntools`、`checksec`、`pwndbg`/`gef`、`ROPgadget`、`one_gadget`、`seccomp-tools`、`patchelf`、`gdb`、`ltrace`/`strace`、`socat`（本地复现服务）、QEMU（仅题给虚拟化环境）。
- **Python 替代**：无 pwntools 时用 `socket` + `struct` + `ctypes` 写收发包和地址计算；无 `one_gadget` 时从题给 libc 导出 `system`/`/bin/sh` 并检查约束；无 `pwndbg` 时用 gdb `heap`/`x` 与 glibc 源码辅助。

### 4.5 常见坑

- 本地 libc/ld 与远端不一致；PIE 未泄漏就写死地址；64 位栈未对齐；`sendline` 多出的换行或 NUL/换行受限的 payload 处理不当；Canary 末字节为 `\x00` 的细节忽略。
- 堆：glibc 版本差异、tcache key/safe-linking、重复 free 检测、调试器分配干扰；照搬旧 hook 脚本在 2.34+ 失效。
- 格式化字符串：偏移/参数位置错、`%n` 写入长度/顺序错、遇到 NUL 截断；协议：字节序/长度字段/CRC 未按实际算；竞争：只测一次就断言不可能。
- 远端超时/断连后无限重试；把本地服务进程打崩后忘重启；对题目服务高并发造成非预期 DoS；虚拟化逃逸未确认授权边界。

### 4.6 止损与换人

- 15 分钟本地输入/崩溃行为不清 → 请队友对照 IDA/源码；30 分钟栈/格式化题没有偏移或可控泄漏 → 换人或止损。
- 堆题 35–40 分钟仍无泄漏/重叠原语或未确认 glibc 版本 → 交擅长堆者；竞争 20–25 分钟没有一次可重复成功；虚拟化逃逸 20–30 分钟没有题给 harness/已知版本线索 → 立即停损，保留负结果。

### 4.7 可交给子智能体的精确提示模板

```text
你是 Pwn 解题子智能体。只分析题号 [ID] 的授权文件 [PATH]（SHA-256=[HASH]）及题给服务 HOST=[HOST], PORT=[PORT]；禁止扫描赛事平台/旁站，禁止对服务做洪水或拒绝服务。
环境：Windows 本机 IDA Pro 9.2 + Python；VMware Kali（pwntools/pwndbg/checksec/ROPgadget）；本地仅用副本。
输入：题给 libc=[LIBC_PATH/SHA]；checksec=[结果]；题面与交互样例=[粘贴]。
任务：先给漏洞类别与利用路线假设（按成功率排序），每步在本地验证并保存日志；最后输出可复跑的 solve.py、偏移/泄漏/基址计算和 Flag 证据。
约束：不爆破 Flag；不无限重试；竞态仅小规模验证；保留核心 dump/交互 transcript；失败也写清已排除路线与止损点。
返回格式：1) 缓解与版本；2) 原语/偏移/脚本；3) 本地与远端证据路径；4) 阻塞项与是否建议换人。
```

## 5. 交卷前 10 分钟检查单

- [ ] 每题有独立目录、原件哈希、最终 `solve.py`/命令与 Flag 验证记录；能从干净原件复跑。
- [ ] 关键请求/响应、崩溃 core、调试器输出、脚本 stdout/stderr 均已落盘；补丁偏移与原始字节有记录。
- [ ] 已提交 Flag 与平台记录核对（题号、时间、最后一次有效提交）；未验证的猜测不提交。
- [ ] 子智能体/大模型原始交互、工具调用与返回已归档；最终 Write-up 为队员手写，不直接复制模型文本。
- [ ] 未对赛事平台、报名站或第三方依赖进行扫描/攻击；高级题探测均限于题给实验环境。
- [ ] 录屏/场地录像仍在持续（含轮休），原始文件不剪辑；赛后按官方入口与时限备份提交。
