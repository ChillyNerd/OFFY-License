import hashlib
import logging
import os
import secrets

import jwt
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from slowapi import Limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
import redis.asyncio as redis
import app.routes as routes
from app.abstract_app import AbstractApp
from app.defaults import unauthorized
from db.db_manager import DB
from utils.config import Config
from utils.mailer import Mailer


class ApplicationServer(AbstractApp):

    def __init__(self, config: Config):
        self.app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
        self.redis = redis.Redis(decode_responses=True)
        self.limiter = Limiter(key_func=get_remote_address, storage_uri=config.redis)
        self.app.state.limiter = self.limiter
        self.app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
        self.db = DB(config)
        self.mailer = Mailer(config)
        self.code_ttl = config.code_ttl
        self.access_ttl = config.access_ttl
        self.refresh_ttl = config.refresh_ttl
        self.code_cooldown = config.code_cooldown
        self.verify_attempts = config.verify_attempts
        self.log = logging.getLogger('ApplicationServer')
        self.init_routes()

    def init_routes(self):
        initable_routes = list(filter(lambda attr: attr.startswith('init'), dir(routes)))
        for route_name in initable_routes:
            init_route = getattr(routes, route_name)
            if init_route is not None:
                init_route(self)

    def current_user(self, cred: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
        try:
            return jwt.decode(cred.credentials, os.environ.get('SECRET'), algorithms=["HS256"])["sub"]
        except jwt.PyJWTError:
            raise HTTPException(unauthorized, "Invalid token or token expired")

    async def make_refresh(self, email: str) -> str:
        token = secrets.token_urlsafe(48)
        h = hashlib.sha256(token.encode()).hexdigest()
        await self.redis.set(f"refresh:{h}", email, ex=self.refresh_ttl)
        return token