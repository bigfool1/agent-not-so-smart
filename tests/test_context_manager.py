"""Context manager 测试：token 计数 + sliding_window 裁剪"""
from unittest.mock import MagicMock, patch
import tiktoken

from app.context_manager import count_tokens, sliding_window, summary_compress, ContextManager
from app.agent import SmartAgent


# ── helpers ──────────────────────────────────────────────

def _encoding():
    return tiktoken.get_encoding("cl100k_base")


def _encode(text):
    return _encoding().encode(text)


def _msg(content):
    return {"role": "user", "content": content}


def _assistant_no_content():
    """模拟 model_dump(exclude_none=True) 后的 tool_call 消息 — 无 content 键"""
    return {"role": "assistant", "tool_calls": [
        {"id": "call_1", "type": "function", "function": {"name": "calculator", "arguments": '{"expression":"1+2"}'}}
    ]}


# ── count_tokens ────────────────────────────────────────

def test_count_tokens_empty_list():
    assert count_tokens([]) == 0


def test_count_tokens_single_message():
    msg = _msg("hello world")
    expected = len(_encode("hello world"))
    assert count_tokens([msg]) == expected


def test_count_tokens_multiple_messages():
    msgs = [_msg("hello"), _msg("world")]
    expected = len(_encode("hello")) + len(_encode("world"))
    assert count_tokens(msgs) == expected


def test_count_tokens_message_without_content_key():
    """assistant tool_call 消息 exclude_none 后没有 content 键，应不抛异常"""
    assert count_tokens([_assistant_no_content()]) == 0


def test_count_tokens_mixed_messages():
    msgs = [
        _msg("hello"),
        _assistant_no_content(),
        {"role": "tool", "tool_call_id": "call_1", "content": "3"},
    ]
    expected = len(_encode("hello")) + len(_encode("3"))
    assert count_tokens(msgs) == expected


# ── sliding_window ──────────────────────────────────────

def test_sliding_window_all_fit():
    """所有消息在预算内 → 返回全部，顺序不变"""
    msgs = [_msg("a"), _msg("b"), _msg("c")]
    total = count_tokens(msgs)
    result = sliding_window(msgs, total + 100)  # 预算远大于实际
    assert result == msgs


def test_sliding_window_trims_oldest():
    """超出预算时丢弃最旧的消息，保留最新"""
    msgs = [_msg("oldest"), _msg("middle"), _msg("newest")]
    # 让预算刚好容纳后两条
    keep_tokens = count_tokens([_msg("middle"), _msg("newest")])
    result = sliding_window(msgs, keep_tokens)
    assert result == [_msg("middle"), _msg("newest")]


def test_sliding_window_empty():
    assert sliding_window([], 1000) == []


def test_sliding_window_first_too_large():
    """最新一条就超预算 → 返回空"""
    msgs = [_msg("ABCDEFGHIJKLMNOP" * 1000)]  # 很大
    result = sliding_window(msgs, 10)
    assert result == []


def test_sliding_window_exact_boundary():
    """消息 token 数刚好等于预算"""
    msgs = [_msg("a")]
    exact = count_tokens(msgs)
    assert sliding_window(msgs, exact) == msgs


def test_sliding_window_one_over_one_under():
    """两条消息，第一条超预算，第二条不超 → 仅返回第二条"""
    small = _msg("hi")
    huge = _msg("HUGE" * 500)
    small_tokens = count_tokens([small])
    result = sliding_window([huge, small], small_tokens)
    assert result == [small]


def test_sliding_window_no_content_key():
    """含无 content 键的消息 → 不报错，token 计 0"""
    msgs = [_assistant_no_content(), _msg("hello")]
    total = count_tokens(msgs)
    assert sliding_window(msgs, total) == msgs


def test_sliding_window_tool_result_messages():
    """tool 结果消息正常参与计数和裁剪"""
    msgs = [
        _msg("user question"),
        _assistant_no_content(),
        {"role": "tool", "tool_call_id": "call_1", "content": "result: 42"},
    ]
    # 只保留最后两条（assistant_no_content + tool_result）
    last_two = msgs[1:]
    budget = count_tokens(last_two)
    result = sliding_window(msgs, budget)
    assert result == last_two


# ── summary_compress ────────────────────────────────────

def test_summary_compress_is_noop_stub():
    msgs = [_msg("hello")]
    assert summary_compress(msgs, 100, lambda _: "summary") == msgs


# ── ContextManager ──────────────────────────────────────

def test_context_manager_defaults():
    cm = ContextManager()
    assert cm.max_tokens == int(200 * 1000 * 0.8)
    assert cm.strategy == "sliding_window"


def test_context_manager_custom():
    cm = ContextManager(max_tokens=4000, strategy="summary")
    assert cm.max_tokens == 4000
    assert cm.strategy == "summary"


def test_maybe_compress_delegates_to_sliding_window():
    """maybe_compress 当前等价于 sliding_window(messages, self.max_tokens)"""
    cm = ContextManager(max_tokens=100)
    msgs = [_msg("a"), _msg("b"), _msg("c")]
    result = cm.maybe_compress(msgs)
    assert result == sliding_window(msgs, cm.max_tokens)


# ── SmartAgent 集成 ─────────────────────────────────────

def _make_text_msg(content):
    msg = MagicMock()
    msg.content = content
    msg.tool_calls = None
    return msg


def _make_tool_call_msg(specs):
    msg = MagicMock()
    msg.content = None
    tool_calls = []
    for s in specs:
        tc = MagicMock()
        tc.id = s["id"]
        tc.function.name = s["name"]
        tc.function.arguments = s["arguments"]
        tool_calls.append(tc)
    msg.tool_calls = tool_calls
    msg.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [
            {"id": s["id"], "type": "function", "function": {"name": s["name"], "arguments": s["arguments"]}}
            for s in specs
        ],
    }
    return msg


def test_agent_context_manager_is_created():
    agent = SmartAgent("test")
    assert agent.context_manager is not None
    assert isinstance(agent.context_manager, ContextManager)


def test_agent_act_calls_maybe_compress():
    """act() 每次都在 send_messages 前调 maybe_compress"""
    agent = SmartAgent("test", tools=[])

    with patch("app.agent.send_messages") as mock_send, \
         patch.object(agent.context_manager, "maybe_compress", wraps=agent.context_manager.maybe_compress) as mock_compress:
        mock_send.return_value = _make_text_msg("hello")
        agent.run("hi")

    assert mock_compress.called


def test_agent_long_conversation_compression():
    """超长对话触发 sliding_window 裁剪，agent 仍能正常完成"""
    agent = SmartAgent("test", tools=[])
    agent.context_manager.max_tokens = 200  # 很小的预算

    with patch("app.agent.send_messages") as mock_send:
        mock_send.side_effect = [
            _make_tool_call_msg([
                {"name": "calculator", "arguments": '{"expression": "1+1"}', "id": "c1"}
            ]),
            _make_text_msg("答案是 2"),
        ]

        # 用一段长文本作为初始输入，确保超过 token 预算
        long_input = "请问 " + "这个问题很长 " * 30
        result = agent.run(long_input)

    assert result == "答案是 2"
    # 压缩后 history 不应包含最开始的超长 user 消息
    contents = [m.get("content", "") for m in agent.history]
    assert long_input not in contents
