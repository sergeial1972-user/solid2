#imports
import asyncio
import aiosqlite
from argon2 import PasswordHasher
import secrets
import jwt
from logging_handler import logger
import time

ph = PasswordHasher()

jwt_secret = secrets.token_urlsafe(32)

class AuthHandler:
    def __init__(self, db: aiosqlite.Connection):
        self.db = db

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
        return ph.hash(password)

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

    async def remove_user(self, username: str):
        try:
            await self.db.execute('DELETE FROM users WHERE username = ?', (username,))
            await self.db.commit()
        except Exception as e:
            logger.error(f"Database error removing user {e}")

    async def generate_access_token(self, username: str, password: str):

        cursor = await self.db.execute(
            'SELECT password_hash FROM users WHERE username = ?', (username,)
        )
        row = await cursor.fetchone()
        await cursor.close()

        if row is None:
            return None

        user_password_hash = row[0]
        try:
            await asyncio.to_thread(ph.verify, hash=user_password_hash, password=password)
            token = jwt.encode(algorithm="HS256", key=jwt_secret,
                                   payload={"exp": time.time() + 300, "iat": time.time(), "user": username}, )
            logger.info(f'Generated access token for user {username}')
            return token
        except Exception as e:
            logger.error(f"error generating access token {e}")

    def verify_token(token: str) -> bool:
        try:
            jwt.decode(
                token, jwt_secret, algorithms=["HS256"],
                options={"require": ["exp"]},
            )
            return True
        except jwt.InvalidTokenError:
            return False









