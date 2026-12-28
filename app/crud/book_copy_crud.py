
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.book_copy import BookCopy


def get_book(db: Session, book_id: int):
    return db.get(Book, book_id)


def create_book_copy(db: Session, book_id: int):
    book_copy = BookCopy(
        book_id=book_id,
        status="Available"
    )

    db.add(book_copy)
    db.flush()

    return book_copy


def get_copies_by_book(db: Session, book_id: int):
    statement = (
        select(BookCopy)
        .where(BookCopy.book_id == book_id)
        .order_by(BookCopy.id)
    )

    return db.scalars(statement).all()


def get_copy_by_id(db: Session, copy_id: int):
    return db.get(BookCopy, copy_id)


def delete_copy(db: Session, book_copy: BookCopy):
    db.delete(book_copy)
    db.flush()
