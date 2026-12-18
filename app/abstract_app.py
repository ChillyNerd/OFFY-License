import hashlib
import hmac
import os
import time
from abc import ABC, abstractmethod
from logging import Logger

import jwt
from fastapi import FastAPI
from fastapi.security import HTTPAuthorizationCredentials
from redis.asyncio import Redis
from slowapi import Limiter

from db.db_manager import DB
from utils.mailer import Mailer


class AbstractApp(ABC):
    app: FastAPI
    db: DB
    limiter: Limiter
    redis: Redis
    log: Logger
    mailer: Mailer
    code_ttl: int
    access_ttl: int
    refresh_ttl: int
    code_cooldown: int
    verify_attempts: int

    @staticmethod
    def hash_code(email: str, code: str) -> str:
        return hmac.new(os.environ.get('SECRET').encode(), f"{email}:{code}".encode(), hashlib.sha256).hexdigest()

    @abstractmethod
    def current_user(self, cred: HTTPAuthorizationCredentials) -> str:
        pass

    @abstractmethod
    async def make_refresh(self, email: str) -> str:
        pass

    def make_access(self, email: str) -> str:
        now = int(time.time())
        return jwt.encode(
            {
                "sub": email,
                "iat": now,
                "exp": now + self.access_ttl,
                "type": "access"
            },
            os.environ.get('SECRET'), algorithm="HS256"
        )
