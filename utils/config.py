import datetime
import logging
import logging.handlers
import os
import socket

import yaml


class Config:
    logging_level: str = "INFO"
    redis: str = "redis://localhost:6379/0"
    db_path: str = os.path.join(os.getcwd(), 'db', 'tags_db')
    app_host: str = socket.gethostname()
    app_port: int = 8000
    mailer_login: str = "example@example.com"
    mailer_server: str = "example.com"
    code_ttl: int = 600

    def __init__(self, config_path: str = os.path.join(os.getcwd(), 'config.yaml')):
        if os.path.exists(config_path):
            with open(config_path, encoding='utf-8') as file:
                config_file = yaml.load(file, Loader=yaml.FullLoader)
                self.set_config_parameter('logging_level', config_file, str, 'log', 'level')
                self.set_config_parameter('redis', config_file, str, 'redis')
                self.set_config_parameter('db_path', config_file, str, 'db', 'path')
                self.set_config_parameter('app_host', config_file, str, 'app', 'host')
                self.set_config_parameter('app_port', config_file, int, 'app', 'port')
                self.set_config_parameter('mailer_login', config_file, str, 'mail', 'login')
                self.set_config_parameter('mailer_server', config_file, str, 'mail', 'server')
                self.set_config_parameter('code_ttl', config_file, int, 'mail', 'code_ttl')

        else:
            default_config = {
                'log':
                    {
                        'level': self.logging_level
                    },
                'redis': self.redis,
                'db':
                    {
                        "path": self.db_path
                    },
                'app':
                    {
                        "host": self.app_host,
                        "port": self.app_port
                    },
                "mail":
                    {
                        "login": self.mailer_login,
                        "server": self.mailer_server,
                        "code_ttl": self.code_ttl
                    }
            }
            with open(config_path, mode='w') as file:
                yaml.dump(default_config, file)
        self.config_logging()
        log = logging.getLogger("CONFIG")
        log.debug(f"LOG LEVEL {self.logging_level}")
        log.debug(f"REDIS {self.redis}")
        log.debug(f"DB PATH {self.db_path}")
        log.debug(f"APP HOST {self.app_host} PORT {self.app_port}")
        log.debug(f"MAILER SERVER {self.mailer_server} LOGIN {self.mailer_login}")
        log.debug(f"MAILER CODE TTL {self.code_ttl}")

    def set_config_parameter(self, config_parameter, config_file: dict, parameter_type: type, *parameter_names):
        if len(parameter_names) == 0:
            return
        inner_config = config_file
        for parameter_name in parameter_names:
            if not isinstance(inner_config, dict) or parameter_name not in inner_config.keys():
                return
            inner_config = inner_config[parameter_name]
        if not isinstance(inner_config, dict):
            self.__setattr__(config_parameter, parameter_type(inner_config))

    def config_logging(self):
        current_date = str(datetime.datetime.now().date())
        logs_path = os.path.join(os.getcwd(), 'logs')
        if not os.path.exists(logs_path):
            os.mkdir(logs_path)
        handler = logging.handlers.RotatingFileHandler(os.path.join(logs_path, f'{current_date}.log'), mode='a',
                                                       maxBytes=5_000_000, backupCount=1000)
        logger_handlers = [handler, logging.StreamHandler()]
        logging.basicConfig(format='%(asctime)s - %(name)21s %(levelname)-7s %(threadName)12s: %(message)s',
                            handlers=logger_handlers, level=logging.getLevelName(self.logging_level))
        logging.getLogger('werkzeug').setLevel(logging.ERROR)
