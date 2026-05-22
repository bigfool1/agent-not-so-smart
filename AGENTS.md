# agent-loop-dev

学习 agent 开发：从零构建 tool calling + agent loop，不依赖 langchain/langgraph。

## 技术栈

- Python 3.10 + uv
- openai SDK（LLM API 调用）
- pydantic（tool schema 定义与校验）
- pytest + ruff + pyright

## 学习路线

| 阶段 | 主题 | 关键概念 | 状态 |
|------|------|----------|------|
| 1 | ReAct 模式 | Thought-Action-Observation loop | 待开始 |
| 2 | 多工具注册 | tool schema 设计、tool registry、结果处理 | 规划中 |
| 3 | 上下文管理 | 压缩/摘要、token 预算控制 | 规划中 |
| 4 | 多 Agent 委派 | delegate 工具、子 agent 生命周期 | 规划中 |
| 5 | Human-in-the-loop | 阻塞点、审批流、用户确认 | 规划中 |

详见 [docs/roadmap.md](docs/roadmap.md)。

## 项目结构

```
app/
  agent.py      -- Agent loop 核心
  tools.py      -- Tool 定义与注册
  llm.py        -- LLM 调用封装
tests/
  test_agent.py
docs/
  roadmap.md    -- 学习路线详解
  adr/          -- 架构决策记录
```

## 核心决策

- **从 ReAct 起步**：最经典的 agent 模式，足够简单又能展示 loop 的完整骨架
- **零框架依赖**：不引入 langchain/langgraph，每个概念都自己实现，理解本质
- **渐进式加功能**：每个阶段在前一阶段基础上叠加，不做超前设计

## 协作模式

- **人工写实现代码**（app/ 下的所有模块），体现学习过程
- **Claude 写测试 + 验收**（tests/ 下的测试用例），验证行为正确
- 每个阶段先达成共识：这步要做什么、输入/输出是什么、怎么算完成
- 实现 → Claude 写测试 → 跑测试 → 通过 = 该阶段完成

## 开发约定

- 先实现最小可用版本，跑通再扩展
- 不做提前抽象，跟着需求生长
- 代码注释用中文，只注释 WHY
- Commits 不写 Co-Authored-By
