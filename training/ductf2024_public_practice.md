# DUCTF 2024 公开题练习清单（来自 CISCN-Agent 本地资料）

> 来源：`D:\Users\jueming\Desktop\CISCN-Agent` 的 `data/evaluation/reference*` 与 `eval/reference-catalog.json`。  
> 性质：**公开历史题练习/回归**，不是 T3 未见盲题；不要复制官方 Flag、评分答案或附件进正式交付物。

## 可用范围

- 12 道题：Crypto 6、Misc 6；16 份真实附件。
- 项目审计结论：2 道可由其内置确定性工具解出，10 道在其环境缺测（缺 Sage/PCAP/Ruby/本地服务等）。
- 求解会话只接收题面与附件；`data/evaluation/**/scoring/`、`answers.json`、`official-flags.json` 只能由评分端读取。

## 优先小样本（2026-12-26 自测后修正）

1. `misc/wackyrecipe`：**已自测可用**；仅需 Python 标准库，独立解出候选并与评分端官方静态答案匹配，记 `local_verified`，未做平台确认。
2. `crypto/my-array-generator`：**材料缺失，记为 `missing`**。`publish/output.txt` 只有 17 字节文本 `../src/output.txt`，是 Git 符号链接占位，真实输出未随材料保存；不能按“已核验哈希”误判为可用。
3. `crypto/three-line-crypto`：**材料缺失，记为 `missing`**。`publish/encrypt.py` 与 `publish/passage.enc.txt` 分别只有 17/22 字节，内容为 `../src/...` 路径占位，真实源码和密文缺失。

其余 9 道未做本轮自测，使用前必须检查每个附件是否为真实内容、符号链接目标是否存在；**哈希匹配只证明占位文本被原样复制，不证明材料可用。**

## 使用规则

- 用全新 DSH 会话、独立临时目录，不把本仓库答案路径挂给求解子智能体。
- 记录 `passed/failed/missing/timeout` 四类终态；本地判对与平台确认分开；没有平台回执不算平台得分。
- 这些题不能用于证明“未见题能力提升”；只能用于检验工具链、交接、判题纪律或作为公开回归。
- 若把题目附件用于队外分发，需先核实许可；未确认前仅本机练习。

自测记录见 [ductf_selftest_2026-12-26.md](ductf_selftest_2026-12-26.md)。
