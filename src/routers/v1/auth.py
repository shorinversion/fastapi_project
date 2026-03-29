from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.schemas.auth import TokenRequest, TokenResponse
from src.services.sellers import SellerService
from src.services.auth import verify_password, create_access_token

auth_router = APIRouter(prefix="/token", tags=["auth"])
DBSession = Annotated[AsyncSession, Depends(get_async_session)]

@auth_router.post("", response_model=TokenResponse)
async def login_for_access_token(form_data: TokenRequest, session: DBSession):
    seller = await SellerService(session).get_seller_by_email(form_data.email)
    if not seller or not verify_password(form_data.password, seller.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": seller.e_mail})
    return {"access_token": access_token, "token_type": "bearer"}
