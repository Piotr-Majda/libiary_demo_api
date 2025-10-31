from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.books import BookRead, BookCreate, BookUpdate
from app.services.books import BookService

router = APIRouter()


def get_book_service(db: Session = Depends(get_db)):
    return BookService(session=db)


@router.get("/books", response_model=List[BookRead])
def get_books(service: BookService = Depends(get_book_service)):
    return service.get_all_books()


@router.post("/books", response_model=BookRead, status_code=201)
def create_book(book: BookCreate, service: BookService = Depends(get_book_service)):
    return service.create_book(book)


@router.delete("/books/{series_number}", status_code=204)
def delete_book(series_number: int, service: BookService = Depends(get_book_service)):
    service.delete_book(series_number)


@router.get("/books/{series_number}", response_model=BookRead)
def get_book(series_number: int, service: BookService = Depends(get_book_service)):
    return service.get_book(series_number)

@router.patch("/books/{series_number}", response_model=BookRead)
def update_book(series_number: int, update_request: BookUpdate, service: BookService = Depends(get_book_service)):
    if update_request.borrower_id is not None:
        return service.borrow_book(series_number, update_request.borrower_id)
    else:
        return service.return_book(series_number)
