from abc import ABC, abstractmethod

from sqlalchemy.orm import Session


class AbstractDB(ABC):
    @abstractmethod
    def get_session(self) -> Session:
        raise Exception("No session generator")
