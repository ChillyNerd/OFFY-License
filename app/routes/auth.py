import hmac
import os
import secrets
import time

import jwt
from fastapi import Request, HTTPException, Depends
from starlette.responses import JSONResponse

from app.abstract_app import AbstractApp
from app.defaults import ok, client_error
from app.defaults import too_many_requests
from app.models.auth import EmailData
from app.models.verify import VerifyData


def init(source: AbstractApp):
    @source.app.post('/send_code', tags=['Auth'])
    @source.limiter.limit("10/minute")
    async def send_code(request: Request, email_data: EmailData):
        email = email_data.email
        if await source.redis.exists(f"cooldown:{email}"):
            raise HTTPException(too_many_requests, "Wait before requesting another code")
        code = f"{secrets.randbelow(10 ** 6):06d}"
        await source.redis.set(f"otp:{email}", source.hash_code(email, code), ex=source.mailer.code_ttl)
        await source.redis.delete(f"attempts:{email}")
        await source.redis.set(f"cooldown:{email}", 1, ex=60)
        source.mailer.send_message([email], "Подтверждение", f"Введите код {code}")
        return JSONResponse({"msg": f"Confirmation email sent to {email}"}, status_code=ok)

    @source.app.post('/verify_code', tags=['Auth'])
    @source.limiter.limit("10/minute")
    async def verify_code(request: Request, verify_data: VerifyData):
        email = verify_data.email.lower()
        attempts = await source.redis.incr(f"attempts:{email}")
        await source.redis.expire(f"attempts:{email}", source.mailer.code_ttl)
        if attempts > 5:
            raise HTTPException(too_many_requests, "Too many attempts")
        stored = await source.redis.get(f"otp:{email}")
        if not stored or not hmac.compare_digest(stored, source.hash_code(email, verify_data.code)):
            raise HTTPException(client_error, "Invalid or expired code")
        await source.redis.delete(f"otp:{email}", f"attempts:{email}")
        token = jwt.encode(
            {"sub": email, "exp": int(time.time()) + 3600}, os.environ.get('SECRET'), algorithm="HS256"
        )
        return JSONResponse({"access_token": token, "token_type": "bearer"}, status_code=ok)
