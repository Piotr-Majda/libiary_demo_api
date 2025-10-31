from datetime import datetime, timezone
from sqlalchemy.orm import Session
from typing import List
from app.models.books import BookRead, BookCreate
from app.db.schema import Book, Borrower
from sqlalchemy.exc import IntegrityError


class BookService:
    def __init__(self, session: Session):
        self.session = session
        
    def get_all_books(self) -> List[BookRead]:
        return [BookRead.model_validate(book, from_attributes=True) for book in self.session.query(Book).all()]
    
    def create_book(self, book: BookCreate) -> BookRead:
        try:
            book = Book(**book.model_dump(), status="available", date_borrowed=None, borrower_id=None)
            self.session.add(book)
            self.session.commit()
            self.session.refresh(book)
            return BookRead.model_validate(book, from_attributes=True)
        except IntegrityError as e:
            self.session.rollback()
            raise ValueError(f"Series number {book.series_number} already exists")
        
    def delete_book(self, series_number: int) -> None:
        book = self.session.query(Book).filter(Book.series_number == series_number).first()
        if not book:
            raise ValueError(f"Book with series number {series_number} not found")
        self.session.delete(book)
        self.session.commit()
        
    def get_book(self, series_number: int) -> BookRead:
        book = self.session.query(Book).filter(Book.series_number == series_number).first()
        if not book:
            raise ValueError(f"Book with series number {series_number} not found")
        return BookRead.model_validate(book, from_attributes=True)

    def borrow_book(self, series_number: int, borrower_id: int) -> BookRead:
        db_book = self.session.query(Book).filter(Book.series_number == series_number).first()
        if not db_book:
            raise ValueError(f"Book with series number {series_number} not found")
        db_book.status = "check out"
        db_book.date_borrowed = datetime.now(timezone.utc)
        db_book.borrower_id = borrower_id
        db_book.borrower = self.session.query(Borrower).filter(Borrower.id == borrower_id).first()
        if not db_book.borrower:
            raise ValueError(f"Borrower with ID {borrower_id} not found")
        self.session.commit()
        self.session.refresh(db_book)
        return BookRead.model_validate(db_book, from_attributes=True)
    
    def return_book(self, series_number: int) -> BookRead:
        db_book = self.session.query(Book).filter(Book.series_number == series_number).first()
        if not db_book:
            raise ValueError(f"Book with series number {series_number} not found")
        db_book.status = "available"
        db_book.date_borrowed = None
        db_book.borrower_id = None
        db_book.borrower = None
        self.session.commit()
        self.session.refresh(db_book)
        return BookRead.model_validate(db_book, from_attributes=True)
