#imports
import asyncio
import aiosqlite
from argon2 import PasswordHasher
import secrets
import jwt
from logging_handler import logger
import time
import asyncio
from argon2.exceptions import VerifyMismatchError


ph = PasswordHasher()

jwt_secret = secrets.token_urlsafe(32)
DUMMY_HASH = ph.hash(secrets.token_urlsafe(32))


class AuthHandler:
    def __init__(self, db: aiosqlite.Connection):
        self.db = db
        self._tickets: dict[str, tuple[str, float]] = {}

    @classmethod
    async def connect_db(cls):
        db_file = 'users.db'

        db = await aiosqlite.connect(db_file)

        await db.execute(
            'CREATE TABLE IF NOT EXISTS users ('
            'id INTEGER PRIMARY KEY AUTOINCREMENT, '
            'username TEXT NOT NULL UNIQUE, '
            'password_hash TEXT NOT NULL)'
        )

        await db.commit()


        return cls(db)
    @staticmethod
    async def generate_password_hash(password):
        return await asyncio.to_thread(lambda: ph.hash(password))

    async def add_user(self, username: str, password: str):
        password_hash = await self.generate_password_hash(password)

        try:
            await self.db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                (username, password_hash),
            )
            await self.db.commit()
            logger.info(f'Added user {username} to database')
            return True


        except aiosqlite.IntegrityError as e:
            logger.error(f"Database integrity error adding user {e}")
            return False
        except Exception as e:
            logger.error(f"Database error adding user {e}")
            return False

    async def remove_user(self, username: str):
        try:
            await self.db.execute('DELETE FROM users WHERE username = ?', (username,))
            await self.db.commit()
        except Exception as e:
            logger.error(f"Database error removing user {e}")

    async def generate_access_token(self, username: str, password: str):
        async with self.db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
        ) as cur:
            row = await cur.fetchone()

        hash_ = row[0] if row else DUMMY_HASH
        try:
            await asyncio.to_thread(lambda: ph.verify(hash_, password))
        except VerifyMismatchError:
            return None
        except Exception as e:
            logger.error(f"verify error {e}")
            return None
        if row is None:
            return None

        now = int(time.time())
        logger.info(f'Generated access token for user {username}')
        return jwt.encode(
            {"sub": username, "iat": now, "exp": now + 300},
            jwt_secret, algorithm="HS256",
        )

    @staticmethod
    def verify_token(token: str) -> str | None:
        try:
            payload = jwt.decode(
                token, jwt_secret, algorithms=["HS256"],
                options={"require": ["exp", "sub"]},
            )
            return payload["sub"]
        except jwt.InvalidTokenError:
            return None


    def issue_ws_ticket(self, access_token: str) -> str | None:
        username = self.verify_token(access_token)
        if username is None:
            return None
        now = time.time()
        self._tickets = {t: v for t, v in self._tickets.items() if v[1] > now}
        ticket = secrets.token_urlsafe(32)
        self._tickets[ticket] = (username, now + 30)
        return ticket

    def consume_ws_ticket(self, ticket: str) -> str | None:
        data = self._tickets.pop(ticket, None)
        if data is None or data[1] < time.time():
            return None
        return data[0]







