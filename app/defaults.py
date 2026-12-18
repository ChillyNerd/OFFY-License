from fastapi import status as http_status

ok = http_status.HTTP_200_OK

client_error = http_status.HTTP_400_BAD_REQUEST
unauthorized = http_status.HTTP_401_UNAUTHORIZED
forbidden = http_status.HTTP_403_FORBIDDEN
not_found = http_status.HTTP_404_NOT_FOUND
not_available = http_status.HTTP_409_CONFLICT
too_many_requests = http_status.HTTP_429_TOO_MANY_REQUESTS

error = http_status.HTTP_500_INTERNAL_SERVER_ERROR
