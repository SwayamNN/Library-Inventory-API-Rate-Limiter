
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud import user_crud

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.models.role import Role
from app.models.user_role import UserRole


def register_user(
    db: Session,
    name: str,
    email: str,
    password: str
):
    # Check whether email already exists
    existing_user = user_crud.get_user_by_email(db, email)

    if existing_user:
        raise ValueError("Email is already registered")

    # Hash password
    hashed_password = hash_password(password)

    # Create user
    user = user_crud.create_user(
        db,
        name,
        email,
        hashed_password
    )

    # Find Student role
    student_role = db.scalar(
        select(Role).where(Role.name == "Student")
    )

    if not student_role:
        raise ValueError("Student role is not configured")

    # Assign Student role
    user_role = UserRole(
        user_id=user.id,
        role_id=student_role.id
    )

    db.add(user_role)
    db.commit()

    return user


def login_user(
    db: Session,
    email: str,
    password: str
):
    # Find user
    user = user_crud.get_user_by_email(db, email)

    if not user:
        raise ValueError("Invalid email or password")

    # Verify password
    if not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")

    # Generate JWT
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
