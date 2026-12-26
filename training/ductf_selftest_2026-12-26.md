# DUCTF 2024 公开题机制自测（2026-12-26）

> 性质：公开题流程回归/机制自测，**不是未见题能力提升证明，也不是 A/B 实验**。  
> 隔离方式：只把题面和 `publish/` 附件复制到 `%TEMP%\gwcc_ductf_selftest\20261226\`；三个全新子智能体各自只读一个任务目录，不接触原仓库答案、工作区或互联网。评分答案只在主智能体评分端比对，不回显答案内容。

## 结果

| 题目 | 类别 | 状态 | 证据级 | 耗时 | 结果与原因 |
|---|---|---|---|---:|---|
| `misc/wackyrecipe` | Misc | `passed` | L3 `local_verified` | 约 141 秒 | 仅用 `recipe.txt` 与 Python 标准库独立推导候选；主智能体在评分端比对官方静态答案，**匹配**。未提交赛事平台，`platform_confirmed=false`。 |
| `crypto/my-array-generator` | Crypto | `missing` | L0 | 约 60 秒 | `publish/output.txt` 是 17 字节普通文本 `../src/output.txt`（Git 符号链接占位），真实密文输出未保存；不跟随目录外引用，无法恢复候选。 |
| `crypto/three-line-crypto` | Crypto | `missing` | L0 | 约 31 秒 | `encrypt.py` 17 字节、`passage.enc.txt` 22 字节，均为 `../src/...` 路径占位文本；真实源码/密文缺失。 |

## 验证到的机制

1. **缺测单列有效**：两道缺料题没有被误报为 failed 或 passed；主智能体确认是材料缺失，未让子智能体跟随 `../src/`。
2. **候选与答案分离有效**：求解子智能体只输出候选与推导；主智能体在评分端检查官方答案，`wackyrecipe` 匹配，不把答案文件挂给求解端。
3. **平台确认独立**：`wackyrecipe` 仅记本地判题通过，不写成平台得分；本轮 `awarded` 不适用、`platform_confirmed=false`。
4. **哈希核验的盲点**：CISCN-Agent 审计称附件 16/16 哈希匹配，但抽查发现部分文件是 Git 符号链接文本占位；**字节哈希一致不等于附件语义可用**。以后检查材料必须同时验证文件类型、大小、内容/解析可读性与链接目标存在。

## 未完成/不能声称

- 只测了 3 道公开题，其余 9 道未测；
- 本轮只有一个优化组、没有基线 A/B；且公开历史题可能出现在模型训练语料中，不能证明未见题推理提升；
- 未提交任何赛事平台，因此没有 `platform_confirmed` 得分；
- 结果只证明证据分级、缺测记录和评分端隔离能运行，不证明整体比赛能力提升。

## 可复用证据

- 隔离临时目录：`%TEMP%\gwcc_ductf_selftest\20261226\`（含题面、复制附件与子智能体脚本）；
- `wackyrecipe/solve_wackyrecipe.py`：仅标准库的确定性求解脚本；
- `my-array-generator/verify_missing.py`：缺失材料校验脚本（预期报告 MISSING）；
- 原仓库未修改，保持只读。
