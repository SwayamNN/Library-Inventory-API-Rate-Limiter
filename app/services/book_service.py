
from sqlalchemy.orm import Session

from app.crud import book_crud


# CREATE: Add a new book
def create_book(
    db: Session,
    title: str,
    author: str,
    isbn: str,
    category: str
):
    # Check whether the ISBN already exists
    existing_book = book_crud.get_book_by_isbn(db, isbn)

    if existing_book:
        raise ValueError("A book with this ISBN already exists")

    return book_crud.create_book(
        db, title, author, isbn, category
    )


# READ: Get a book by ID
def get_book(db: Session, book_id: int):
    book = book_crud.get_book_by_id(db, book_id)

    if not book:
        raise ValueError("Book not found")

    return book


# READ: Get all books
def get_all_books(db: Session, skip: int = 0, limit: int = 20):
    return book_crud.get_all_books(db, skip, limit)


# UPDATE: Update book details
def update_book(
    db: Session,
    book_id: int,
    title: str,
    author: str,
    category: str
):
    book = get_book(db, book_id)

    return book_crud.update_book(
        db, book, title, author, category
    )


# DELETE: Delete a book
def delete_book(db: Session, book_id: int):
    book = get_book(db, book_id)

    book_crud.delete_book(db, book)

    return {"message": "Book deleted successfully"}
