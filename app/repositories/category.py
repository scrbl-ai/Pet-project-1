from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import CategoryORM


class CategoryRepository:
    """Ключевые операции с таблицей tasks в БД"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[CategoryORM]:
        """Получить все записи tasks"""
        return list(self.db.scalars(select(CategoryORM)).all())

    def get_by_id(self, category_id: str) -> CategoryORM | None:
        """Получить запись task по id"""
        return self.db.get(CategoryORM, category_id)

    def create(self, name: str) -> CategoryORM:
        """Создать запись task"""
        category = CategoryORM(name=name)
        self.db.add(category)
        return category

    def delete(self, category: CategoryORM) -> None:
        """Удалить запись task"""
        self.db.delete(category)
