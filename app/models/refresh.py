from pydantic import BaseModel


class RefreshData(BaseModel):
    refresh_token: str
