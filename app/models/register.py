from pydantic import BaseModel


class RegisterData(BaseModel):
    tag_id: str
    device_id: str
    taken_by: int
