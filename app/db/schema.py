from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship, declarative_base


Base = declarative_base()


class Book(Base):
    __tablename__ = 'books'
    series_number = Column(Integer, primary_key=True, unique=True)
    title = Column(String(255), nullable=False)
    author = Column(String(255), nullable=False)
    status = Column(String(255), nullable=False)
    date_borrowed = Column(DateTime, nullable=True)
    borrower_id = Column(Integer, ForeignKey('borrowers.id'), nullable=True)
    borrower = relationship('Borrower', back_populates='books')
    

class Borrower(Base):
    __tablename__ = 'borrowers'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    books = relationship('Book', back_populates='borrower')
