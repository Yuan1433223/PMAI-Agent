# 本地 Agent Skill 接入

`pmai-research` 是一个 [Agent Skills](https://agentskills.io/specification) 格式的 Skill。客户端读取 `SKILL.md`，并用本机终端执行同目录下的 Python 脚本。所有客户端共用 PMAI 的 CLI 和本地 SQLite 清单。

## 用本地客户端打开 PMAI 项目

在项目根目录准备 Python 3.11 或更新版本。Windows PowerShell 使用下面的命令，macOS 和 Linux 将第二行换成 `./.venv/bin/python -m pip install .`。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
```

在客户端打开包含 `pyproject.toml` 的 PMAI 项目目录。客户端会按下表读取相应的项目级 Skill 目录。

| 本地客户端 | 项目级目录 | 接入说明 |
| --- | --- | --- |
| Codex | `.agents/skills/` | 直接使用，输入 `$pmai-research`。[官方文档](https://developers.openai.com/codex/skills) |
| Claude Code | `.claude/skills/` | 按下文复制，输入 `/pmai-research`。[官方文档](https://code.claude.com/docs/en/skills) |
| Cursor | `.agents/skills/` | 直接使用，在 Agent 对话中选择 `pmai-research`。[官方文档](https://cursor.com/docs/skills) |
| GitHub Copilot | `.agents/skills/` | 使用支持 Agent Skills 的本地 VS Code Agent 或 Copilot CLI。[官方文档](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) |
| Gemini CLI | `.agents/skills/` | 直接使用，可通过 `/skills list` 核对发现结果。[官方文档](https://geminicli.com/docs/cli/skills/) |
| OpenCode | `.agents/skills/` | 直接使用，在对话中指定 `pmai-research`。[官方文档](https://opencode.ai/docs/skills/) |
| Qwen Code | `.agents/skills/` | 直接使用，输入 `/pmai-research`。[官方文档](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) |
| Google Antigravity | `.agents/skills/` | 直接使用，输入 `/pmai-research`。[官方文档](https://antigravity.google/docs/skills) |
| OpenClaw | `.agents/skills/` | 选择 PMAI 项目作为执行工作区，使用能读取项目和运行 Python 的本地执行环境。[官方文档](https://docs.openclaw.ai/tools/skills) |

Claude Code 从项目根目录复制完整 Skill 文件夹即可。若目标已有自行编辑的版本，先比较差异。

```powershell
New-Item -ItemType Directory -Force .claude/skills | Out-Null
Copy-Item -LiteralPath .agents/skills/pmai-research -Destination .claude/skills -Recurse
```

```sh
mkdir -p .claude/skills
cp -R .agents/skills/pmai-research .claude/skills/
```

## 试用

先在 Agent 对话中输入下面的请求。

> 使用 pmai-research 在独立数据库中试跑离线演示，列出一条岗位原文的证据。

演示使用合成数据，无需模型 Key。也可以在项目终端验证实际脚本入口。

```powershell
.\.venv\Scripts\python.exe .agents/skills/pmai-research/scripts/run.py -- --db data/skill-demo.sqlite3 demo
```

真实调查时，在项目根目录按 `.env.example` 配置自己的 `DEEPSEEK_API_KEY`。默认数据库为 `data/app.sqlite3`。Agent 会调用本机脚本，公开网页研究仍需要联网。模型请求和网页搜索由 PMAI 的本机配置决定。示例请求如下。

> 使用 pmai-research 找深圳做工业视觉质检的企业，给出出处和招聘软件可以用的搜索词，再核查其中有公开岗位的企业。

## 在其他工作区调用

将完整的 `pmai-research` 目录复制到客户端支持的 Skill 位置，在对话中给出 PMAI 项目绝对路径。在主仓库或独立包里运行下面的命令时，将脚本路径换成实际发现的 Skill 脚本绝对路径。

```text
python "<Skill 绝对路径>/scripts/run.py" --project "<PMAI 项目绝对路径>" -- shortlist --view inbox
```

`--` 后的参数由 PMAI 原样接收。传 `--db` 时放在 PMAI 子命令前。相对数据库路径基于 PMAI 项目根目录。客户端及其终端沙箱需要能读取项目并写入选用的数据库。
