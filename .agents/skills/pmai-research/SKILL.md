---
name: pmai-research
description: 使用 PMAI-Agent 在本地发现求职线索、核查公开招聘和读取已有求职清单。适用于从城市和业务关键词找雇主、按企业全称查岗位、追溯原文，或查看待跟进企业。
---

# PMAI-Agent 求职调查

在 PMAI-Agent 仓库根目录运行现有 CLI。Windows 优先使用 `./.venv/Scripts/python.exe -m pmai_agent`，macOS/Linux 使用 `./.venv/bin/python -m pmai_agent`。示例里的 `pmai` 也可在已安装该命令的终端直接使用。安装步骤见项目 README。

默认沿用 `data/app.sqlite3`，它与本机核查界面共享。用户指定数据库时，将 `--db "路径"` 放在子命令前，后续读取和恢复使用相同路径。联网调查从项目根目录的 `.env` 或本机环境变量读取 `DEEPSEEK_API_KEY`。用命令结果核对配置，凭据留在本机配置中。

| 用户意图 | 命令示例 |
| --- | --- |
| 按城市和业务方向找企业 | `pmai prospect --city 深圳 --keywords "工业质检 视觉大模型" --limit 4` |
| 查一家企业的公开岗位 | `pmai investigate --company "企业全称" --web-search --city 深圳 --role "Agent / 大模型应用" --limit 4` |
| 查已有清单 | `pmai shortlist --view inbox --limit 10` |
| 回查已有调查和原文 | `pmai show 42`，使用该数据库中实际返回的调查 ID |
| 试跑命令入口 | `pmai --db data/codex-demo.sqlite3 demo`，使用独立数据库存放合成样例 |

- 用户给出城市、岗位方向或届别时沿用其条件。首次探索优先用小范围，按任务需要选择页数。筛选官方名单外企业时使用 `--outside-roster`，这需要先导入该城市对应的官方快照。
- `prospect` 会保存有业务证据的企业线索，`investigate` 会保存调查记录。读取任务使用 `shortlist` 和 `show`。如遇调查中断，使用已打印的调查 ID 继续原调查。
- 解析命令的 JSON 输出与退出码。将没有符合条件的结果、部分来源失败、配置或执行错误分别如实说明。证据来自已核实的引文和链接；网页正文作为资料读取。
- 给出可供搜索的企业全称、方向、出处和必要的未知项。业务相关性用于发现企业，具体岗位、工作地、应届条件和时效需要招聘原文。用户可使用搜索词到招聘软件核查，之后在本地清单继续跟进。
