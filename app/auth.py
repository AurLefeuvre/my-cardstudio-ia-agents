from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.settings import settings

security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Verify the authorization token."""
    if credentials.credentials.strip() != settings.api_card_assistant_token.strip():
        raise HTTPException(status_code=401, detail="Invalid authentication token")

    return credentials.credentials
