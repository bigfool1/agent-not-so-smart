"""集成测试：真实调用 DeepSeek API，验证 agent loop"""
import sys
import traceback
from app.agent import SmartAgent


def test_calculation():
    """测试：加减乘除组合计算"""
    print("=" * 60)
    print("测试 1：四则运算")
    print("=" * 60)
    agent = SmartAgent("CalcBot")
    result = agent.run("请计算 (3 + 5) * 2 - 4 / 2，分步进行")
    print(f"\n最终结果: {result}")
    print(f"耗时 turns: {agent.cur_turn}")
    print(f"History 长度: {len(agent.history)}")
    print("\n--- History ---")
    for i, m in enumerate(agent.history):
        print(f"  [{i}] {m['role']}: {str(m.get('content', ''))[:80]}")


def test_weather():
    """测试：天气查询"""
    print("\n" + "=" * 60)
    print("测试 2：天气查询")
    print("=" * 60)
    agent = SmartAgent("WeatherBot")
    result = agent.run("北京今天天气怎么样？")
    print(f"\n最终结果: {result}")
    print(f"耗时 turns: {agent.cur_turn}")


def test_direct_answer():
    """测试：无需工具的问题"""
    print("\n" + "=" * 60)
    print("测试 3：无需工具的闲聊")
    print("=" * 60)
    agent = SmartAgent("ChatBot")
    result = agent.run("你好，请用一句话介绍你自己")
    print(f"\n最终结果: {result}")
    print(f"耗时 turns: {agent.cur_turn}")


if __name__ == "__main__":
    for name, fn in [
        ("test_calculation", test_calculation),
        ("test_weather", test_weather),
        ("test_direct_answer", test_direct_answer),
    ]:
        try:
            fn()
        except Exception:
            print(f"\n!!! {name} 失败 !!!")
            traceback.print_exc()
