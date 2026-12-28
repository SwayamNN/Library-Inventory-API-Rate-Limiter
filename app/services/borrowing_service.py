
from datetime import datetime

from sqlalchemy.orm import Session

from app.crud import borrowing_crud
from app.models.borrow_record import BorrowRecord


def borrow_book(db: Session, user_id: int, book_id: int):

    try:
        book = borrowing_crud.get_book(db, book_id)

        if not book:
            raise ValueError("Book not found")

        book_copy = borrowing_crud.get_available_copy(
            db, book_id
        )

        if not book_copy:
            raise ValueError("No available copies of this book")

        book_copy.status = "Borrowed"

        record = BorrowRecord(
            user_id=user_id,
            copy_id=book_copy.id
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record

    except Exception:
        db.rollback()
        raise



def return_book(
    db: Session,
    user_id: int,
    record_id: int,
    can_return_any: bool = False
):
    try:
        record = borrowing_crud.get_borrow_record_for_update(
            db, record_id
        )

        if not record:
            raise ValueError("Borrowing record not found")

        if not can_return_any and record.user_id != user_id:
            raise PermissionError(
                "You cannot return another user's book"
            )

        if record.returned_at is not None:
            raise ValueError("Book has already been returned")

        book_copy = borrowing_crud.get_copy_for_update(
            db, record.copy_id
        )

        if not book_copy:
            raise ValueError("Book copy not found")

        record.returned_at = datetime.utcnow()
        book_copy.status = "Available"

        db.commit()
        db.refresh(record)

        return record

    except Exception:
        db.rollback()
        raise

def get_my_borrow_records(db: Session, user_id: int):
    return borrowing_crud.get_user_borrow_records(
        db, user_id
    )


def get_all_borrow_records(db: Session):
    return borrowing_crud.get_all_borrow_records(db)
