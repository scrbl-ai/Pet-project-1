from uuid import uuid4
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
)

class TaskSchema(BaseModel):
    id: str
    title: str
    completed: bool

class TaskCreateSchema(BaseModel):
    title: str

tasks: list[TaskSchema] = []

@app.get("/")
def read_base_page():
    return {"message": "Hello World"}

@app.get("/tasks")
def read_tasks() -> list[TaskSchema]:
    return tasks

@app.post("/tasks")
def create_task(payload: TaskCreateSchema) -> TaskSchema:
    new_task = TaskSchema(id = str(uuid4()), title=payload.title, completed=False)
    tasks.append(new_task)
    return new_task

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



categories: list[CategorySchema] = []

@app.get("/categories")
def get_categories() -> list[CategorySchema]:

    return categories

@app.post("/categories")
def create_category(payload: CategoryCreateSchema) -> CategorySchema:
    new_category = CategorySchema(id=str(uuid4()), name=payload.name)
    categories.append(new_category)
    return new_category

@app.patch("/categories/{category_id}")
def update_category(category_id: str, payload: CategoryUpdateSchema) -> CategorySchema:
    for i in categories:
        if i.id == category_id:
            if payload.name is not None:
                i.name = payload.name

            return i
    #raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена")

@app.delete("/categories/{category_id}")
def delete_category(category_id: str) -> None:
    for category in categories:
        if category.id == category_id:
            categories.remove(category)
            return

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
