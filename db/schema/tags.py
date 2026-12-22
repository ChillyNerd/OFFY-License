from sqlalchemy import Column, and_
from sqlalchemy.types import Integer, String

from db.abstract_db import AbstractDB
from db.exceptions import TagNotFound, NoAvailableTag
from db.exceptions.no_access import NoAccess
from db.exceptions.tag_registered import TagRegistered
from db.exceptions.user_not_found import UserNotFound
from db.schema.base import base
from db.schema.users import User


class Tag(base):
    __tablename__ = 'tags'
    id = Column(Integer, primary_key=True, nullable=False)
    tag_id = Column(String, nullable=False)
    device_id = Column(String, nullable=True)
    taken_by = Column(Integer, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'tag_id': self.tag_id,
            'device_id': self.device_id,
            'taken_by': self.taken_by,
        }


class TagsSchema:
    def __init__(self, db: AbstractDB):
        self.db = db

    def find_available_tag(self, tag_id: str, device_id: str, email: str):
        with self.db.get_session() as session:
            user = session.query(User).where(User.email == email).one_or_none()
            if user is None:
                raise UserNotFound()
            results = session.query(Tag).where(Tag.tag_id == tag_id).all()
            if len(results) == 0:
                raise TagNotFound()
            tag_already_registered = any(map(lambda result: (result.device_id == device_id) and (result.taken_by == user.id), results))
            if tag_already_registered:
                raise TagRegistered()
            available_tags = list(filter(lambda result: result.device_id is None, results))
            if len(available_tags) == 0:
                raise NoAvailableTag()
            return available_tags[0]

    def register_tag_device(self, tag_id: int, device_id: str, taken_by: str):
        with self.db.get_session() as session:
            user = session.query(User).where(User.email == taken_by).one_or_none()
            if user is None:
                raise UserNotFound()
            tag = session.query(Tag).where(Tag.id == tag_id).one()
            tag.device_id = device_id
            tag.taken_by = user.id
            session.commit()

    def release_tag_device(self, tag_id: str, device_id: str, user_email: str):
        with self.db.get_session() as session:
            user = session.query(User).where(User.email == user_email).one_or_none()
            if user is None:
                raise UserNotFound()
            tag = session.query(Tag).where(and_(Tag.tag_id == tag_id, Tag.device_id == device_id)).one_or_none()
            if tag is None:
                raise TagNotFound()
            if tag.taken_by != user.id:
                raise NoAccess()
            tag.taken_by = None
            tag.device_id = None
            session.commit()
