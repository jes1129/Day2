import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlmodel import Field, Session, SQLModel, create_engine, select

# ---------- Database config ----------
# 本地未設定 DATABASE_URL 時預設用 SQLite；
# Render 上會由 PostgreSQL 注入 DATABASE_URL。
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./books.db")

# 部分平台提供的連線字串開頭是 postgres://，SQLAlchemy 需要 postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)


# ---------- Models ----------
class BookBase(SQLModel):
    title: str = Field(min_length=1, index=True)
    author: str = Field(min_length=1)
    year: int | None = Field(default=None, ge=0, le=9999)
    description: str | None = None


class Book(BookBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class BookCreate(BookBase):
    pass


class BookUpdate(SQLModel):
    """所有欄位皆選填，用於部分更新 (PATCH)。"""
    title: str | None = Field(default=None, min_length=1)
    author: str | None = Field(default=None, min_length=1)
    year: int | None = Field(default=None, ge=0, le=9999)
    description: str | None = None


def get_session():
    with Session(engine) as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(title="Books CRUD API", version="2.0.0", lifespan=lifespan)


# ---------- Routes ----------
@app.get("/")
def read_root():
    return {"message": "Books CRUD API", "docs": "/docs"}


@app.get("/books", response_model=list[Book], tags=["books"])
def list_books(session: Session = Depends(get_session)):
    return session.exec(select(Book)).all()


@app.post(
    "/books",
    response_model=Book,
    status_code=status.HTTP_201_CREATED,
    tags=["books"],
)
def create_book(payload: BookCreate, session: Session = Depends(get_session)):
    book = Book.model_validate(payload)
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


@app.get("/books/{book_id}", response_model=Book, tags=["books"])
def get_book(book_id: int, session: Session = Depends(get_session)):
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    return book


@app.put("/books/{book_id}", response_model=Book, tags=["books"])
def replace_book(
    book_id: int, payload: BookCreate, session: Session = Depends(get_session)
):
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    for key, value in payload.model_dump().items():
        setattr(book, key, value)
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


@app.patch("/books/{book_id}", response_model=Book, tags=["books"])
def update_book(
    book_id: int, payload: BookUpdate, session: Session = Depends(get_session)
):
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(book, key, value)
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


@app.delete(
    "/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["books"]
)
def delete_book(book_id: int, session: Session = Depends(get_session)):
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    session.delete(book)
    session.commit()
    return None


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
