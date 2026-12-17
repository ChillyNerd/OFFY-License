from pydantic import BaseModel


class VerifyData(BaseModel):
    email: str
    code: str