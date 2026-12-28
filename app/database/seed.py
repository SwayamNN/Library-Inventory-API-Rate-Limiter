
from sqlalchemy import select
from app.database.connection import SessionLocal
from app.models.role import Role


def seed_roles():
    roles = ["Admin", "Librarian", "Student"]

    db = SessionLocal()

    try:
        for role_name in roles:
            existing_role = db.scalar(
                select(Role).where(Role.name == role_name)
            )

            if not existing_role:
                db.add(Role(name=role_name))

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
