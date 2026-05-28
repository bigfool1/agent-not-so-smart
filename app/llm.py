import os

from openai import OpenAI

API_KEY = os.environ.get("DEEPSEEK_API_KEY")


def send_messages(messages, tools=None):
    if not tools:
        tools = []
    client = OpenAI(
        api_key=API_KEY,
        base_url="https://api.deepseek.com",
    )
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages,
        tools=tools,
    )
    return response.choices[0].message

def llm_summarize(text):
    client = OpenAI(
        api_key=API_KEY,
        base_url="https://api.deepseek.com",
    )
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "用2-3句话总结以下对话的关键信息，保留重要数据和结论。"
            },
            {
                "role": "user",
                "content": text
            },
        ],
    )
    return response.choices[0].message.content
