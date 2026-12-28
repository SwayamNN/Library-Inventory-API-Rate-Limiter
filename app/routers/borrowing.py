
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User
from app.rate_limiter.limiter import rate_limit

from app.schemas.borrowing import BorrowRecordResponse
from app.services import borrowing_service


router = APIRouter(
    prefix="/borrowing",
    tags=["Borrowing"]
)


# 1. Borrow a book: Authenticated users
@router.post(
    "/borrow/{book_id}",
    response_model=BorrowRecordResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit)]
)
def borrow_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Student", "Librarian", "Admin")
    )
):
    try:
        return borrowing_service.borrow_book(
            db,
            current_user.id,
            book_id
        )

    except ValueError as e:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if str(e) == "Book not found"
                else status.HTTP_409_CONFLICT
            ),
            detail=str(e)
        )


# 2. Return a book: Authenticated users
@router.post(
    "/return/{record_id}",
    response_model=BorrowRecordResponse,
    dependencies=[Depends(rate_limit)]
)
def return_book(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Student", "Librarian", "Admin")
    )
):
    try:
        return borrowing_service.return_book(
            db,
            current_user.id,
            record_id
        )

    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )

    except ValueError as e:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if str(e) in (
                    "Borrowing record not found",
                    "Book copy not found"
                )
                else status.HTTP_409_CONFLICT
            ),
            detail=str(e)
        )


# 3. View own borrowing history: Authenticated users
@router.get(
    "/my-records",
    response_model=list[BorrowRecordResponse],
    dependencies=[Depends(rate_limit)]
)
def get_my_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return borrowing_service.get_my_borrow_records(
        db,
        current_user.id
    )


# 4. View all borrowing records: Admin and Librarian
@router.get(
    "/records",
    response_model=list[BorrowRecordResponse],
    dependencies=[Depends(rate_limit)]
)
def get_all_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Librarian")
    )
):
    return borrowing_service.get_all_borrow_records(db)
