
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.book_copy import BookCopy
from app.models.borrow_record import BorrowRecord


def get_book(db: Session, book_id: int):
    return db.get(Book, book_id)


def get_available_copy(db: Session, book_id: int):
    statement = (
        select(BookCopy)
        .where(
            BookCopy.book_id == book_id,
            BookCopy.status == "Available"
        )
        .order_by(BookCopy.id)
        .limit(1)
        .with_for_update()
    )

    return db.scalar(statement)


def get_borrow_record_for_update(db: Session, record_id: int):
    statement = (
        select(BorrowRecord)
        .where(BorrowRecord.id == record_id)
        .with_for_update()
    )

    return db.scalar(statement)


def get_copy_for_update(db: Session, copy_id: int):
    statement = (
        select(BookCopy)
        .where(BookCopy.id == copy_id)
        .with_for_update()
    )

    return db.scalar(statement)


def get_user_borrow_records(db: Session, user_id: int):
    statement = (
        select(BorrowRecord)
        .where(BorrowRecord.user_id == user_id)
        .order_by(BorrowRecord.borrowed_at.desc())
    )

    return db.scalars(statement).all()


def get_all_borrow_records(db: Session):
    statement = (
        select(BorrowRecord)
        .order_by(BorrowRecord.borrowed_at.desc())
    )

    return db.scalars(statement).all()
