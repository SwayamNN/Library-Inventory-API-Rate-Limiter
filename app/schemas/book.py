
from pydantic import BaseModel, Field


# Schema for creating a book
class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=150)
    isbn: str = Field(min_length=10, max_length=13)
    category: str = Field(min_length=1, max_length=100)


# Schema for updating a book
class BookUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=150)
    category: str = Field(min_length=1, max_length=100)


# Schema for returning book information
class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    category: str

    model_config = {
        "from_attributes": True
    }
