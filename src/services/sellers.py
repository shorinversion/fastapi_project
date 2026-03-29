__all__ = ["SellerService"]

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.sellers import Seller
from src.schemas.sellers import IncomingSeller, UpdateSeller
from src.services.auth import get_password_hash


class SellerService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_seller(self, seller: IncomingSeller) -> Seller:
        new_seller = Seller(
            **{
                "first_name": seller.first_name,
                "last_name": seller.last_name,
                "e_mail": seller.e_mail,
                "password": get_password_hash(seller.password),
            }
        )
        self.session.add(new_seller)
        await self.session.flush()
        return new_seller

    async def get_seller_by_email(self, email: str) -> Seller | None:
        query = select(Seller).where(Seller.e_mail == email)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_all_sellers(self) -> list[Seller]:
        query = select(Seller)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_seller_by_id(self, seller_id: int) -> Seller | None:
        query = (
            select(Seller)
            .options(selectinload(Seller.books))
            .where(Seller.id == seller_id)
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def update_seller(
        self, seller_id: int, seller_data: UpdateSeller
    ) -> Seller | None:
        if seller := await self.session.get(Seller, seller_id):
            seller.first_name = seller_data.first_name
            seller.last_name = seller_data.last_name
            seller.e_mail = seller_data.e_mail
            await self.session.flush()
            return seller
        return None

    async def delete_seller(self, seller_id: int) -> bool:
        if seller := await self.session.get(Seller, seller_id):
            await self.session.delete(seller)
            await self.session.flush()
            return True
        return False
