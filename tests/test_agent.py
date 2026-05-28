"""Agent loop 单元测试：用 mock 替代 LLM，验证 loop 逻辑"""
from unittest.mock import MagicMock, patch
from app.agent import SmartAgent


# ── helper：构造 mock LLM response ────────

def _make_text_msg(content: str):
    """构造一个纯文本的 mock response message"""
    msg = MagicMock()
    msg.content = content
    msg.tool_calls = None
    return msg


def _make_tool_call_msg(tool_calls_specs: list[dict]):
    """
    构造一个含 tool_calls 的 mock response message。
    tool_calls_specs: [{"name": "calculator", "arguments": '{"expression":"1+2"}', "id": "call_1"}, ...]
    """
    msg = MagicMock()
    msg.content = None

    tool_calls = []
    for spec in tool_calls_specs:
        tc = MagicMock()
        tc.id = spec["id"]
        tc.function.name = spec["name"]
        tc.function.arguments = spec["arguments"]
        tool_calls.append(tc)

    msg.tool_calls = tool_calls
    msg.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [
            {"id": s["id"], "type": "function", "function": {"name": s["name"], "arguments": s["arguments"]}}
            for s in tool_calls_specs
        ],
    }
    return msg


# ── 测试：纯文本返回 ──────────────────────

def test_run_returns_text_when_no_tool_calls():
    """LLM 直接返回文本时，agent 应返回该文本"""
    agent = SmartAgent("test", tools=[])

    with patch("app.agent.send_messages") as mock_send:
        mock_send.return_value = _make_text_msg("Hello, how can I help?")
        result = agent.run("Hi")

    assert result == "Hello, how can I help?"
    assert agent.cur_turn == 1


# ── 测试：单次 calculator tool call → 文本 ──

def test_run_single_tool_call_then_text():
    """LLM 先调用 calculator，收到结果后返回文本"""
    agent = SmartAgent("test")

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "calculator", "arguments": '{"expression": "1 + 2"}', "id": "call_1"}
            ]),
            _make_text_msg("1 + 2 = 3"),
        ]

        result = agent.run("What is 1+2?")

    assert result == "1 + 2 = 3"
    tool_msgs = [m for m in agent.history if m["role"] == "tool"]
    assert len(tool_msgs) == 1
    assert tool_msgs[0]["tool_call_id"] == "call_1"
    assert "3" in tool_msgs[0]["content"]


# ── 测试：max_turns 保护 ──────────────────

def test_run_stops_at_max_turns():
    """LLM 一直返回 tool_calls 时，agent 应在 max_turns 后停止"""
    agent = SmartAgent("test")
    agent.max_turns = 3

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "calculator", "arguments": '{"expression": "%d + 1"}' % i, "id": f"call_{i}"}
            ])
            for i in range(10)
        ]

        result = agent.run("start")

    assert agent.cur_turn == agent.max_turns
    assert result is not None


# ── 测试：无参数工具 (get_current_time) ────

def test_run_tool_call_no_params():
    """LLM 调用无参数工具 get_current_time"""
    agent = SmartAgent("test")

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "get_current_time", "arguments": "{}", "id": "call_t"}
            ]),
            _make_text_msg("现在是 2025-01-01 12:00:00"),
        ]

        result = agent.run("现在几点？")

    assert "2025" in result
    tool_msgs = [m for m in agent.history if m["role"] == "tool"]
    assert len(tool_msgs) == 1


# ── 测试：并行工具调用 ──────────────────────

def test_run_parallel_tool_calls():
    """LLM 一次返回多个 tool_calls 时，agent 并行执行它们"""
    agent = SmartAgent("test")

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "calculator", "arguments": '{"expression": "1+2"}', "id": "call_1"},
                {"name": "calculator", "arguments": '{"expression": "3*4"}', "id": "call_2"},
            ]),
            _make_text_msg("结果：3 和 12"),
        ]

        result = agent.run("计算 1+2 和 3*4")

    assert result == "结果：3 和 12"
    tool_msgs = [m for m in agent.history if m["role"] == "tool"]
    assert len(tool_msgs) == 2
    tool_ids = {m["tool_call_id"] for m in tool_msgs}
    assert tool_ids == {"call_1", "call_2"}


def test_run_partial_tool_failure():
    """一个工具失败不影响其他工具执行"""
    agent = SmartAgent("test")

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "calculator", "arguments": '{"expression": "1+2"}', "id": "call_good"},
                {"name": "nonexistent_tool", "arguments": "{}", "id": "call_bad"},
            ]),
            _make_text_msg("一个成功，一个失败"),
        ]

        result = agent.run("test")

    assert result == "一个成功，一个失败"
    tool_msgs = [m for m in agent.history if m["role"] == "tool"]
    assert len(tool_msgs) == 2
    good = next(m for m in tool_msgs if m["tool_call_id"] == "call_good")
    bad = next(m for m in tool_msgs if m["tool_call_id"] == "call_bad")
    assert "3" in good["content"]
    assert "Error" in bad["content"]


def test_run_empty_tool_calls():
    """tool_calls 为空列表时正常继续"""
    agent = SmartAgent("test")

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([]),  # 空列表
            _make_text_msg("no tools needed"),
        ]

        result = agent.run("hello")

    assert result == "no tools needed"
