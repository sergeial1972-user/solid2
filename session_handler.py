#imports
import json
import aiofiles
from pathlib import Path
from logging_handler import logger

SESSIONS_DIR = Path("sessions")
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

class Session:
    def __init__(self, name: str, ctx: list[dict[str, str]]):
        self.name = name
        self.ctx = ctx

    @classmethod
    async def load_ctx(cls, name: str):
        file = SESSIONS_DIR / f"{name}.session"
        async with aiofiles.open(file, mode="r", encoding="utf-8") as f:
            content = await f.read()
        return cls(name, json.loads(content))

    async def update_session_ctx(self, ctx: list[dict[str, str]]) -> bool:
        try:
            file = SESSIONS_DIR / f"{self.name}.session"
            async with aiofiles.open(file, mode="w", encoding="utf-8") as f:
                await f.write(json.dumps(ctx, ensure_ascii=False))
        except OSError:
            return False
        self.ctx = ctx
        return True









class SessionHandler:
    def __init__(self):
        self.sessions = []

    async def load_sessions(self):


            for file in SESSIONS_DIR.glob("*.session"):
                try:
                    self.sessions.append(await Session.load_ctx(file.stem))
                except (OSError, json.JSONDecodeError):
                    continue


    async def create_session(self, name: str) -> Session:
        session = Session(name, [{"role": "role", "prompt": "prompt"}])
        await session.update_session_ctx(session.ctx)
        self.sessions.append(session)
        return session

    async def load_session_if_exists(self, session_name: str):
        for session in self.sessions:
            if session.name == session_name:
                return session.ctx

        session = await self.create_session(session_name)
        return session.ctx

    async def save_session(self, session_name: str, ctx: list[dict[str, str]]) -> bool:
        for session in self.sessions:
            if session.name == session_name:
                return await session.update_session_ctx(ctx)
        return False

    async def delete_session(self, session_name: str):
        for session in self.sessions:
            if session.name == session_name:
                try:
                    path = SESSIONS_DIR / f"{session_name}.session"
                    path.unlink()
                except OSError:
                    logger.error(OSError)

    async def get_sessions_list(self):
        return self.sessions






