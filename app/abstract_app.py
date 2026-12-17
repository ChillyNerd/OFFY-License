import hashlib
import hmac
import os
from abc import ABC, abstractmethod
from logging import Logger

from fastapi import FastAPI
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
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
    secret: str
    bearer: HTTPBearer

    @staticmethod
    def hash_code(email: str, code: str) -> str:
        return hmac.new(os.environ.get('SECRET').encode(), f"{email}:{code}".encode(), hashlib.sha256).hexdigest()

    @abstractmethod
    def current_user(self, cred: HTTPAuthorizationCredentials) -> str:
        pass
