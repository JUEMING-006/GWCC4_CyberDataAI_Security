# CTF Skills 接入记录（ljagiello/ctf-skills 核心 9 项）

- 接入日期：2026-12-25 20:26:46 +08:00（Asia/Shanghai）
- 执行者：子智能体 `ctf-skills-integrator`（tree-0a79e4a894726337）
- 工作区：`D:\Users\jueming\Desktop\GWCC4_CyberDataAI_Security`
- 状态：**文件接入与静态校验完成**。本记录只证明文件落盘、内容哈希与 frontmatter 检查结果，不构成“DSH 动态加载已通过”的结论；动态加载/调用验收由主智能体负责。

## 1. 来源、日期与许可

| 项目 | 记录 |
|---|---|
| 上游仓库 | `https://github.com/ljagiello/ctf-skills`（见源仓库 `CITATION.cff` 的 `repository-code`；标题 `ctf-skills`，作者 Lukasz Jagiello） |
| 本地临时源目录 | `C:\Users\jueming\AppData\Local\Temp\gwcc_tsecbench_trial\repos\ctf-skills-src\ctf-skills-main`（仅作只读复制源） |
| 源目录时间戳 | `CreationTime` / `LastWriteTime` 均为 `2026-12-24T14:07:58+08:00`；源目录无 `.git`，下载日期按文件系统时间戳记录为 **2026-12-24**（无法用 git 元数据复核），本次接入日期为 **2026-12-25** |
| 许可 | **MIT License**，`Copyright (c) 2026 Lukasz Jagiello` |
| 源 `LICENSE` | 1,072 bytes；SHA256 `25fb2cfc684b4f1e510e8ecf2deeeedfe9ee80ebae4c41b806baa439857a394b`（接入前后一致；未复制到 `.dsh/skills` 根，以保留 MIT 文本于此记录） |
| 网络与安装 | 未联网下载或安装任何东西；**未运行**源仓库任何安装脚本（包括 `scripts/install_ctf_tools.sh`、`npx skills add` 等） |

MIT 许可原文见本文第 7 节。

## 2. 接入目录、文件数与大小

接入位置：`D:\Users\jueming\Desktop\GWCC4_CyberDataAI_Security\.dsh\skills\`。

| 技能目录 | 文件数 | 字节数 | 大小（KiB） | 目录内保留的相对资源 |
|---|---:|---:|---:|---|
| `solve-challenge` | 2 | 18,841 | 18.40 | `SKILL.md`、`difficulty-routing.md` |
| `ctf-web` | 25 | 577,584 | 564.05 | `SKILL.md`、同目录参考 `.md`、`scripts/async_fuzz.py` |
| `ctf-crypto` | 21 | 600,984 | 586.90 | `SKILL.md`、同目录参考 `.md` |
| `ctf-reverse` | 23 | 522,873 | 510.62 | `SKILL.md`、同目录参考 `.md` |
| `ctf-pwn` | 71 | 1,148,446 | 1,121.53 | `SKILL.md`、同目录参考 `.md`、`pwnable-tw/`（含 `README.md`）、`scripts/*.py` |
| `ctf-ai-ml` | 4 | 71,944 | 70.26 | `SKILL.md`、同目录参考 `.md` |
| `ctf-forensics` | 16 | 361,660 | 353.18 | `SKILL.md`、同目录参考 `.md` |
| `ctf-misc` | 15 | 274,213 | 267.79 | `SKILL.md`、同目录参考 `.md` |
| `ctf-writeup` | 1 | 4,823 | 4.71 | `SKILL.md` |
| **合计** | **178** | **3,581,368** | **3,497.43（3.4155 MiB）** | 3 个子目录（`ctf-web/scripts`、`ctf-pwn/pwnable-tw`、`ctf-pwn/scripts`） |

结构核对：

- `.dsh/skills/` 根**只有上述 9 个目录**，没有 `README.md`、`LICENSE` 或其他平铺文件。
- `ctf-pwn/pwnable-tw/README.md` 是 `ctf-pwn` 技能目录内部的上游相对资源，不是 `.dsh/skills` 根的平铺文件，按“完整保留技能目录内容”的要求原样保留。
- 未接入：`ctf-osint`、`ctf-malware`、`ctf-similar-search`；未复制根目录的 `evals/`、`tests/`、`scripts/`（含安装脚本）、`README.md`、`CITATION.cff`、`.github/` 等。
- 仅新增 `.dsh/skills/**` 与本文件；未修改 `AGENTS.md`、`README.md`、`playbooks/` 或其他既有文件，未创建 git commit/push。

## 3. SHA256 复制前后抽查与全量比对

方法：复制前对源关键文件计算 SHA256；复制后对源目录与 `.dsh/skills` 的**全部 178 个文件**逐一计算 SHA256 并比较文件列表与字节数。结果：**178/178 文件哈希一致，mismatches=0，无任何文件内容改动**。全量清单（按 `sha256  skill/相对路径` 排序后拼接）的摘要为：

`3143ba13c389f5b7a4b89fae95eaf786114b43b411831f8babd84d45eb2abab5`（源与目标相同；此为本次派生的清单摘要，不是上游发布摘要）。

### 3.1 SKILL.md 与 LICENSE

| 相对路径 | 字节 | 复制前 SHA256（源） | 复制后 SHA256（目标） | 结果 |
|---|---:|---|---|---|
| `LICENSE`（仅源） | 1,072 | `25fb2cfc684b4f1e510e8ecf2deeeedfe9ee80ebae4c41b806baa439857a394b` | 源文件仍为 `25fb2cfc684b4f1e510e8ecf2deeeedfe9ee80ebae4c41b806baa439857a394b`（未复制） | 一致 |
| `solve-challenge/SKILL.md` | 11,007 | `a18d5aa7cee44bfdfb9d9b6cbf9e464595cca546162101405471f625fec077aa` | `a18d5aa7cee44bfdfb9d9b6cbf9e464595cca546162101405471f625fec077aa` | 一致 |
| `ctf-web/SKILL.md` | 17,511 | `1b1c0bea68cc04845c0d5bfafa65a18716a59f32f9fa14654ab6a97f9bd36a90` | `1b1c0bea68cc04845c0d5bfafa65a18716a59f32f9fa14654ab6a97f9bd36a90` | 一致 |
| `ctf-crypto/SKILL.md` | 23,332 | `de8bf2786fc45763c74ed402607b27ffafcfd8a16c24496e7f7f7c6d7754a530` | `de8bf2786fc45763c74ed402607b27ffafcfd8a16c24496e7f7f7c6d7754a530` | 一致 |
| `ctf-reverse/SKILL.md` | 15,934 | `f8df1575e6e0d2452058de2529901a60755e03d2ab8b65cb89bd68cb840229a0` | `f8df1575e6e0d2452058de2529901a60755e03d2ab8b65cb89bd68cb840229a0` | 一致 |
| `ctf-pwn/SKILL.md` | 20,932 | `ca3b7254d973c18d2b30fd1f07db1ea30a2a032560031589786d1a3cfa0d4237` | `ca3b7254d973c18d2b30fd1f07db1ea30a2a032560031589786d1a3cfa0d4237` | 一致 |
| `ctf-ai-ml/SKILL.md` | 7,088 | `5b9911c99ff161de1b584251824b9cccc31c02f6a3e467cae5e503032f55c1a4` | `5b9911c99ff161de1b584251824b9cccc31c02f6a3e467cae5e503032f55c1a4` | 一致 |
| `ctf-forensics/SKILL.md` | 21,662 | `73178aea93d958dab713805c88cd52501c3140b74780821356bc3294741a8a5d` | `73178aea93d958dab713805c88cd52501c3140b74780821356bc3294741a8a5d` | 一致 |
| `ctf-misc/SKILL.md` | 22,536 | `9ca4f2e3178c01cb16c8b1472b9f54a9adf03a7d0b341d35d23c208a69f46e40` | `9ca4f2e3178c01cb16c8b1472b9f54a9adf03a7d0b341d35d23c208a69f46e40` | 一致 |
| `ctf-writeup/SKILL.md` | 4,823 | `09633dc2d75f6c4dc3377337391844ac883041c739d80fe4b72d90d73bc4fa23` | `09633dc2d75f6c4dc3377337391844ac883041c739d80fe4b72d90d73bc4fa23` | 一致 |

### 3.2 随技能目录复制的 6 个脚本

| 相对路径 | 字节 | 复制前 SHA256（源） | 复制后 SHA256（目标） | 结果 |
|---|---:|---|---|---|
| `ctf-web/scripts/async_fuzz.py` | 7,061 | `f3a0835f56cccb1d2db359030026943129dabcb74220f2c09e179fd2f6c10e39` | `f3a0835f56cccb1d2db359030026943129dabcb74220f2c09e179fd2f6c10e39` | 一致 |
| `ctf-pwn/scripts/fmtstr_payload_suite.py` | 3,174 | `d658907fbb09b8fb60cd7560f1d0cef9253a5117f0ae819500b19cd16388f513` | `d658907fbb09b8fb60cd7560f1d0cef9253a5117f0ae819500b19cd16388f513` | 一致 |
| `ctf-pwn/scripts/ret2libc_two_stage.py` | 2,571 | `aa51ac44052e155280a266b980b0a26e9fb466341ac8f54108f552108a20bc7a` | `aa51ac44052e155280a266b980b0a26e9fb466341ac8f54108f552108a20bc7a` | 一致 |
| `ctf-pwn/scripts/seccomp_orw_generator.py` | 3,305 | `71e93bf5ae8185702f6fb85c5fda3c71c8512c38ac75029c01abd968fdf98fb5` | `71e93bf5ae8185702f6fb85c5fda3c71c8512c38ac75029c01abd968fdf98fb5` | 一致 |
| `ctf-pwn/scripts/shellcraft_asm.py` | 2,776 | `09336b716cc828f419682f12e878c09bb466acbcc26340507c3ad101ef2a2f90` | `09336b716cc828f419682f12e878c09bb466acbcc26340507c3ad101ef2a2f90` | 一致 |
| `ctf-pwn/scripts/srop_execve.py` | 2,724 | `2e49a795cde316ae5c648e419b425bf8b9b25a85f7700ca1d58c4b5101b335d9` | `2e49a795cde316ae5c648e419b425bf8b9b25a85f7700ca1d58c4b5101b335d9` | 一致 |

## 4. Frontmatter 检查结果

检查方法：读取每个技能目录的 `SKILL.md`，确认首行为 `---` 且存在闭合 `---`；提取顶层 `name`、`description`、`license`、`compatibility`、`allowed-tools` 及 `metadata` 字段；以正则 `^[a-z0-9]+(?:-[a-z0-9]+)*$` 校验 `name` 为 kebab-case，并要求 `name` 与目录名完全相同、`description` 非空。

结果：**9/9 全部通过**。所有技能均为 `license: MIT`、`metadata.author: Lukasz Jagiello`，均含 `compatibility` 与 `allowed-tools` 字段；未改动任何 frontmatter。

| 技能目录 | `name`（kebab-case 且与目录一致） | `description` 字符数（非空） | `metadata.user-invocable` | `metadata.argument-hint` | `allowed-tools` | 结果 |
|---|---|---:|---|---|---|---|
| `solve-challenge` | `solve-challenge` | 514 | `"true"` | `[category] [challenge-file-or-url]` | Bash Read Write Edit Glob Grep Task WebFetch WebSearch Skill | PASS |
| `ctf-web` | `ctf-web` | 558 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch Skill | PASS |
| `ctf-crypto` | `ctf-crypto` | 316 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch | PASS |
| `ctf-reverse` | `ctf-reverse` | 598 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch | PASS |
| `ctf-pwn` | `ctf-pwn` | 595 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch | PASS |
| `ctf-ai-ml` | `ctf-ai-ml` | 345 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch | PASS |
| `ctf-forensics` | `ctf-forensics` | 416 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch | PASS |
| `ctf-misc` | `ctf-misc` | 553 | `"false"` | — | Bash Read Write Edit Glob Grep Task WebFetch WebSearch Skill | PASS |
| `ctf-writeup` | `ctf-writeup` | 228 | `"true"` | `[challenge-name]` | Bash Read Write Edit Glob Grep Task WebFetch WebSearch | PASS |

## 5. 兼容性风险与使用注意

1. **Claude 生态字段不应当作 DSH 的强制语义**：`allowed-tools`、`compatibility`、`metadata.user-invocable`、`metadata.argument-hint` 均原样保留。DSH 未必强制执行 `allowed-tools`，也未必依据 `user-invocable: "false"` 禁止调用、未必替换 `$ARGUMENTS` 或解析 `/ctf-*` 斜杠命令。实际可用工具与权限由 DSH 会话配置决定，不能把 `allowed-tools` 当安全边界。
2. **运行环境差异**：上游 `compatibility` 声明假设具备文件系统、bash、Python 3 与互联网访问（“Claude Code or similar”）。当前主机是 Windows/PowerShell，Linux/pwntools 类操作需按 `AGENTS.md` 走 Kali（`/opt/gwcc-pwn-venv/bin/python`）；文档中的 `apt`、`brew`、`pip`、`~/.ctf-tools`、`ctf-web/payloads/...` 等路径/命令需要按本机环境调整。本次未联网安装任何依赖。
3. **不要盲跑上游安装脚本**：源仓库根 `scripts/install_ctf_tools.sh` 未接入 `.dsh/skills`（根 `scripts/` 全部未复制）。因此下列引用在接入副本中找不到脚本，属于预期行为：
   - `solve-challenge/SKILL.md`：`bash scripts/install_ctf_tools.sh ...` 及链接 `../scripts/install_ctf_tools.sh`；
   - `ctf-web/SKILL.md`、`ctf-web/pat-reference.md`：`scripts/install_ctf_tools.sh pat/all/--verify`；
   - `ctf-pwn/SKILL.md`：`bash scripts/install_ctf_tools.sh python`；
   - `ctf-reverse/unicorn-emulation.md`：注释提及 `scripts/install_ctf_tools.sh`。
   如确需安装工具，应赛前人工审阅脚本与许可、在获准环境按赛事规则执行；本次未执行。
4. **可选外部资源未安装**：`ctf-web` 的 PayloadsAllTheThings 批量 payload 仓库（`~/.ctf-tools/PayloadsAllTheThings` 或 `ctf-web/payloads/...`）与 Playwright MCP、Burp Suite MCP 等均未安装/未配置；`pat-reference.md` 明确说明离线示例仍可用，批量词表按需另行准备。其他技能中提及的 MCP、调试器、GPU/ML 库等也需按实际环境确认。
5. **上游自身缺失的引用**：`solve-challenge/difficulty-routing.md` 引用了 `python3 solve-challenge/scripts/ctf_router.py`（第 50、225 行），但源仓库中不存在 `ctf_router.py`（全仓库检索无结果），源 `solve-challenge/` 也只有 `SKILL.md` 与 `difficulty-routing.md`。这是上游既有断链，不是本次复制造成。
6. **跨技能相对链接**：
   - 因 9 个目录保持兄弟结构，指向已接入目录的相对链接仍可解析，例如 `solve-challenge` → `../ctf-web/tools-mcp.md`，`ctf-web` → `../ctf-crypto/modern-ciphers-2.md`、`../ctf-crypto/ecc-attacks.md`、`../ctf-misc/encodings.md`，`ctf-crypto` → `../ctf-web/auth-infra.md`，`ctf-reverse` ↔ `../ctf-pwn/tools-mcp.md` / `../ctf-web/tools-mcp.md`，`ctf-web/tools-mcp.md` → `../solve-challenge/SKILL.md`。
   - 因按任务要求未接入 `ctf-osint`、`ctf-malware`、`ctf-similar-search`，相关路由/链接不可用：`solve-challenge/SKILL.md` 的 `/ctf-osint`、`/ctf-malware`；`ctf-web/SKILL.md` 的 `/ctf-osint` 与 `ctf-similar-search`；`ctf-reverse/SKILL.md` 的 `/ctf-malware`；`ctf-forensics/SKILL.md` 的 `/ctf-malware`、`/ctf-osint`；`ctf-misc/SKILL.md` 的 `/ctf-osint`；`ctf-misc/encodings.md` 的 `../ctf-osint/social-media.md` 链接；`ctf-misc/games-and-vms-4.md` 对 `ctf-osint/web-and-dns.md` 的文字引用。遇到这些方向时不要假设对应技能存在。
7. **附带脚本未执行**：`ctf-web/scripts/async_fuzz.py` 与 `ctf-pwn/scripts/` 下 5 个 Python 脚本已原样复制，但本次**没有运行**（未产生 `__pycache__`）。其中 `async_fuzz.py` 是向用户提供的 URL 发送 HTTP 请求的模糊测试助手，依赖 `requests` 等；`ctf-pwn/scripts/*.py` 可能依赖 pwntools/Keystone 等，建议只在 Kali pwn 虚拟环境按授权题目使用。脚本不会被技能加载自动执行。
8. **内容性质与操作边界**：技能正文包含面向 CTF 的 Web 利用、二进制利用、AI/ML 攻击、反分析等双用途技术内容，属于上游原文。实际使用仍应遵守 `AGENTS.md`：只针对比赛/训练授权的题目目标，不扫描或干扰非授权系统，不保存不必要的敏感信息。
9. **验证边界**：本次仅完成文件复制、全量 SHA256 比对、frontmatter 静态检查与目录结构核对；未调用 `skill` 工具运行这些上游技能，未验证 DSH 的加载器解析、工具权限、参数替换或实际执行效果。**不声称已通过 DSH 动态加载。**

## 6. 回退方法

本次接入前 `.dsh`、`.dsh/skills` 与 `tools/ctf_skills_integration.md` 均不存在。仅删除本次新增的 9 个技能目录与本记录文件即可回退；如 `.dsh/skills` 或 `.dsh` 为空，再删除空目录：

```powershell
$ws = 'D:\Users\jueming\Desktop\GWCC4_CyberDataAI_Security'
$skills = @('solve-challenge','ctf-web','ctf-crypto','ctf-reverse','ctf-pwn','ctf-ai-ml','ctf-forensics','ctf-misc','ctf-writeup')
foreach ($s in $skills) {
    $p = Join-Path $ws ".dsh\skills\$s"
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Recurse -Force }
}
$doc = Join-Path $ws 'tools\ctf_skills_integration.md'
if (Test-Path -LiteralPath $doc) { Remove-Item -LiteralPath $doc -Force }
# 仅在目录为空时清理，避免误删其他智能体后来写入的文件
$skillsRoot = Join-Path $ws '.dsh\skills'
if ((Test-Path -LiteralPath $skillsRoot) -and -not (Get-ChildItem -LiteralPath $skillsRoot -Force)) {
    Remove-Item -LiteralPath $skillsRoot -Force
}
$dshRoot = Join-Path $ws '.dsh'
if ((Test-Path -LiteralPath $dshRoot) -and -not (Get-ChildItem -LiteralPath $dshRoot -Force)) {
    Remove-Item -LiteralPath $dshRoot -Force
}
```

若其他智能体已在 `.dsh` 下新增内容，只删除上述 9 个目录与本记录文件，不要递归删除整个 `.dsh`。源临时目录未被修改，必要时可从源目录重新复制。

## 7. MIT License（上游 LICENSE 原文）

```text
MIT License

Copyright (c) 2026 Lukasz Jagiello

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 8. 主智能体动态加载验收（2026-12-25 20:30 左右）

- 接入后本会话 `available_skills` 已实时出现 `solve-challenge`、`ctf-web`、`ctf-crypto`、`ctf-reverse`、`ctf-pwn`、`ctf-ai-ml`、`ctf-forensics`、`ctf-misc`、`ctf-writeup` 九项，描述来自各 `SKILL.md` frontmatter，说明 DSH 项目技能发现成功。
- 主智能体实际调用 `skill("ctf-writeup")`，成功返回技能正文与资源目录 `.dsh/skills/ctf-writeup`，确认按需加载链路可用。
- `ctf-writeup` 只用于内部草稿/交接；官方要求由队伍真人手写的 CTF Write-up，不能把自动生成稿直接冒充手写最终提交。
- 其余 8 个技能已发现但未逐一做解题调用验收；正式使用仍须遵守 `AGENTS.md` 的官方规则、目标范围和模型日志要求。

## 9. Codex 镜像 `.agents/skills`（2026-12-26）

- Codex 官方手册的仓库技能约定是 `.agents/skills/`（从当前目录向上扫描到仓库根），个人技能在 `~/.agents/skills/`；Codex **不扫描** `.dsh/skills/`。
- 因此把 `.dsh/skills/` 的 9 个技能目录原样复制到 `.agents/skills/`，两处各 178 个文件，逐文件 SHA-256 比对 `mismatch=0`。
- `.dsh/skills/` 保留给 DSH；`.agents/skills/` 供 Codex 自动发现。两处内容保持一致，修改技能时需同步两处。
