#imports
import sys
import asyncio
import re

from context_handler import ContextHandler
from llm_handler import LlmHandler
from logging_handler import  logger
from mcp_handler import McpHandler

#agent_loop controller

ENDLOOP_PROMPT = '[END]'
endloop_pattern = re.escape(ENDLOOP_PROMPT)

class LoopController:
    def __init__(self):
        pass

    @staticmethod
    async def search_for_end(model_response) -> bool:
        match = re.search(endloop_pattern, model_response)
        if match:
            return True
        return False


llm_handler = LlmHandler()
context_handler = ContextHandler()
loop_controller = LoopController()
mcp_handler = McpHandler()


async def agent_loop(input_prompt: str):
    async with mcp_handler.client:
        await context_handler.add_context({'role': 'system',
                                           'content': f'when you come to your final response add {ENDLOOP_PROMPT} to end of this response'})
        await context_handler.add_context({'role': 'system', 'content': await mcp_handler.create_tools_prompt()})

        await context_handler.add_context({'role': 'user', 'content': input_prompt})

        max_steps = 3
        agent_steps = 1

        while agent_steps < max_steps:

            model_response = await llm_handler.response(await context_handler.get_context())

            print(f'{agent_steps}: {model_response.choices[0].message.content}')
            logger.info(f"Agent steps: {agent_steps}")

            if await loop_controller.search_for_end(model_response.choices[0].message.content):
                logger.info(f"Loop ended by end token: {ENDLOOP_PROMPT}")
                return model_response

            model_response = model_response.choices[0].message.content
            mcp_response = await mcp_handler.handle_calls(model_response)

            await context_handler.add_context({'role': 'assistant', 'content': model_response})
            await context_handler.add_context({'role': 'tool', 'content': mcp_response})

            agent_steps += 1





if __name__ == "__main__":
    asyncio.run(agent_loop("Сколько время сейчас в LA"))