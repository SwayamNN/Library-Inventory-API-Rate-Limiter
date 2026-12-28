
from pydantic import BaseModel, ConfigDict


class BookCopyCreate(BaseModel):
    quantity: int = 1


class BookCopyResponse(BaseModel):
    id: int
    book_id: int
    status: str

    model_config = ConfigDict(from_attributes=True)
