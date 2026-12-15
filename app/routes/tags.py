from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.abstract_app import AbstractApp
from app.defaults import ok, not_found, not_available, forbidden
from db.exceptions import TagNotFound, NoAvailableTag
from db.exceptions.no_access import NoAccess


def init(source: AbstractApp):
    @source.app.post('/register', tags=['Tags'])
    @source.limiter.limit("10/minute")
    def register(request: Request, tag_id: str, device_id: str, taken_by: int):
        try:
            available_tag = source.db.tags_schema.find_available_tag(tag_id)
        except TagNotFound:
            source.log.warning(f"Tag {tag_id} is not found")
            return JSONResponse({"msg": f"Tag {tag_id} is not found"}, status_code=not_found)
        except NoAvailableTag:
            source.log.info(f"Tag {tag_id} is not available")
            return JSONResponse({"msg": f"Tag {tag_id} is not available"}, status_code=not_available)
        try:
            source.db.tags_schema.register_tag_device(available_tag.id, device_id, taken_by)
        except IntegrityError as i:
            source.log.warning(f"There is no user with id {taken_by}")
            return JSONResponse({"msg": f"There is no user with id {taken_by}"}, status_code=not_found)
        return JSONResponse({"msg": f"Tag {available_tag.tag_id} with id {available_tag.id} registered"},
                            status_code=ok)

    @source.app.post('/release', tags=['Tags'])
    @source.limiter.limit("10/minute")
    def release(request: Request, tag_id: str, device_id: str, taken_by: int):
        try:
            source.db.tags_schema.release_tag_device(tag_id, device_id, taken_by)
        except TagNotFound:
            source.log.warning(f"Device {device_id} with tag {tag_id} is not found")
            return JSONResponse({"msg": f"Tag {tag_id} is not found"}, status_code=not_found)
        except NoAccess:
            source.log.warning(f"User {taken_by} has no access for device {device_id} with tag {tag_id}")
            return JSONResponse({"msg": f"User {taken_by} has no access for tag {tag_id}"}, status_code=forbidden)
        return JSONResponse({"msg": f"Device {device_id} with tag {tag_id} was released by {taken_by}"}, status_code=ok)
