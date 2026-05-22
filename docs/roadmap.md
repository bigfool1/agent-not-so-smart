# 学习路线图

## 阶段 1：ReAct 模式

### 目标
跑通最基本的 agent loop：LLM 思考 → 选工具 → 执行工具 → 拿到结果 → 再思考 → 最终回答。

### 核心模块

```
app/
  llm.py     -- 封装 LLM 调用，返回 message（text 或 tool_call）
  tools.py   -- 工具注册表：tool name → (schema, handler)
  agent.py   -- run(system_prompt, user_input) → 跑 loop 直到 finish
```

### Loop 流程

```
1. messages = [system_prompt, user_input]
2. response = llm.chat(messages, tools)
3. 如果 response 是文本 → 返回给用户，结束
4. 如果 response 是 tool_call：
   a. 查找工具 handler
   b. 执行 handler(tool_args) → tool_result
   c. messages.append(response, tool_result)
   d. 回到步骤 2
```

### 第一批工具

- `calculator(expression: str) -> float` — 安全的数学表达式求值
- `get_current_time() -> str` — 获取当前时间

工具选择原则：输入输出简单、无副作用、能展示不同参数形态。

### 关键设计问题

1. **安全退出**：loop 必须设最大轮次（如 max_turns=10），防止无限循环
2. **tool_call 解析**：LLM 返回的 tool_calls 是列表，需要处理空列表/多项的情况
3. **错误处理**：工具执行异常时，把 error 作为 tool_result 返回给 LLM，让它自行修正

---

## 阶段 2：多工具注册

### 目标
扩展到 4-5 个工具，建立规范的 tool schema 定义和注册机制，支持并行调用。

### 新增工具

- `web_search(query: str) -> str` — HTTP 请求模拟搜索
- `read_file(path: str) -> str` — 读本地文件
- `write_file(path: str, content: str) -> str` — 写本地文件

### 关键设计问题

1. **Tool Schema 规范**：统一用 pydantic BaseModel → JSON Schema 的路径
2. **并行调用**：LLM 可能一次返回多个 tool_calls，考虑并行执行
3. **工具沙箱**：文件操作限制在项目目录内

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
