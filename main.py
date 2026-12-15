from uuid import uuid4
from fastapi import FastAPI, status, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager

from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


DATABASE_URL = "postgresql+psycopg://postgres:admin@127.0.0.1:15432/postgres"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker[Session](bind=engine)



class Base(DeclarativeBase):
    """Базовый класс для всех моделей таблиц БД"""
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid4()))


class CategoryORM(Base):
    """Модель для таблицы задачи в Базе Данных"""
    __tablename__ = "categories"

    name: Mapped[str]



@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

def get_db():
    """Функция для создания сессий с БД"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()








book = ""

class TaskBookSchema(BaseModel):
    book: str

@app.post("/book")
def create_book(payload: TaskBookSchema):
    global book
    book = payload.book
    return book

@app.get("/book")
def read_book() :
    return f"Любимая книга: {book}"




class CategorySchema(BaseModel):
    id: str
    name: str

class CategoryCreateSchema(BaseModel):
    name: str

class CategoryUpdateSchema(BaseModel):
    name: str | None = None



#categories: list[CategorySchema] = []

def category_to_model(category: CategoryORM) -> CategorySchema:
    """Конвертация объекта ORM в Pydantic"""
    return CategorySchema(id=category.id, name=category.name)

@app.get("/categories", response_model=list[CategorySchema])
def get_tasks(db: Session = Depends(get_db)) -> list[CategorySchema]:
    """Получить список задач"""
    categories = db.scalars(select(CategoryORM)).all()
    return [category_to_model(category) for category in categories]



@app.post("/categories")
def create_category(payload: CategoryCreateSchema, db: Session = Depends(get_db)) -> CategorySchema:

    new_category = CategoryORM(name=payload.name)

    db.add(new_category)
    db.commit()
    #db.refresh(new_category)
    return category_to_model(new_category)

@app.patch("/categories/{category_id}")
def update_category(category_id: str, payload: CategoryUpdateSchema, db: Session = Depends(get_db)) -> CategorySchema:
    category = db.get(CategoryORM, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")

    category.name = payload.name if payload.name is not None else category.name

    db.commit()
    return category_to_model(category)


@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: str, db: Session = Depends(get_db)) -> None:
    category = db.get(CategoryORM, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")

    db.delete(category)
    db.commit()
