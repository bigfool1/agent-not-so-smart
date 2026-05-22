import json

from .llm import send_messages
from .tools import get_available_tools, execute_tool


class SmartAgent:
    def __init__(self, name, tools=None):
        self.name = name
        self.max_turns = 5
        self.cur_turn = 0
        self.history = []
        self.tools = tools if tools is not None else get_available_tools()

    def act(self, observation=''):  # direct msg from real user
        if observation:
            print(f"{self.name} received observation: {observation}")
            this_msg = {"role": "user", "content": observation}
            self.history.append(this_msg)
        response = send_messages(self.history, tools=self.tools)
        return response

    def run(self, initial_observation):
        while True:
            if self.cur_turn == 0:
                action = self.act(initial_observation)
            else:
                action = self.act()
            print(f"{self.name} decided to: {action}")
            # Here you would implement the logic to execute the action and get a new observation
            # For demonstration purposes, we'll just break the loop
            self.cur_turn += 1
            if action.tool_calls:
                self.history.append(action.model_dump(exclude_none=True))
                for tool_call in action.tool_calls:
                    tool_name = tool_call.function.name
                    parameters = json.loads(tool_call.function.arguments)
                    result = execute_tool(tool_name, parameters)
                    print(f"Executed {tool_name} with result: {result}")
                    self.history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": f"{result}",
                    })
            else:
                return action.content
            if self.cur_turn >= self.max_turns:
                break
        return  self.history[-1] if self.history else None
