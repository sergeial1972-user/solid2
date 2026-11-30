#imports
from openai import AsyncOpenAI
from config_handler import config_handler

class LlmHandler:
    def __init__(self):
        config = config_handler.get_config()
        self.model = config["model"]
        self.base_url = config["base_url"]
        self.api_key = config["api-key"]
        self.openai_client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)

    async def response(self, messages: list, tools: list | None = None):
        kwargs = {"model": self.model, "messages": messages}
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        return await self.openai_client.chat.completions.create(**kwargs)