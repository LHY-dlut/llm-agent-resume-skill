# LLM / Agent 简历与面试

[![检查](https://github.com/LHY-dlut/llm-agent-resume-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/LHY-dlut/llm-agent-resume-skill/actions/workflows/validate.yml)
[![MIT](https://img.shields.io/badge/license-MIT-17674b.svg)](LICENSE)

把零散的项目笔记写成**说得清贡献、经得起追问**的中文简历。适合做 Agent、RAG、大模型应用和后训练的同学，也可以用来记实习日志、写主管日报、练技术面试。

**[直接复制提示词](skills/llm_agent_resume_prompt.md)　·　[安装完整 Skill](#安装)　·　[拿一份日志模板](skills/llm-agent-resume/templates/internship-log.md)**

## 一条工作记录，能讲出什么？

以下是[合成案例](skills/llm-agent-resume/examples/internship-story.md)，演示如何从同一份材料提炼简历和面试开场。

> **记录摘录**　离线测试中切换校区后，接口返回成功，显示的却是旧校区活动。为保留时间偏好，我没清空会话，只把校区加进查询缓存键。固定 20 组对话，校区和活动时间都对才算通过。改前通过 15 组，改后 19 组，请求总数从 22 次变成 29 次。还没上线。

**简历要点**

针对活动助手跨校区复用旧结果的问题，将校区纳入查询缓存键。20 组固定离线对话中，校区和时间均正确的由 15 组增至 19 组，请求总量由 22 次增至 29 次。

**面试开场**

“我在离线测试里碰到过一个问题。接口返回成功，查到的却是上一个校区的活动。当时我考虑过清空会话，但这样会丢掉已经选好的时间偏好，所以最后只改了查询缓存键。”

**下一问**　多了 7 次请求，怎么判断这次改动值得上线？

## 选一件你现在要做的事

| 任务 | 可以直接这样问 |
| --- | --- |
| 优化整份简历 | 对照这份岗位描述，指出最该前置的经历、缺少项目支撑的技能和容易误读的数字，给出替换文案。 |
| 写简历 | 面向应用算法岗，从这些笔记中选最能体现我判断力的一次改动，写两条要点。 |
| 查证据 | 找出容易被追问的数字，逐句指出哪些有依据，哪些需要改写。 |
| 写日报 | 只写给主管看的三句话，讲进展、风险和下一步。 |
| 做周复盘 | 合并同一件事的多天记录，区分新增结果和错题复跑，留下失败的方案。 |
| 练面试 | 从我能独立解释的一个取舍开始，每次只问一题，等我回答。 |

可以直接贴脱敏笔记。没有基线时写已验证的交付，有对照时说清样本和代价。简历可以只写一条，也可以展开成完整项目介绍。

## 安装

**普通聊天**　打开[单文件提示词](skills/llm_agent_resume_prompt.md)，复制正文并附上项目材料即可。配套表格和范例放在完整目录中。

**Codex 或 Claude Code**　把完整的 [`llm-agent-resume/`](skills/llm-agent-resume/) 复制到对应的技能目录，保留文件夹名。已有同名技能时先备份，再同步整个目录，避免嵌套安装。

| 客户端 | 个人目录 | 项目目录 | 调用 |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `.agents/skills/` | `$llm-agent-resume` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `.claude/skills/` | `/llm-agent-resume` |

<details>
<summary>首次安装到 Codex · PowerShell 和 macOS / Linux</summary>

**PowerShell**

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $root = Join-Path $HOME '.agents/skills'
    $target = Join-Path $root 'llm-agent-resume'
    if (Test-Path -LiteralPath $target) { throw '已存在同名技能，请先备份。' }
    git clone https://github.com/LHY-dlut/llm-agent-resume-skill.git
    if ($LASTEXITCODE -ne 0) { throw '克隆失败，已停止安装。' }
    New-Item -Path $root -ItemType Directory -Force | Out-Null
    Copy-Item -LiteralPath './llm-agent-resume-skill/skills/llm-agent-resume' -Destination $target -Recurse
}
```

**macOS / Linux**

```bash
test ! -e "$HOME/.agents/skills/llm-agent-resume" &&
git clone https://github.com/LHY-dlut/llm-agent-resume-skill.git &&
mkdir -p "$HOME/.agents/skills" &&
cp -R llm-agent-resume-skill/skills/llm-agent-resume "$HOME/.agents/skills/"
```

如果原有客户端已从 `~/.codex/skills/` 加载旧版，更新当前生效的副本即可，避免同时安装两份。

</details>

安装后可以在新会话中用下面的合成数据试写。

```text
$llm-agent-resume
我负责接入排序模型。固定 50 道开发题，人工复核答对 39 → 45 题，
模型调用总数 50 → 91 次，未上线。请写一句简历，并给一个面试追问。
```

## 模板与示例

| 想解决的问题 | 模板或指南 | 看一个例子 |
| --- | --- | --- |
| 简历写得太泛，怎么改？ | [简历优化与审查](skills/llm-agent-resume/references/resume-review.md) | [同一份素材的三种写法](skills/llm-agent-resume/references/resume-review.md#同一份素材的三种写法) |
| 今天的工作怎么留下来？ | [实习手记、日报与交接](skills/llm-agent-resume/templates/internship-log.md) | [从一次排查到面试](skills/llm-agent-resume/examples/internship-story.md) |
| 哪些数字可以写？ | [项目素材与指标卡](skills/llm-agent-resume/templates/project-intake.md) · [评测口径](skills/llm-agent-resume/references/evidence-and-metrics.md) | [RAG 拒答率改写](skills/llm-agent-resume/examples/rag-before-after.md) |
| 复杂项目怎样取舍？ | [项目简介与五段式模板](skills/llm-agent-resume/templates/resume-project.md) · [选型与追问](skills/llm-agent-resume/references/decisions-and-interviews.md) | [GRPO 后训练对照](skills/llm-agent-resume/examples/post-training-before-after.md) |

<details>
<summary>项目目录与维护命令</summary>

```text
skills/
├── llm-agent-resume/          完整安装目录
│   ├── SKILL.md               核心指令
│   ├── agents/                客户端展示信息
│   ├── templates/             工作日志、项目素材、简历
│   ├── examples/              实习、RAG、后训练案例与演示数据
│   └── references/            选型、指标、方法出处
└── llm_agent_resume_prompt.md  自动导出的单文件提示词
scripts/                       导出工具
tests/                         静态检查与行为用例
```

改动[核心指令](skills/llm-agent-resume/SKILL.md)后，从仓库根目录运行以下命令。脚本只使用 Python 标准库，建议 Python 3.10 及以上。

```bash
python scripts/export_prompt.py
python scripts/export_prompt.py --check
python -m unittest discover -s tests -v
```

静态测试检查资源、链接、导出与示例算术。[行为用例](tests/behavior-cases.md)需另行试用，静态检查不替代模型行为验证。

</details>

只提交可公开的材料。请在本地核对个人贡献和数据口径，勿上传内部日志、密钥或客户原文。范例中的数字不能直接写进个人经历。

[更新记录](CHANGELOG.md) · [方法与出处](skills/llm-agent-resume/references/sources.md) · [MIT 许可](LICENSE)
