import pytest
from fastapi import status

API_V1_URL_PREFIX = "/api/v1/seller"


@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "Ivan",
        "last_name": "Ivanov",
        "e_mail": "ivan@example.com",
        "password": "strongpassword123",
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX}", json=data)

    assert response.status_code == status.HTTP_201_CREATED

    result_data = response.json()
    assert "id" in result_data
    assert "password" not in result_data
    assert result_data["first_name"] == "Ivan"
    assert result_data["last_name"] == "Ivanov"
    assert result_data["e_mail"] == "ivan@example.com"


@pytest.mark.asyncio()
async def test_get_sellers(async_client, sample_seller):
    response = await async_client.get(f"{API_V1_URL_PREFIX}")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "sellers" in data
    assert len(data["sellers"]) > 0
    assert "password" not in data["sellers"][0]


@pytest.mark.asyncio()
async def test_get_single_seller_with_books(
    async_client, sample_seller, db_session, auth_headers
):
    # Добавим книгу продавцу
    from src.models import Book

    book = Book(
        author="Pushkin",
        title="Eugeny Onegin",
        year=2001,
        pages=104,
        seller_id=sample_seller.id,
    )
    db_session.add(book)
    await db_session.flush()

    response = await async_client.get(
        f"{API_V1_URL_PREFIX}/{sample_seller.id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["first_name"] == sample_seller.first_name
    assert "password" not in data
    assert "books" in data
    assert len(data["books"]) == 1
    assert data["books"][0]["title"] == "Eugeny Onegin"


@pytest.mark.asyncio()
async def test_update_seller(async_client, sample_seller):
    update_data = {
        "first_name": "Petr",
        "last_name": "Petrov",
        "e_mail": "petr@example.com",
    }
    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{sample_seller.id}", json=update_data
    )
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["first_name"] == "Petr"
    assert data["last_name"] == "Petrov"


@pytest.mark.asyncio()
async def test_delete_seller(async_client, sample_seller, db_session, auth_headers):
    # Добавим книгу продавцу, чтобы проверить каскадное удаление
    from src.models import Book
    from sqlalchemy import select

    book = Book(
        author="Pushkin",
        title="Eugeny Onegin",
        year=2001,
        pages=104,
        seller_id=sample_seller.id,
    )
    db_session.add(book)
    await db_session.flush()
    book_id = book.id

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{sample_seller.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    # Проверяем, что продавец удален из БД
    from src.models import Seller

    deleted_seller = await db_session.get(Seller, sample_seller.id)
    assert deleted_seller is None

    # Проверяем, что книга тоже удалена
    query = select(Book).where(Book.id == book_id)
    result = await db_session.execute(query)
    deleted_book = result.scalars().first()
    assert deleted_book is None
