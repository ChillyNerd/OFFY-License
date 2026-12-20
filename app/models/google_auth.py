from pydantic import BaseModel


class GoogleAuthData(BaseModel):
    id_token: str
