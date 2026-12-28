
from fastapi import Depends, HTTPException, Request, status

from app.core.dependencies import get_current_user
from app.models.user import User

from app.rate_limiter.token_bucket import (
    consume_token,
    consume_login_token,
    consume_registration_token
)


def _enforce_limit(result):
    if not result["allowed"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={
                "Retry-After": str(max(1, result["retry_after"]))
            }
        )


def rate_limit(
    current_user: User = Depends(get_current_user)
):
    try:
        result = consume_token(current_user.id)
        _enforce_limit(result)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Rate limiter temporarily unavailable"
        )


def _get_client_ip(request: Request):
    if request.client:
        return request.client.host
    return "unknown"


def login_rate_limit(request: Request):
    try:
        result = consume_login_token(_get_client_ip(request))
        _enforce_limit(result)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Rate limiter temporarily unavailable"
        )


def registration_rate_limit(request: Request):
    try:
        result = consume_registration_token(_get_client_ip(request))
        _enforce_limit(result)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Rate limiter temporarily unavailable"
        )
