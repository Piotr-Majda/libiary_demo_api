"""Database seed data for development and testing.

This module provides seed data functions that are idempotent -
they can be run multiple times safely without creating duplicates.
"""
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.db.schema import Book, Borrower


def seed_borrowers(session: Session) -> list[Borrower]:
    """Create borrowers if they don't exist. Returns created borrowers."""
    borrowers_data = [
        {"id": 1, "name": "John Smith"},
        {"id": 2, "name": "Alice Johnson"},
        {"id": 3, "name": "Bob Williams"},
    ]

    existing_borrowers = {
        b.id: b for b in session.query(Borrower).filter(Borrower.id.in_([b["id"] for b in borrowers_data])).all()
    }

    created_borrowers = []
    for data in borrowers_data:
        if data["id"] not in existing_borrowers:
            borrower = Borrower(**data)
            session.add(borrower)
            created_borrowers.append(borrower)
        else:
            created_borrowers.append(existing_borrowers[data["id"]])

    return created_borrowers


def seed_books(session: Session, borrowers: list[Borrower]) -> list[Book]:
    """Create books if they don't exist. Returns created books."""
    books_data = [
        {"series_number": 100001, "title": "Clean Code", "author": "Robert C. Martin", "borrower_id": None},
        {"series_number": 100002, "title": "Design Patterns", "author": "Gang of Four", "borrower_id": 1},
        {"series_number": 100003, "title": "Domain-Driven Design", "author": "Eric Evans", "borrower_id": None},
        {"series_number": 100004, "title": "The Pragmatic Programmer", "author": "Andrew Hunt", "borrower_id": 2},
        {"series_number": 100005, "title": "Refactoring", "author": "Martin Fowler", "borrower_id": 1},
        {"series_number": 100006, "title": "Test Driven Development", "author": "Kent Beck", "borrower_id": None},
        {"series_number": 100007, "title": "You Don't Know JS", "author": "Kyle Simpson", "borrower_id": 3},
        {"series_number": 100008, "title": "Python Tricks", "author": "Dan Bader", "borrower_id": None},
        {"series_number": 100009, "title": "Fluent Python", "author": "Luciano Ramalho", "borrower_id": 2},
        {"series_number": 100010, "title": "Effective Python", "author": "Brett Slatkin", "borrower_id": None},
    ]

    # Validate borrower IDs exist
    borrower_ids = {b.id for b in borrowers}
    for data in books_data:
        if data["borrower_id"] is not None and data["borrower_id"] not in borrower_ids:
            raise ValueError(
                f"Borrower ID {data['borrower_id']} not found for book {data['series_number']}"
            )

    existing_series_numbers = {
        b.series_number
        for b in session.query(Book).filter(
            Book.series_number.in_([b["series_number"] for b in books_data])
        ).all()
    }

    created_books = []
    now = datetime.now(timezone.utc)

    for data in books_data:
        if data["series_number"] not in existing_series_numbers:
            # Determine status and date_borrowed based on borrower_id
            status = "check out" if data["borrower_id"] else "available"
            date_borrowed = now if data["borrower_id"] else None

            book = Book(
                series_number=data["series_number"],
                title=data["title"],
                author=data["author"],
                status=status,
                borrower_id=data["borrower_id"],
                date_borrowed=date_borrowed,
            )
            session.add(book)
            created_books.append(book)
        else:
            existing_book = session.query(Book).filter(Book.series_number == data["series_number"]).first()
            created_books.append(existing_book)

    return created_books


def seed_database(session: Session) -> dict:
    """Main seed function. Creates borrowers and books."""
    existing_borrower_count = session.query(Borrower).count()
    existing_book_count = session.query(Book).count()

    borrowers = seed_borrowers(session)
    session.flush()  # Ensure borrowers are available for foreign key

    books = seed_books(session, borrowers)
    session.commit()

    new_borrowers = session.query(Borrower).count() - existing_borrower_count
    new_books = session.query(Book).count() - existing_book_count

    return {
        "borrowers_created": new_borrowers,
        "books_created": new_books,
        "total_borrowers": session.query(Borrower).count(),
        "total_books": session.query(Book).count(),
    }
