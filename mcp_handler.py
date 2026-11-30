#imports
import asyncio
from fastmcp import Client
from config_handler import  McpListHandler
import json
import re

mcp_list_handler = McpListHandler()

class McpHandler():
    def __init__(self):
        self.client = McpHandler.get_client()
        self.tools = []



    @staticmethod
    def get_client():
        client = Client(mcp_list_handler.get_mcp_list())
        return client


    async def get_mcp_tools(self):
        self.tools = await self.client.list_tools()
        return self.tools


    async def create_tools_prompt(self):
        lines = [
            "You can call tools. To call one, output exactly: "
            '[TOOL]{"name": "<tool_name>", "arguments": {...}}[/TOOL]\n'
            'Example: [TOOL]{"name": "everything_get-sum", "arguments": {"a": 10, "b": 10}}[/TOOL]\n'
            "Available tools:"
        ]

        await self.get_mcp_tools()

        for tool in self.tools:
            lines.append(
                f"- name: {tool.name}\n  description: {tool.description or ''}\n"
                f"  parameters: {json.dumps(tool.input_schema, ensure_ascii=False)}"
            )

        return "\n".join(lines)

    async def handle_calls(self, text: str) -> str:
        results = []
        known = {t.name for t in self.tools}

        for m in re.finditer(r"\[TOOL\](.*?)\[/TOOL\]", text, re.DOTALL):
            try:
                call = json.loads(m.group(1))
                name, args = call["name"], call.get("arguments", {})
            except (json.JSONDecodeError, KeyError) as e:
                results.append(f"Invalid tool call: {e}")
                continue

            if name not in known:
                results.append(f"Unknown tool: {name}")
                continue

            try:
                res = await self.client.call_tool(name, args)
                data = res.data if res.data is not None else res.content
                results.append(f"{name} -> {data}")
            except Exception as e:
                results.append(f"{name} failed: {e}")

        return "\n".join(results)



mcp_handler = McpHandler()





if __name__ == "__main__":
    text = '''Сейчас узнаю время в Москве.
    [TOOL]{"name": "time_get_current_time", "arguments": {"timezone": "Europe/Moscow"}}[/TOOL]'''
    asyncio.run(mcp_handler.handle_calls(text))