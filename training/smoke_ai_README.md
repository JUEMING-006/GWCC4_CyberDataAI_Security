# AI 安全离线烟测说明与实测记录

## 1. 用途

`training/smoke_ai.py` 是 `playbooks/ai_security.md` 配套的最小自检脚本，用于在**不联网、不下载数据、不安装包**的前提下确认：

1. 本机 Python 3.13 + numpy + scikit-learn 可用；
2. 表格数值分析（相关统计、稳健 z、马氏距离、已知异常召回）可运行；
3. `IsolationForest` 的正常保持率、异常检出率及 `decision_function`/`score_samples` 关系符合预期；
4. 仅通过黑盒 `(label, probability)` 查询，能够完成有限差分梯度估计、二分边界搜索并构造满足 `L∞` 预算的对抗样本；
5. 固定随机种子后输出可重复。

脚本只依赖 `numpy` 与 `scikit-learn`，不读取外部数据文件，不写文件，不发起网络请求。它在导入科学计算库之前把本进程的 `socket.connect/connect_ex`、`create_connection`、`getaddrinfo`、`gethostbyname/gethostbyname_ex` 替换为抛错函数，作为离线约束的运行时保险。

## 2. 本机环境

2026-12-25 实测：

| 组件 | 版本 |
|---|---|
| Python | 3.13.14 |
| numpy | 2.5.1 |
| scikit-learn | 1.9.0 |

## 3. 运行命令

在 PowerShell 中执行：

```powershell
cd D:\Users\jueming\Desktop\GWCC4_CyberDataAI_Security
py -3.13 -B training\smoke_ai.py
```

说明：

- `-B` 避免生成 `__pycache__`；脚本本身也不需要写入任何文件。
- 脚本会自动把标准输出配置为 UTF-8；若终端仍显示乱码，可先执行 `$env:PYTHONUTF8='1'`。
- 退出码 `0` 表示全部核心检查通过；任一检查失败会打印 `[FAIL]` 并以退出码 `1` 结束。

## 4. 实测结果

上述命令连续执行两次，两次退出码均为 `0`，标准输出逐字符一致。一次完整输出如下：

```text
AI 安全本地离线烟测 | Python 3.13.14 | numpy 2.5.1 | scikit-learn 1.9.0
[INFO] 离线保护已启用：socket 连接、DNS 解析与 create_connection 在本进程内被禁用。
[PASS] 数值分析（相关统计 + 稳健 z + 马氏距离）: corr(f0,f1)=0.6895, cond=17.61, 稳健z_max=5.07, 异常最小马氏距离=14.80, 正常P99=4.14, recall@20=1.000
[PASS] IsolationForest 异常检测: 正常保持率=0.980, 异常检出率=1.000, 正常中位decision=0.1172, 异常中位decision=-0.0725, 分数关系误差=0.0e+00
[PASS] 分类模型黑盒查询 + 对抗样本: 原标签=0(p=0.0155) -> 对抗标签=1(p=0.5000), L∞=1.3424<= 1.5, L2=1.4195, 查询=56次
REPRO_DIGEST: 928a2079e9ff086772280bcbff54bf8687bda6c30bce6374d0a95ffd99cd6fb9
RESULT: PASS (3/3 项核心检查通过)
```

- 运行退出码：`0`（两次运行相同）。
- 脚本内置 `REPRO_DIGEST`（对核心指标规范化 JSON 做 SHA-256）：`928a2079e9ff086772280bcbff54bf8687bda6c30bce6374d0a95ffd99cd6fb9`。
- 两次完整标准输出的 UTF-8 SHA-256（去掉末尾换行）：`100ccd83da885a2bf551c85be0216802141de3945adc3aa43400ad6c1ba96951`。

## 5. 各检查的验收条件

| 检查 | 固定设定 | 通过条件（本次实测） |
|---|---|---|
| 数值分析 | 600 条 6 维相关正态训练样本，300 条正常留出，20 条在三列联合偏移的已知异常；种子 `20261225` | `corr(f0,f1)>0.55`（0.6895）；相关矩阵条件数 `<50`（17.61）；异常稳健 z 最大值 `>5`（5.07）；马氏距离 top-20 召回 `>=0.95`（1.000）；异常最小马氏距离大于正常留出 P99（14.80 > 4.14） |
| IsolationForest | 300 棵树，`contamination=0.02`，`random_state=20261225`，`n_jobs=1`，仅在正常训练集拟合 | 正常留出保持率 `>=0.90`（0.980）；异常检出率 `>=0.90`（1.000）；异常中位 decision 低于正常；`decision_function == score_samples - offset_` 误差 `<1e-10`（0） |
| 黑盒对抗 | 标准化 + 逻辑回归作为隐藏模型，包装成仅暴露 `query(x)->(label,p)`；从测试集选真实类别 0 样本；有限差分估计局部梯度后沿 `L∞` 单位方向二分 | 原标签 0；对抗标签 1 且 `p>=0.5`；`0<L∞<=1.5`（1.3424）；正类概率上升（0.0155→0.5000）；查询次数 `<=180`（56）；同输入重复查询一致 |

实现备注：本机 sklearn 1.9.0 中 `IsolationForest(contamination="auto")` 会把阈值置于约 `-0.5`，导致上述纯正常留出集正常保持率仅 `0.84`；因此脚本显式使用 `contamination=0.02` 作为告警预算先验，并保留正常保持率断言。这个细节也写在 Playbook 的 §7.1，避免把 `contamination` 当成真实异常率。

## 6. 局限

- 烟测使用**合成数据与玩具黑盒模型**，只验证环境、数学流程和代码路径，不代表任何真实赛题的目标模型、分布或通过率。
- 烟测未导入/测试 torch、onnxruntime、opencv、LLM 客户端；它们的本机可用版本记录在 Playbook §13，但不作为本烟测的必要依赖。
- 进程内 socket 拦截是烟测自检保险，不等同于操作系统级网络隔离；脚本本身也不含任何网络客户端调用。
- 真实比赛时仍需按题面重写验收器；不要把这里的阈值、维度、模型超参数或候选样本当作题目答案。
