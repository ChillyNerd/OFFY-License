from sqlalchemy import Column
from sqlalchemy.types import Integer, String

from db.abstract_db import AbstractDB
from db.schema.base import base


class User(base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    email = Column(String)

    def to_dict(self):
        return {
            'id': self.id,
            'tag_id': self.email
        }


class UsersSchema:
    def __init__(self, db: AbstractDB):
        self.db = db
