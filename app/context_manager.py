from tiktoken import get_encoding


def count_tokens(messages: list[dict], model='cl100k_base') -> int:
    """Counts the number of tokens in a list of messages."""
    encoding = get_encoding(model)
    return sum(len(encoding.encode(message.get('content', ''))) for message in messages)

def sliding_window(messages: list[dict], max_tokens: int, model='cl100k_base') -> list[dict]:
    """Returns a subset of messages that fit within the max token limit."""
    encoding = get_encoding(model)
    total_tokens = 0
    selected_messages = []

    for message in reversed(messages):
        message_tokens = len(encoding.encode(message.get('content', '')))
        if total_tokens + message_tokens <= max_tokens:
            selected_messages.append(message)
            total_tokens += message_tokens
        else:
            break

    return list(reversed(selected_messages))


def summary_compress(messages, max_tokens, llm_summarize):
    if len(messages) <= 4:
        return messages

    split = max(len(messages) * 3 // 5, 2)  # 前 60% 摘要
    old = messages[:split]
    recent = messages[split:]

    # 格式化旧消息喂给 LLM
    formatted = "\n".join(
        f"[{m.get('role', '?')}]: {m.get('content', '')}"
        for m in old if m.get("content")
    )

    summary = llm_summarize(formatted)

    return [{"role": "system", "content": f"[对话历史摘要]\n{summary}"}] + recent


class ContextManager:
    def __init__(self, max_tokens=200*1000*0.8, strategy='sliding_window', llm_summarize=None):
        self.max_tokens = int(max_tokens)
        self.strategy = strategy
        self.llm_summarize = llm_summarize

    def maybe_compress(self, messages: list[dict])-> list[dict]:
        if self.strategy == 'summary_compress':
            if not self.llm_summarize:
                raise ValueError("llm_summarize function must be provided for summary_compress strategy")
            return summary_compress(messages, self.max_tokens, self.llm_summarize)
        elif self.strategy == 'sliding_window':
            return sliding_window(messages, self.max_tokens)
        else:
            raise ValueError(f"Unknown context compression strategy: {self.strategy}")
