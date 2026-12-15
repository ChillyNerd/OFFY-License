from utils.config import Config
from app.server import ApplicationServer
import logging
import uvicorn


config = Config()
server = ApplicationServer(config)
log = logging.getLogger('Main')
log.info('Application Server Initialized')
uvicorn.run(server.app, host=config.app_host, port=config.app_port)
log.info('Application Server Stopped')