
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User
from app.rate_limiter.limiter import rate_limit

from app.schemas.book import (
    BookCreate,
    BookUpdate,
    BookResponse
)

from app.services import book_service


router = APIRouter(
    prefix="/books",
    tags=["Books"]
)


# 1. Create book: Admin and Librarian only
@router.post(
    "/",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit)]
)
def create_book(
    book: BookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Librarian")
    )
):
    try:
        return book_service.create_book(
            db,
            book.title,
            book.author,
            book.isbn,
            book.category
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


# 2. Get all books: Any authenticated user
@router.get(
    "/",
    response_model=list[BookResponse],
    dependencies=[Depends(rate_limit)]
)
def get_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return book_service.get_all_books(db)


# 3. Get book by ID: Any authenticated user
@router.get(
    "/{book_id}",
    response_model=BookResponse,
    dependencies=[Depends(rate_limit)]
)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return book_service.get_book(db, book_id)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# 4. Update book: Admin and Librarian only
@router.put(
    "/{book_id}",
    response_model=BookResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit)]
)
def update_book(
    book_id: int,
    book: BookUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Librarian")
    )
):
    try:
        return book_service.update_book(
            db,
            book_id,
            book.title,
            book.author,
            book.category
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# 5. Delete book: Admin only
@router.delete(
    "/{book_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit)]
)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin")
    )
):
    try:
        book_service.delete_book(db, book_id)

        return {
            "message": "Book deleted successfully"
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
