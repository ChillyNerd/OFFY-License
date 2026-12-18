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
            'email': self.email
        }


class UsersSchema:
    def __init__(self, db: AbstractDB):
        self.db = db

    def register_user(self, email: str):
        with self.db.get_session() as session:
            existing_user = session.query(User).filter(User.email == email).one_or_none()
            if existing_user is None:
                new_user = User(email=email)
                session.add(new_user)
                session.commit()
