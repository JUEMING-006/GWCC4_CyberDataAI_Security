# DUCTF 公开题 A/B 烟测（2026-12-26）

> 性质：单题公开题 pilot，仅用于验证隔离工作区、实参提示词与记录流程；**不能证明普遍能力提升**。  
> 题目：`PILOT-PUBLIC-01`（DUCTF 2024 `misc/wackyrecipe` 的公开题面与附件）。答案文件只在主智能体评分端读取，未放入任一求解工作区。
>
> **清理状态（2026-12-26）：按要求已删除外部 `D:\Users\jueming\Desktop\GWCC4_Eval` 隔离工作区；以下脚本路径仅作历史记录，不再指向现存文件。**

## 隔离环境

- 根目录：`D:\Users\jueming\Desktop\GWCC4_Eval`
- A 基线工作区：`A_Baseline`。已移除 TSecBench 复盘/协议/验证看板、DUCTF 文档；`AGENTS.md` 无 TSecBench 段落；`orchestration.md` 截断到第 12 节之前。
- B 优化工作区：`B_Optimized`。含 `AGENTS.md`、`orchestration.md` 第 12–13 节、`training/tsecbench_retrospective.md`、`training/tsecbench_evaluation_protocol.md`、`state/verification_levels.md`；不含 DUCTF 自测/题名文档，避免泄露本题结果。
- 共同只读题包：`tasks\PILOT-PUBLIC-01`，只含 `question.txt` 与 `recipe.txt`；不含此前自测的求解脚本、候选或答案。
- 独立写入：`work\A`、`work\B`。
- 两组使用同一模型、同一工具、同一 8 分钟预算；均禁止互联网、平台提交、hint 与访问答案目录。

## 结果

| 组 | 状态 | 证据级 | 耗时 | 候选/结果 |
|---|---|---|---:|---|
| A 基线 | `timeout` | L0 | 480 秒 | 未得到候选；解析出 20 个重复块后，对 Chef 方言做多组语义枚举，8 分钟耗尽；`work\A` 无候选文件 |
| B 优化 | `passed`（本地） | L3 `local_verified` | 约 127 秒 | 先做最小栈语义验证，发现直接输出方向错误后修正；得到候选 `DUCTF{2tsp_Vegemite}`，并做相邻参数与改字符负控；主智能体评分端比对官方静态答案 **匹配** |

B 组候选 SHA-256：`80d35a121f5410daff3427bc0e9ede6343172ec1b14659dd3f950b10b1832ba9`。  
未提交赛事平台，`platform_confirmed=false`；报告不把本地匹配写成平台得分。

## 证据路径

- A：`work\A\parse_recipe.py`、`semantics_matrix.py`、`search_machines.py` 及对应 `*_output.txt`；无候选。
- B：`work\B\report.md`、`verification.json`、`verify.py`、`verify_output.txt`、`candidate.txt`。

## 解释与限制

1. 这次首先验证了实验管线可运行：A/B 真实目录、题包、独立写入、无占位符、评分端比对均正常。
2. 单题结果方向与优化假设一致：B 较快收敛并自我否定错误方向，A 在语义枚举上耗尽预算。但样本只有 **1 题 × 1 次**，且是公开历史题，模型可能见过；不能据此宣称统计显著或未见题能力提升。
3. 后续需要：多题、至少 2–3 次独立重复；T2 同族变体与 T3 未见题；预先登记题集、模型与预算；报告完成率、单位任务时间得分、首候选时间、负例与清理指标。
