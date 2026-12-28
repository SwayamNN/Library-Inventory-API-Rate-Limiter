
from sqlalchemy.orm import Session

from app.crud import book_copy_crud


def add_book_copies(db: Session, book_id: int, quantity: int):

    try:
        book = book_copy_crud.get_book(db, book_id)

        if not book:
            raise ValueError("Book not found")

        copies = []

        for _ in range(quantity):
            copy = book_copy_crud.create_book_copy(
                db, book_id
            )
            copies.append(copy)

        db.commit()

        for copy in copies:
            db.refresh(copy)

        return copies

    except Exception:
        db.rollback()
        raise


def get_book_copies(db: Session, book_id: int):

    book = book_copy_crud.get_book(db, book_id)

    if not book:
        raise ValueError("Book not found")

    return book_copy_crud.get_copies_by_book(
        db, book_id
    )


def remove_book_copy(db: Session, copy_id: int):

    try:
        copy = book_copy_crud.get_copy_by_id(
            db, copy_id
        )

        if not copy:
            raise ValueError("Book copy not found")

        if copy.status != "Available":
            raise ValueError(
                "Cannot delete a borrowed book copy"
            )

        book_copy_crud.delete_copy(db, copy)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
