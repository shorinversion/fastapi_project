from pydantic import BaseModel, Field

from .books import ReturnedBook

__all__ = [
    "BaseSeller",
    "IncomingSeller",
    "ReturnedSeller",
    "ReturnedSellerWithBooks",
    "UpdateSeller",
    "ReturnedAllSellers",
]


class BaseSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: str


class IncomingSeller(BaseSeller):
    password: str


class ReturnedSeller(BaseSeller):
    id: int


class ReturnedSellerWithBooks(ReturnedSeller):
    books: list[ReturnedBook]


class UpdateSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: str


class ReturnedAllSellers(BaseModel):
    sellers: list[ReturnedSeller]
