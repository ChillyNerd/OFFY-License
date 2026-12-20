import hashlib
import hmac
import os
import secrets

from fastapi import Request, HTTPException, Depends
from google.auth.transport import requests as g_requests
from google.oauth2 import id_token
from starlette.responses import JSONResponse

from app.abstract_app import AbstractApp
from app.defaults import ok, client_error, unauthorized
from app.defaults import too_many_requests
from app.models.auth import EmailData
from app.models.google_auth import GoogleAuthData
from app.models.refresh import RefreshData
from app.models.verify import VerifyData


def init(source: AbstractApp):
    @source.app.post("/auth/google")
    @source.limiter.limit("10/minute")
    async def google_login(request: Request, auth_data: GoogleAuthData):
        try:
            info = id_token.verify_oauth2_token(auth_data.id_token, g_requests.Request())
        except ValueError:
            raise HTTPException(401, "Invalid token")
        if info["aud"] not in os.environ["CLIENT_IDS"].split(","):
            raise HTTPException(401, "Wrong audience")
        if not info.get("email_verified"):
            raise HTTPException(401, "Email not verified")
        email = info["email"].lower()
        source.db.users_schema.register_user(email)
        return JSONResponse({
            "access_token": source.make_access(email),
            "refresh_token": await source.make_refresh(email),
            "token_type": "bearer",
            "expires_in": source.access_ttl,
        }, status_code=ok)

    @source.app.post('/auth/register', tags=['Auth'])
    @source.limiter.limit("10/minute")
    async def send_code(request: Request, email_data: EmailData):
        email = email_data.email.lower()
        if await source.redis.exists(f"cooldown:{email}"):
            raise HTTPException(too_many_requests, "Wait before requesting another code")
        code = f"{secrets.randbelow(10 ** 6):06d}"
        await source.redis.set(f"otp:{email}", source.hash_code(email, code), ex=source.code_ttl)
        await source.redis.delete(f"attempts:{email}")
        await source.redis.set(f"cooldown:{email}", 1, ex=source.code_cooldown)
        source.mailer.send_message([email], "Подтверждение", f"Введите код {code}")
        return JSONResponse({"msg": f"Confirmation email sent to {email}"}, status_code=ok)

    @source.app.post('/auth/verify', tags=['Auth'])
    @source.limiter.limit("10/minute")
    async def verify_code(request: Request, verify_data: VerifyData):
        email = verify_data.email.lower()
        attempts = await source.redis.incr(f"attempts:{email}")
        await source.redis.expire(f"attempts:{email}", source.code_ttl)
        if attempts > source.verify_attempts:
            raise HTTPException(too_many_requests, "Too many attempts")
        stored = await source.redis.get(f"otp:{email}")
        if not stored or not hmac.compare_digest(stored, source.hash_code(email, verify_data.code)):
            raise HTTPException(client_error, "Invalid or expired validation code")
        await source.redis.delete(f"otp:{email}", f"attempts:{email}")
        source.db.users_schema.register_user(email)
        return JSONResponse({
            "access_token": source.make_access(email),
            "refresh_token": await source.make_refresh(email),
            "token_type": "bearer",
            "expires_in": source.access_ttl,
        }, status_code=ok)

    @source.app.post('/auth/refresh', tags=['Auth'])
    @source.limiter.limit("10/minute")
    async def refresh(request: Request, refresh_data: RefreshData):
        h = hashlib.sha256(refresh_data.refresh_token.encode()).hexdigest()
        email = await source.redis.getdel(f"refresh:{h}")
        if not email:
            raise HTTPException(unauthorized, "Invalid or expired refresh token")
        return JSONResponse({
            "access_token": source.make_access(email),
            "refresh_token": await source.make_refresh(email),
            "token_type": "bearer",
            "expires_in": source.access_ttl,
        }, status_code=ok)

    @source.app.post("/auth/logout", tags=['Auth'])
    @source.limiter.limit("10/minute")
    async def logout(request: Request, logout_data: RefreshData, email: str = Depends(source.current_user)):
        await source.redis.delete("refresh:" + hashlib.sha256(logout_data.refresh_token.encode()).hexdigest())
        return JSONResponse({"msg": "Logged out!"}, status_code=ok)
