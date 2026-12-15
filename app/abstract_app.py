from abc import ABC
from logging import Logger

from fastapi import FastAPI
from slowapi import Limiter

from db.db_manager import DB
from utils.mailer import Mailer


class AbstractApp(ABC):
    app: FastAPI
    db: DB
    limiter: Limiter
    log: Logger
    mailer: Mailer
