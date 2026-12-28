
from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.routers import borrowing
from app.database.seed import seed_roles
from app.routers import auth, books
from app.routers import book_copies

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_roles()
    yield


app = FastAPI(
    title="Library Management System",
    description="Library inventory and management backend",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(auth.router)
app.include_router(books.router)
app.include_router(borrowing.router)
app.include_router(book_copies.router)
@app.get("/")
def home():
    return {
        "message": "Library Management System API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
