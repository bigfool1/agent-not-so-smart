# 学习路线图

## 阶段 1：ReAct 模式 ✅

### 目标
跑通最基本的 agent loop：LLM 思考 → 选工具 → 执行工具 → 拿到结果 → 再思考 → 最终回答。

### 实际实现

```
app/
  llm.py     -- send_messages(messages, tools) → DeepSeek API
  tools.py   -- pydantic BaseModel → JSON Schema，TOOL_REGISTRY 手动注册
  agent.py   -- SmartAgent.run() → while loop，max_turns 保护
```

工具：`calculator(expression)`、`get_current_time()`

### Loop 流程

```
1. messages = [user_input]
2. response = llm.chat(messages, tools)
3. 如果 response 是文本 → 返回给用户，结束
4. 如果 response 是 tool_call：
   a. 查找工具 handler
   b. pydantic 校验参数 → 执行 handler
   c. messages.append(response, tool_result)
   d. 回到步骤 2
```

### 完成标准
- [x] SmartAgent 跑通 ReAct loop
- [x] max_turns 保护
- [x] 错误处理（工具异常返回给 LLM）
- [x] pydantic BaseModel → JSON Schema 自动生成
- [x] 单元测试（mock LLM）+ 集成测试（真实 API）

---

## 阶段 2：多工具注册 ✅

### 目标
装饰器驱动的工具注册、独立模块、并行执行、文件操作沙箱。

### 实际实现

```
app/tools/
  __init__.py       -- 导入触发注册，re-export
  registry.py       -- @tool() 装饰器、_registry dict
  sandbox.py        -- resolve_sandbox_path() 路径沙箱
  calculator.py     -- 迁移自阶段 1
  current_time.py   -- 迁移自阶段 1
  web_search.py     -- 新增：DuckDuckGo Instant Answer API
  file_ops.py       -- 新增：read_file、write_file（带沙箱）
```

关键设计：
- **装饰器注册**：`@tool(name, description, input_model)` 自动注册到 `_registry`，加工具只需新建模块 + `from . import xxx`
- **handler 签名统一**：所有 handler 接收 pydantic model 实例 `fn(params: InputModel) -> Any`
- **并行执行**：`SmartAgent._execute_parallel_tool_calls()` 用 `ThreadPoolExecutor`，单条异常不影响其他
- **路径沙箱**：`resolve_sandbox_path()` 拒绝 PROJECT_ROOT 外的路径（包括 `../` 遍历和绝对路径）

### 新增工具

| 工具 | 参数 | 来源 |
|------|------|------|
| `web_search` | `query: str` | DuckDuckGo API（无需 key），网络错误返回 string |
| `read_file` | `path: str` | 沙箱内读文件 |
| `write_file` | `path: str, content: str` | 沙箱内写文件，自动创建父目录 |

### 完成标准
- [x] 5 个工具全部通过装饰器注册
- [x] `get_available_tools()` 自动生成全部 schema
- [x] `execute_tool()` 自动校验 + 调度
- [x] 并行工具调用
- [x] 部分失败不阻塞其他调用
- [x] 文件操作沙箱通过测试
- [x] 49 个测试全部通过

---

## 阶段 3：上下文管理

### 目标
处理长对话导致 context window 溢出。

### 机制

- Token 计数（用 tiktoken）
- 接近阈值时触发压缩：LLM 对历史消息做摘要，替换旧消息
- 可选择「滑动窗口」或「摘要模式」两种策略

### 关键设计问题

1. 什么时候触发压缩？阈值设多少？
2. 摘要丢失细节怎么办？哪些信息需要保留（如 tool 结果中的关键数据）？

---

## 阶段 4：多 Agent 委派

### 目标
主 agent 通过 tool 把子任务委派给子 agent。

### 机制

- `delegate(agent_name: str, task: str) -> str` 工具
- 子 agent 拥有独立的 system_prompt 和工具集
- 子 agent 在自己的 loop 中运行，返回结果给主 agent

### 关键设计问题

1. 子 agent 的 context window 是否独立？
2. 子 agent 调用失败时主 agent 如何处理？
3. 避免无限嵌套委派

---

## 阶段 5：Human-in-the-loop

### 目标
agent 在关键操作前暂停，等待人工确认。

### 机制

- `ask_user(question: str) -> str` 工具
- 当 LLM 调用此工具时，loop 阻塞，等待终端输入
- 可扩展到「审批模式」：对特定工具自动触发确认

### 关键设计问题

1. 哪些操作需要确认？（写文件 → 需要，读文件 → 不需要）
2. 超时处理：用户长时间不响应怎么办？
