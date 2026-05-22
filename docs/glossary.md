# Agent 开发术语表

## 核心概念

| 术语 | 说明 |
|------|------|
| **Agent Loop** | agent 的主循环：发消息给 LLM → 解析响应 → 执行工具 → 反馈结果 → 重复，直到 LLM 产出最终文本回复 |
| **Tool Calling** | LLM 不直接回答，而是返回一个结构化请求（tool name + args），由外部代码执行后把结果传回 |
| **ReAct** | Reasoning + Acting：LLM 交替进行推理和行动，每一步先思考再决定调用哪个工具 |
| **Tool Schema** | 工具的参数定义（JSON Schema 格式），告诉 LLM 这个工具叫什么、做什么、接受什么参数 |
| **System Prompt** | 给 LLM 的"角色设定"，定义 agent 的行为边界、可用工具、回答风格 |
| **Token Budget** | context window 的上限，超过后需要压缩或截断历史消息 |
| **Human-in-the-loop** | 在 agent loop 中插入人工决策点，如确认危险操作或回答 agent 无法判断的问题 |

## 消息角色

| 角色 | 说明 |
|------|------|
| `system` | 系统级指令，定义 agent 行为 |
| `user` | 用户输入 |
| `assistant` | LLM 的回复（文本或 tool_call） |
| `tool` | 工具执行结果，关联到某个 tool_call_id |

## 工具类型

| 类型 | 示例 | 特点 |
|------|------|------|
| 无副作用查询 | 计算器、时间查询 | 安全，可随意重试 |
| 外部 I/O | HTTP 请求、文件读写 | 有副作用，可能需要审批 |
| 人机交互 | ask_user | 阻塞 loop，等待输入 |
| Agent 委派 | delegate | 启动子 agent loop |
