from datetime import datetime
import pytest


books =[
    {"series_number": 123456, "title": "Test Book", "author": "Test Author"}, 
    {"series_number": 123457, "title": "Test Book 2", "author": "Test Author 2"},
    {"series_number": 123458, "title": "Test Book 3", "author": "Test Author 3"},
]

def test_create_book(client, clean_db):
    response = client.post(
        "/api/v1/books",
        json=books[0],
    )
    assert response.status_code == 201
    assert response.json()["series_number"] == books[0]["series_number"]
    assert response.json()["title"] == books[0]["title"]
    assert response.json()["author"] == books[0]["author"]
    assert response.json()["status"] == "available"
    assert response.json()["date_borrowed"] is None
    assert response.json()["borrower_id"] is None
    

def test_create_same_series_number_book(client, clean_db):
    response = client.post(
        "/api/v1/books",
        json=books[0],
    )
    assert response.status_code == 201
    response = client.post(
        "/api/v1/books",
        json=books[0],
    )
    assert response.status_code == 400
    assert response.json() == {"detail": f"Series number {books[0]['series_number']} already exists"}


@pytest.mark.parametrize("create_books", [
    books[0],
], indirect=True)
def test_delete_book(client, create_books):
    response = client.delete(f"/api/v1/books/{books[0]['series_number']}")
    assert response.status_code == 204


def test_delete_not_found_book(client, clean_db):
    response = client.delete(f"/api/v1/books/{books[0]['series_number']}")
    assert response.status_code == 400
    assert response.json() == {"detail": f"Book with series number {books[0]['series_number']} not found"}


@pytest.mark.parametrize("create_books", [
    books,
], indirect=True)
def test_get_books(client, create_books):
    response = client.get("/api/v1/books")
    assert response.status_code == 200
    data = response.json()
    for book in books:
        assert any(all(item in d.items() for item in book.items()) for d in data)


@pytest.mark.parametrize("create_books", [
    books[0],
], indirect=True)
def test_get_book(client, create_books):
    response = client.get(f"/api/v1/books/{create_books[0]['series_number']}")
    assert response.status_code == 200
    assert response.json()["series_number"] == create_books[0]["series_number"]
    assert response.json()["title"] == create_books[0]["title"]
    assert response.json()["author"] == create_books[0]["author"]
    assert response.json()["status"] == "available"
    assert response.json()["date_borrowed"] is None
    assert response.json()["borrower_id"] is None


def test_get_not_found_book(client, clean_db):
    response = client.get(f"/api/v1/books/{books[0]['series_number']}")
    assert response.status_code == 400
    assert response.json() == {"detail": f"Book with series number {books[0]['series_number']} not found"}


@pytest.mark.parametrize("create_books", [
    books[0],
], indirect=True)
@pytest.mark.parametrize("create_borrowers", [
    {"name": "Test Borrower"},
], indirect=True)
def test_borrow_book(client, create_books, create_borrowers):
    borrower_id = create_borrowers[0].id  # Use actual borrower ID from fixture
    response = client.patch(
        f"/api/v1/books/{create_books[0]['series_number']}",
        json={"borrower_id": borrower_id},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "check out"
    assert response.json()["date_borrowed"] is not None
    assert response.json()["borrower_id"] == borrower_id


@pytest.mark.parametrize("create_books", [
    books[0],
], indirect=True)
def test_return_book(client, create_books):
    response = client.patch(
        f"/api/v1/books/{create_books[0]['series_number']}",
        json={"borrower_id": None},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "available"
    assert response.json()["date_borrowed"] is None
    assert response.json()["borrower_id"] is None
