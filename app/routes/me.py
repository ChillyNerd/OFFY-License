from fastapi import Depends

from app.abstract_app import AbstractApp


def init(source: AbstractApp):
    @source.app.get("/me")
    async def me(email: str = Depends(source.current_user)):
        return {"email": email}
