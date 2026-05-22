"""Agent loop 單元測試：用 mock 替代 LLM，驗證 loop 邏輯"""
from unittest.mock import MagicMock, patch
from app.agent import SmartAgent


# ── helper：構造 mock LLM response ────────

def _make_text_msg(content: str):
    """構造一個純文本的 mock response message"""
    msg = MagicMock()
    msg.content = content
    msg.tool_calls = None  # 無工具調用 → agent 應直接返回文本
    return msg


def _make_tool_call_msg(tool_calls_specs: list[dict]):
    """
    構造一個含 tool_calls 的 mock response message。
    tool_calls_specs: [{"name": "add", "arguments": '{"a":1,"b":2}', "id": "call_1"}, ...]
    """
    msg = MagicMock()
    msg.content = None

    tool_calls = []
    for spec in tool_calls_specs:
        tc = MagicMock()
        tc.id = spec["id"]
        tc.function.name = spec["name"]
        tc.function.arguments = spec["arguments"]  # JSON 字符串
        tool_calls.append(tc)

    msg.tool_calls = tool_calls
    return msg


# ── 測試：純文本返回 ──────────────────────

def test_run_returns_text_when_no_tool_calls():
    """LLM 直接返回文本時，agent 應返回該文本"""
    agent = SmartAgent("test", tools=[])

    with patch("app.agent.send_messages") as mock_send:
        mock_send.return_value = _make_text_msg("Hello, how can I help?")
        result = agent.run("Hi")

    assert result == "Hello, how can I help?"
    assert agent.cur_turn == 1  # 只調用了 1 次，沒有進入 tool loop


# ── 測試：單次 tool call → 文本返回 ─────

def test_run_single_tool_call_then_text():
    """LLM 先調一個工具，收到結果後返回文本"""
    agent = SmartAgent("test")

    with patch("app.agent.send_messages") as mock_send:
        # 第一次：返回 tool_call
        # 第二次：返回文本
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "add", "arguments": '{"a": 1, "b": 2}', "id": "call_1"}
            ]),
            _make_text_msg("1 + 2 = 3"),
        ]

        result = agent.run("What is 1+2?")

    assert result == "1 + 2 = 3"
    # 驗證 history 中有 tool 結果
    tool_msgs = [m for m in agent.history if m["role"] == "tool"]
    assert len(tool_msgs) == 1
    assert tool_msgs[0]["tool_call_id"] == "call_1"
    assert "3" in tool_msgs[0]["content"]


# ── 測試：max_turns 保護 ──────────────────

def test_run_stops_at_max_turns():
    """LLM 一直返回 tool_calls 時，agent 應在 max_turns 後停止"""
    agent = SmartAgent("test")
    agent.max_turns = 3

    with patch("app.agent.send_messages") as mock_send:
        # 每次 LLM 都返回 tool_call（無限循環場景）
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "add", "arguments": '{"a": %d, "b": 1}' % i, "id": f"call_{i}"}
            ])
            for i in range(10)  # 給足夠多，但 agent 應在 3 次後停止
        ]

        result = agent.run("start")

    # 在 max_turns 處停止，history 最後一條被返回
    assert agent.cur_turn == agent.max_turns
    assert result is not None
