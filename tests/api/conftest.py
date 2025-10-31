import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.schema import Base, Borrower
from app.db.session import get_db
from app.main import app


@pytest.fixture(scope="function")
def engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    return engine


@pytest.fixture(scope="function")
def db(engine):
    # Use in-memory database for tests (faster and isolated)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    # Override get_db dependency to use test database
    def override_get_db():
        try:
            yield db
        finally:
            pass  # Don't close, db fixture handles cleanup

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    # Clean up override after test
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def create_books(client, request, engine):
    books = request.param
    if isinstance(books, dict):
        books = [books]
    for book in books:
        response = client.post(
            "/api/v1/books",
            json=book,
        )
        assert response.status_code == 201, response.json()
        assert all(item in response.json().items() for item in book.items())
    yield books
    
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

@pytest.fixture(scope="function")
def create_borrowers(db, request):
    parameters = request.param
    if isinstance(parameters, dict):
        parameters = [parameters]
    borrowers = []
    for parameter in parameters:
        borrower = Borrower(name=parameter["name"])
        db.add(borrower)
        borrowers.append(borrower)
    db.commit()  # Commit before yielding so borrowers exist in DB
    for borrower in borrowers:
        db.refresh(borrower)  # Refresh to get the ID from DB
    yield borrowers
    # Cleanup: delete borrowers (books will be cleaned by create_books fixture)
    try:
        for borrower in borrowers:
            if borrower.id:  # Only delete if borrower was persisted
                db.delete(borrower)
        db.commit()
    except Exception:
        db.rollback()  # Gracefully handle cleanup failures

@pytest.fixture(scope="function")
def clean_db(engine):
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)