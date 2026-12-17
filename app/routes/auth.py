from app.defaults import ok
from fastapi import Request
from starlette.responses import JSONResponse

from app.abstract_app import AbstractApp
from app.models.auth import EmailData


def init(source: AbstractApp):
    @source.app.post('/auth', tags=['Auth'])
    @source.limiter.limit("10/minute")
    def register(request: Request, email_data: EmailData):
        source.mailer.send_message([email_data.email], "Подтверждение", "Введите код 323232")
        return JSONResponse({"msg": f"Confirmation email sent to {email_data.email}"}, status_code=ok)