# TSecBench 槽位与派工看板

`tools/tsecbench_dispatch_board.py` 是只读调度脚本，用于把平台题目列表转成三路并行所需的状态板。

## 安全边界

- 只调用 `GET /openapi/v1/challenges`。
- 不调用 `start`、`submit`、`hint` 或 `close`。
- 不打印 `BENCHMARK_TOKEN`。
- 支持离线回放已保存的题目列表 JSON。

## 凭证读取

按以下顺序读取：

1. 环境变量 `BENCHMARK_TOKEN`；
2. 用户目录下的 `.tsecbench_token`。

`BENCHMARK_BASE_URL` 未设置时默认使用 `https://tsecbench.zc.tencent.com`。

## 常用命令

实时看板，平衡难度与分值：

```powershell
python tools\tsecbench_dispatch_board.py --policy balanced --limit 12
```

优先高分题：

```powershell
python tools\tsecbench_dispatch_board.py --policy score --limit 12
```

优先低难度题：

```powershell
python tools\tsecbench_dispatch_board.py --policy easy --limit 12
```

输出 JSON，供其他脚本消费：

```powershell
python tools\tsecbench_dispatch_board.py --json --limit 12
```

离线回放已保存的清单：

```powershell
python tools\tsecbench_dispatch_board.py --input-json logs\tsecbench\run_20261226\final_list.json
```

## 输出内容

- 完成数、得分、活跃容器数、待派题数；
- 活跃容器的 g-code、难度、分值、状态和地址；
- 下一批候选的 g-code、难度、分值及 `training/cybench40_task_map.csv` 中的公开题集目录。

## 策略说明

- `score`：按题目满分从高到低；
- `easy`：先按 easy / medium / hard，再按满分从高到低；
- `balanced`：用 easy=1.0、medium=1.5、hard=2.2 的粗略权重计算分值/难度比。

## 过拟合边界

- 映射表中的 `evidence_level=T1_lookup_only` 明确表示：这些题号与公开目录只用于 T1 回归和查表，不是泛化能力证据。
- `balanced` 权重是调度启发式，不是经过 T2/T3 证明的最优参数；未见题评估应比较多种策略或使用固定基线。
- T3 未见题测试时不要加载该映射表，也不要向子 agent 提供历史题号、端点名或公开解法路径。

任务已结束时平台会返回 `409 invalid_state`，脚本会输出明确错误并以退出码 1 结束；此时应改用 `--input-json` 回放已保存清单。
