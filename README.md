# Library

## Description

API serves books status for rent. It allows to add, remove, track, update state of books by a library.

## Features

- Add new book
- Remove Book
- Get list of all books
- Update state of book [rent / free]

## Installation

### Requirements

- python = ">=3.13"
- uv
- uvicorn

### Install dependencies

uv sync

### Seed Database (Optional)

To populate the database with sample data (3 borrowers and 10 books):

```bash
# Local development
uv run python scripts/seed_db.py

# Or in Docker container
docker-compose exec app uv run python scripts/seed_db.py
```

## Usage

API run local docker: docker-compose up
API access: http://localhost:8000
API Documentation: http://localhost:8000/docs
API run local: uvicorn app.main:app --reload

## API Endpoints

**Base URL:** `/api/v1`

GET /api/v1/books
POST /api/v1/books

```json
{
  "series_number": 123456,
  "title": "value",
  "author": "value"
}
```

DELETE /api/v1/books/{series_number}
PATCH /api/v1/books/{series_number}

```json
{
  "borrower_id": 1
}
```

**Note:**

- Set `borrower_id` to a number to borrow the book (status becomes "check out")
- Set `borrower_id` to `null` to return the book (status becomes "available")

## Data Models

### Book

- Series Number [unique six-digit integer (e.g., 123456)]
- Title
- Author
- Status ["check out" / "available"]
- Date Borrowed (datetime, null when available)
- Borrower id (integer ID referencing borrowers.id, null when available)

### Borrower Model

- id
- Name
- Books [list of borrowed books]
