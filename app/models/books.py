from datetime import datetime
from typing import Optional, Annotated, List
from pydantic import BaseModel


def validate_series_number(v):
        if not isinstance(v, int):
            raise ValueError("Series number must be an integer")
        if len(str(v)) != 6:
            raise ValueError("Series number must be a six-digit number")
        return v


BookSeriesNumber = Annotated[int, validate_series_number]


class BookCreate(BaseModel):
    series_number: BookSeriesNumber
    title: str
    author: str


class BookRead(BaseModel):
    series_number: int
    title: str
    author: str
    status: str
    date_borrowed: Optional[datetime] = None
    borrower_id: Optional[int] = None
    borrower: Optional["BorrowerRead"] = None


class BookUpdate(BaseModel):
    borrower_id: Optional[int] = None


class SimpleBookRead(BaseModel):
    series_number: int
    title: str


class BorrowerRead(BaseModel):
    id: int
    name: str
    books: List[SimpleBookRead]