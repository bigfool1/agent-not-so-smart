import concurrent.futures
import json

from .context_manager import ContextManager
from .llm import llm_summarize, send_messages
from .tools import execute_tool, get_available_tools


class SmartAgent:
    def __init__(self, name, tools=None):
        self.name = name
        self.max_turns = 5
        self.cur_turn = 0
        self.history = []
        self.tools = tools if tools is not None else get_available_tools()
        self.context_manager = ContextManager(llm_summarize=llm_summarize)

    def _execute_parallel_tool_calls(self, tool_calls):
        """并行执行多个 tool_call，返回 tool result dict 列表"""

        def _run_one(tc):
            tool_name = tc.function.name
            parameters = json.loads(tc.function.arguments)
            try:
                result = execute_tool(tool_name, parameters)
                return {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": str(result),
                }
            except Exception as e:
                return {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": f"Error: {e}",
                }

        if not tool_calls:
            return []

        results = []
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [executor.submit(_run_one, tc) for tc in tool_calls]
            for future in concurrent.futures.as_completed(futures):
                results.append(future.result())
        return results

    def act(self, observation=""):
        if observation:
            print(f"{self.name} received observation: {observation}")
            self.history.append({"role": "user", "content": observation})
        self.history = self.context_manager.maybe_compress(self.history)
        response = send_messages(self.history, tools=self.tools)
        return response

    def run(self, initial_observation):
        while True:
            if self.cur_turn == 0:
                action = self.act(initial_observation)
            else:
                action = self.act()
            print(f"{self.name} decided to: {action}")
            self.cur_turn += 1
            if action.tool_calls is not None:
                self.history.append(action.model_dump(exclude_none=True))
                tool_results = self._execute_parallel_tool_calls(action.tool_calls)
                self.history.extend(tool_results)
            else:
                return action.content
            if self.cur_turn >= self.max_turns:
                break
        return self.history[-1] if self.history else None
