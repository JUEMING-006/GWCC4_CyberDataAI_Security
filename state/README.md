# 实时作战状态

比赛日由总指挥/合规记录官共同维护；只追加时间线，不覆盖历史。

- `open_questions.md`：赛前必须向官方/学校确认的未知项。
- `task_queue.md`：题目/子任务认领、状态、时间盒、交接。
- `flag_ledger.csv`：所有提交及结果，含提交时间与证据。
- `scoreboard.md`：当前总分、各方向进度、剩余时间。
- `timeline.md`：关键事件流水（开赛、提交、异常、电话监督、材料交付）。
- `agent_registry.md`：本场智能体/真人角色与当前任务。
- `commander_state.md`：总指挥轮次状态模板（时钟/活跃任务与 Owner、Recorded 待提交、Parked、Intel 摘要、Queue、风险、下一轮最多两动作）；上下文压缩或换人后的交接入口，可按轮重写。
- `intel_log.md`：跨题可迁移情报日志模板（时间、来源题、事实/技巧、适用题、证据、验证状态、接收 Owner）；只追加，不覆盖历史。
- `verification_levels.md`：候选/证据等级看板模板（L0 缺测/超时 → L1 工具命中 → L2 候选绑定 → L3 独立判题 → L4 平台回执）；不记录 Flag 明文，用于与 `flag_ledger.csv` 对账。

> 当前为模板状态，比赛日直接填写对应文件；时间线只追加，`commander_state.md` 可按轮整体重写，其余记录改状态时保留时间戳。不要把真实口令、Token、Cookie 写入本目录。
>
> 正式比赛开始前确认：`flag_ledger.csv` 仅有表头；`task_queue.md`、`scoreboard.md`、`timeline.md`、`commander_state.md` 不含训练记录；`logs/tsecbench/` 和训练旧 Flag 不进入正式赛证据链或提交物。
