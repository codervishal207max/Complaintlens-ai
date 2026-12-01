import json
from functools import lru_cache
from typing import Annotated

import firebase_admin
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from firebase_admin import auth, credentials, exceptions

from app.core.config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache(maxsize=1)
def _firebase_app() -> firebase_admin.App:
    raw_credentials = get_settings().firebase_service_account_json
    if not raw_credentials:
        raise HTTPException(status_code=503, detail="Firebase authentication is not configured on the server")
    try:
        service_account = json.loads(raw_credentials)
        credential = credentials.Certificate(service_account)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="Firebase server credentials are invalid") from exc

    try:
        return firebase_admin.get_app("complaintlens")
    except ValueError:
        return firebase_admin.initialize_app(credential, name="complaintlens")


def require_current_user(
    credentials_header: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)] = None,
) -> dict:
    if not credentials_header:
        raise HTTPException(status_code=401, detail="Sign in is required", headers={"WWW-Authenticate": "Bearer"})

    try:
        claims = auth.verify_id_token(credentials_header.credentials, app=_firebase_app())
    except auth.CertificateFetchError as exc:
        raise HTTPException(status_code=503, detail="Unable to verify sign-in right now; try again shortly") from exc
    except exceptions.FirebaseError as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired authentication token",
                            headers={"WWW-Authenticate": "Bearer"}) from exc

    if claims.get("email_verified") is not True:
        raise HTTPException(status_code=403, detail="Verify your email address before using ComplaintLens AI")
    return claims


def require_admin_user(
    current_user: Annotated[dict, Depends(require_current_user)],
) -> dict:
    if current_user.get("uid") not in get_settings().firebase_admin_uid_set:
        raise HTTPException(status_code=403, detail="Administrator access is required for shared workspace changes")
    return current_user
