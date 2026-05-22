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
