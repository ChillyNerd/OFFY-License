from sqlalchemy import create_engine, Engine, event
from sqlalchemy.orm import sessionmaker, Session

from db.abstract_db import AbstractDB
from db.schema.base import base
from db.schema.tags import TagsSchema
from db.schema.users import UsersSchema
from utils.config import Config


class DB(AbstractDB):
    tags_schema: TagsSchema
    users_schema: UsersSchema
    engine: Engine

    def __init__(self, config: Config):
        connection_string = f'sqlite:///{config.db_path}'
        self.engine = create_engine(connection_string, max_identifier_length=128, pool_pre_ping=True, pool_size=20,
                                    max_overflow=0, connect_args={"check_same_thread": False})

        @event.listens_for(self.engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        self.session_maker = sessionmaker(autocommit=False, autoflush=False, bind=self.engine, expire_on_commit=False)
        self.prepare()

    def __del__(self):
        self.engine.dispose()

    def get_session(self) -> Session:
        return self.session_maker()

    def prepare(self):
        self.tags_schema = TagsSchema(self)
        self.users_schema = UsersSchema(self)
        base.metadata.create_all(self.engine)
