
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book


# CREATE: Add a new book
def create_book(
    db: Session,
    title: str,
    author: str,
    isbn: str,
    category: str
):
    book = Book(
        title=title,
        author=author,
        isbn=isbn,
        category=category
    )

    db.add(book)
    db.commit()
    db.refresh(book)

    return book


# READ: Get a book using its ID
def get_book_by_id(db: Session, book_id: int):
    return db.get(Book, book_id)


# READ: Get a book using its ISBN
def get_book_by_isbn(db: Session, isbn: str):
    statement = select(Book).where(Book.isbn == isbn)

    return db.scalar(statement)


# READ: Get all books
def get_all_books(db: Session, skip: int = 0, limit: int = 20):
    statement = (
        select(Book)
        .offset(skip)
        .limit(limit)
        .order_by(Book.id)
    )

    return db.scalars(statement).all()


# UPDATE: Update book details
def update_book(
    db: Session,
    book: Book,
    title: str,
    author: str,
    category: str
):
    book.title = title
    book.author = author
    book.category = category

    db.commit()
    db.refresh(book)

    return book


# DELETE: Delete a book
def delete_book(db: Session, book: Book):
    db.delete(book)
    db.commit()
