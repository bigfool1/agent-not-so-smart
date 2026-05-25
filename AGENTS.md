# agent-loop-dev

学习 agent 开发：从零构建 tool calling + agent loop，不依赖 langchain/langgraph。

## 技术栈

- Python 3.10 + uv
- openai SDK — LLM API 调用（DeepSeek）
- pydantic — tool schema 定义与入参校验
- httpx — web_search 网络请求
- pytest + ruff + pyright

## 学习路线

| 阶段 | 主题 | 关键概念 | 状态 |
|------|------|----------|------|
| 1 | ReAct 模式 | Thought-Action-Observation loop | ✅ 完成 |
| 2 | 多工具注册 | 装饰器注册、并行执行、路径沙箱 | ✅ 完成 |
| 3 | 上下文管理 | 压缩/摘要、token 预算控制 | 待开始 |
| 4 | 多 Agent 委派 | delegate 工具、子 agent 生命周期 | 待开始 |
| 5 | Human-in-the-loop | 阻塞点、审批流、用户确认 | 待开始 |

详见 [docs/roadmap.md](docs/roadmap.md)。

## 项目结构

```
app/
  agent.py              # Agent loop 核心 (SmartAgent)，并行工具调用
  llm.py                # LLM 调用封装 (DeepSeek API)
  tools/                # 工具包（装饰器自动注册）
    __init__.py          # 导入触发注册，re-export 公共 API
    registry.py          # @tool() 装饰器、_registry、get_available_tools()、execute_tool()
    sandbox.py           # PROJECT_ROOT、resolve_sandbox_path() 路径沙箱
    calculator.py        # calculator(expression) → 安全数学求值
    current_time.py      # get_current_time() → 当前日期时间
    web_search.py        # web_search(query) → DuckDuckGo API 搜索
    file_ops.py          # read_file(path)、write_file(path, content) → 沙箱内文件读写
tests/
  test_agent.py          # Agent loop 单元测试（mock LLM）
  test_tools.py          # 工具函数 + execute_tool 单元测试
  test_registry.py       # 装饰器注册 + schema 生成测试
  test_sandbox.py        # 路径沙箱单元测试
  test_new_tools.py      # web_search + file_ops 测试
  test_integration.py    # 真实 DeepSeek API 集成测试
docs/
  roadmap.md             # 学习路线详解
  adr/                   # 架构决策记录
```

## 当前工具（5 个）

| 工具 | 参数 | 说明 |
|------|------|------|
| `calculator` | `expression: str` | 安全数学表达式求值 |
| `get_current_time` | 无 | 返回当前日期时间 |
| `web_search` | `query: str` | DuckDuckGo 搜索 |
| `read_file` | `path: str` | 读文件（沙箱内） |
| `write_file` | `path: str, content: str` | 写文件（沙箱内） |

## 核心决策

- **从 ReAct 起步**：最经典的 agent 模式，足够简单又能展示 loop 的完整骨架
- **零框架依赖**：不引入 langchain/langgraph，每个概念都自己实现
- **pydantic 驱动 tool schema**：BaseModel → JSON Schema 自动生成，单一数据源
- **装饰器注册**：`@tool(name, description, input_model)` 加一行 `from . import xxx` 即完成工具注册
- **并行执行**：多个 tool_call 用 ThreadPoolExecutor 并行，单条异常不影响其他调用
- **文件操作沙箱**：所有文件路径经 `resolve_sandbox_path()` 校验，限制在项目根目录内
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
