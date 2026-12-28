
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User

from app.schemas.book_copy import (
    BookCopyCreate,
    BookCopyResponse
)

from app.services import book_copy_service
from app.rate_limiter.limiter import rate_limit


router = APIRouter(
    prefix="/copies",
    tags=["Book Copies"]
)


# 1. Add physical copies: Admin and Librarian
@router.post(
    "/{book_id}",
    response_model=list[BookCopyResponse],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit)]
)
def add_copies(
    book_id: int,
    data: BookCopyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Librarian")
    )
):
    if data.quantity < 1 or data.quantity > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Quantity must be between 1 and 100"
        )

    try:
        return book_copy_service.add_book_copies(
            db,
            book_id,
            data.quantity
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# 2. View copies of a book: Any authenticated user
@router.get(
    "/book/{book_id}",
    response_model=list[BookCopyResponse],
    dependencies=[Depends(rate_limit)]
)
def get_copies(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return book_copy_service.get_book_copies(
            db,
            book_id
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# 3. Delete an available copy: Admin and Librarian
@router.delete(
    "/{copy_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit)]
)
def delete_copy(
    copy_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Librarian")
    )
):
    try:
        book_copy_service.remove_book_copy(
            db,
            copy_id
        )

        return {
            "message": "Book copy deleted successfully"
        }

    except ValueError as e:
        message = str(e)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message == "Book copy not found"
                else status.HTTP_409_CONFLICT
            ),
            detail=message
        )
