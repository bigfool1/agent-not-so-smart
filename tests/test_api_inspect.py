"""診斷測試：檢查 DeepSeek API 返回的 tool_calls 結構

這個測試會實際調用 API，打印完整的 response message 結構，
幫助理解 tool_calls 的數據格式。

需要設置環境變量 DEEPSEEK_API_KEY。
"""

import json
from app.llm import send_messages
from app.tools import get_available_tools


def inspect_api_response():
    """
    發一條會觸發 tool call 的問題，打印 API 返回的 message 結構。

    不寫成 pytest test（因為依賴外部 API），用 python 直接跑。
    """
    tools = get_available_tools()
    messages = [
        {"role": "user", "content": "1 + 2 等於多少？"}
    ]

    msg = send_messages(messages, tools=tools)

    print("=" * 60)
    print("API 返回的 message 對象")
    print("=" * 60)

    # 1. 類型
    print(f"\ntype(msg): {type(msg)}")
    print(f"msg 模塊: {type(msg).__module__}")

    # 2. 基本屬性
    print(f"\nmsg.content: {repr(msg.content)}")
    print(f"msg.role: {msg.role}")

    # 3. tool_calls 屬性
    print(f"\nmsg.tool_calls: {repr(msg.tool_calls)}")

    if msg.tool_calls:
        print(f"\ntool_calls 數量: {len(msg.tool_calls)}")
        for i, tc in enumerate(msg.tool_calls):
            print(f"\n--- tool_call[{i}] ---")
            print(f"  type: {type(tc)}")
            print(f"  tc.id: {tc.id}")
            print(f"  tc.type: {tc.type}")
            print(f"  tc.function: {tc.function}")
            print(f"  tc.function.name: {tc.function.name}")
            print(f"  tc.function.arguments: {repr(tc.function.arguments)}")
            # 檢查 arguments 是 str 還是 dict
            args = tc.function.arguments
            print(f"  arguments type: {type(args)}")
            if isinstance(args, str):
                print(f"  arguments parsed: {json.loads(args)}")

    # 4. 打印完整 message 的 dict 形式
    print(f"\n--- msg.model_dump() (如果可用) ---")
    if hasattr(msg, "model_dump"):
        print(json.dumps(msg.model_dump(), indent=2, ensure_ascii=False))
    elif hasattr(msg, "dict"):
        print(json.dumps(msg.dict(), indent=2, ensure_ascii=False))

    # 5. 第二輪：把 tool 結果傳回去
    if msg.tool_calls:
        from app.tools import execute_tool
        tc = msg.tool_calls[0]
        args_parsed = json.loads(tc.function.arguments) if isinstance(tc.function.arguments, str) else tc.function.arguments
        tool_result = execute_tool(tc.function.name, args_parsed)

        messages.append(msg)  # assistant message
        messages.append({
            "role": "tool",
            "tool_call_id": tc.id,
            "content": str(tool_result),
        })

        print("\n" + "=" * 60)
        print("第二輪：傳回 tool result 後")
        print("=" * 60)

        msg2 = send_messages(messages, tools=tools)
        print(f"\nmsg2.content: {repr(msg2.content)}")
        print(f"msg2.tool_calls: {repr(msg2.tool_calls)}")


if __name__ == "__main__":
    inspect_api_response()
