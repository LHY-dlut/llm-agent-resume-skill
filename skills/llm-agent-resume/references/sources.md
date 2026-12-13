# 参考资料

这些来源用于核实术语、理解方法和查找安装说明。具体项目做过什么，仍要回到项目材料。

## 安装与维护

- **S1**　[Agent Skills 目录规范](https://agentskills.io/specification) 说明入口文件、元数据和配套资源。
- **S2**　[Codex Skills](https://developers.openai.com/codex/skills/) 说明用户级与项目级目录以及显式调用。
- **S3**　[Claude Code Skills](https://code.claude.com/docs/en/skills) 说明个人与项目安装位置及斜杠命令。
- GitHub Actions 使用 [checkout](https://github.com/actions/checkout) 和 [setup-python](https://github.com/actions/setup-python)。自动检查限于目录、导出、示例数据与测试约定。

## 工程与评测

- **S4**　[WHATWG EventSource](https://html.spec.whatwg.org/multipage/server-sent-events.html) 定义重连、事件 ID 和 Last-Event-ID。业务计算恢复需要另外举证。
- **S5**　[LangGraph 持久化](https://docs.langchain.com/oss/python/langgraph/persistence) 解释检查点与状态保存。具体能否跨进程恢复取决于实际配置与验证。
- **S6**　[DAPO 论文 v1](https://arxiv.org/html/2503.14476v1) 说明裁剪、动态采样、词元级损失和超长奖励处理。区分监控 KL 与在损失中加入惩罚。
- **S7**　[HumanEval 实现](https://github.com/openai/human-eval/blob/master/human_eval/evaluation.py) 与[论文](https://arxiv.org/abs/2107.03374) 给出 pass@k 的估计方法。迁移到数学任务时需要说明等价性验证。
- **S8**　[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) 讨论工作流与自主智能体的设计取舍。

## 工作记录与表达

- [Julia Evans 的成果记录方法](https://jvns.ca/blog/brag-documents/) 提醒记录容易遗漏的协作与影响。[GitLab 异步进展模板](https://handbook.gitlab.com/handbook/engineering/devops/verify/ci-platform/) 关注进展、阻塞与后续行动。
- [AWS 架构决策记录](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html) 记录背景、决策及后果。[Google SRE 复盘示例](https://sre.google/sre-book/example-postmortem/) 展示如何区分影响、原因与改进行动。
- [DOVideo-AI 项目](https://github.com/Xiaoc7r/DOVideo-AI) 提供了围绕长任务、证据检查和故障恢复讨论设计选择的案例。这里只借鉴提问方法，不审定其实现或求职结果。

RAG 范例中的 46 题和两组拒答率源自未经独立复核的草稿。实习手记、后训练和手册中的假设数据用于展示写法。仓库不分发原始简历、公司材料或第三方文档，第三方内容遵循原许可。
