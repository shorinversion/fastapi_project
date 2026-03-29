from typing import Annotated
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.configurations.settings import settings
from src.services.sellers import SellerService
from src.models.sellers import Seller

security = HTTPBearer()
DBSession = Annotated[AsyncSession, Depends(get_async_session)]

async def get_current_seller(
    token: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    session: DBSession
) -> Seller:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token.credentials, settings.secret_key, algorithms=[settings.algorithm])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except InvalidTokenError:
        raise credentials_exception
        
    seller = await SellerService(session).get_seller_by_email(email)
    if seller is None:
        raise credentials_exception
    return seller
