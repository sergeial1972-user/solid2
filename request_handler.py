#imports
import asyncio
from logging_handler import logger
import secrets

class Request:
    def __init__(self, request_dict: dict):
        self.id = secrets.token_urlsafe(12)
        self.request_dict = request_dict
        self.future = asyncio.get_running_loop().create_future()


class RequestHandler:
    def __init__(self):
        self.request = asyncio.Queue()

        
