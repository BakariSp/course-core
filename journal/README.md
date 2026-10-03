# 个人记录

我自己的时间、效率和回顾。和课程证据（`data/study.db`）分开：这里记的是"我这个人怎么工作"，不是"某个知识点掌握了没有"。

| 文件 | 是什么 |
|---|---|
| `measure.py` | 从已有痕迹粗算时间（学习证据、对话记录、Pi 运行、git log），只读。用法见文件开头 |
| `phases.yaml` | 每个项目的阶段时间窗和交付。做完一个阶段就补一段，`measure.py phases` 会算进去 |
| `YYYY-MM-DD-retro.md` | 每次回顾：做了什么、花了多久、时效、下次怎么排 |

```
python journal/measure.py daily
python journal/measure.py half 2026-09-30 4
python journal/measure.py phases finish_turn
```

对话按主题归类写在 `measure.py` 的 `CHAT_TOPIC`；新开的重构对话要加进去，否则会算成「学习系统」。
