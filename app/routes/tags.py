from fastapi import Request, Depends
from fastapi.responses import JSONResponse

from app.abstract_app import AbstractApp
from app.defaults import ok, not_found, not_available, forbidden, client_error
from app.models.register import RegisterData
from app.models.release import ReleaseData
from db.exceptions import TagNotFound, NoAvailableTag
from db.exceptions.no_access import NoAccess
from db.exceptions.tag_registered import TagRegistered
from db.exceptions.user_not_found import UserNotFound


def init(source: AbstractApp):
    @source.app.post('/tag/register', tags=['Tags'])
    @source.limiter.limit("10/minute")
    def register(request: Request, register_data: RegisterData, email: str = Depends(source.current_user)):
        try:
            available_tag = source.db.tags_schema.find_available_tag(register_data.tag_id, register_data.device_id, email)
        except TagNotFound:
            source.log.warning(f"Tag {register_data.tag_id} is not found")
            return JSONResponse({"msg": f"Tag {register_data.tag_id} is not found"}, status_code=client_error)
        except NoAvailableTag:
            source.log.info(f"Tag {register_data.tag_id} is not available")
            return JSONResponse({"msg": f"Tag {register_data.tag_id} is not available"}, status_code=not_available)
        except TagRegistered:
            source.log.info(f"Tag {register_data.tag_id} is already registered with device {register_data.device_id}")
            return JSONResponse({"msg": f"Tag {register_data.tag_id} is already registered with device {register_data.device_id}"}, status_code=ok)
        except UserNotFound:
            source.log.error(f"There is no user with email {email}")
            return JSONResponse({"msg": f"There is no user with email {email}"}, status_code=not_found)
        try:
            source.db.tags_schema.register_tag_device(available_tag.id, register_data.device_id, email)
        except UserNotFound:
            source.log.error(f"There is no user with email {email}")
            return JSONResponse({"msg": f"There is no user with email {email}"}, status_code=not_found)
        return JSONResponse({"msg": f"Tag {available_tag.tag_id} with id {available_tag.id} registered on {email}"}, status_code=ok)

    @source.app.post('/tag/release', tags=['Tags'])
    @source.limiter.limit("10/minute")
    def release(request: Request, release_data: ReleaseData, email: str = Depends(source.current_user)):
        try:
            source.db.tags_schema.release_tag_device(release_data.tag_id, release_data.device_id, email)
        except TagNotFound:
            source.log.warning(f"Device {release_data.device_id} with tag {release_data.tag_id} is not found")
            return JSONResponse({"msg": f"Device {release_data.device_id} with tag {release_data.tag_id} is not found"}, status_code=client_error)
        except NoAccess:
            source.log.warning(f"User {email} has no access for device {release_data.device_id} with tag {release_data.tag_id}")
            return JSONResponse({"msg": f"User {email} has no access for device {release_data.device_id} with tag {release_data.tag_id}"}, status_code=forbidden)
        except UserNotFound:
            source.log.error(f"There is no user with email {email}")
            return JSONResponse({"msg": f"There is no user with email {email}"}, status_code=not_found)
        return JSONResponse({"msg": f"Device {release_data.device_id} with tag {release_data.tag_id} was released by {email}"}, status_code=ok)
