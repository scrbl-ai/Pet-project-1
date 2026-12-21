from unittest.mock import Mock

import pytest

from app.models.category import CategoryORM
from app.schemas.category import (
    CategoryCreateSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from app.services.CategoryService import CategoryNotFoundError, CategoryService


def test_list_categories_returns_pydantic_models(
    service: CategoryService,
    repository_mock: Mock,
) -> None:
    # Имитируем, что метод get_all репозитория вернет эти задачи
    repository_mock.get_all.return_value = [
        CategoryORM(id="task-1", name="Изучить pytest"),
        CategoryORM(id="task-2", name="Написать первый тест"),
    ]

    result = service.list_categories()

    assert result == [
        CategorySchema(id="task-1", name="Изучить pytest"),
        CategorySchema(id="task-2", name="Написать первый тест"),
    ]


def test_create_category_commits_created_category(
    service: CategoryService,
    db_mock: Mock,
    repository_mock: Mock,
) -> None:
    created_category = CategoryORM(id="task-1", name="Новая задача")
    repository_mock.create.return_value = created_category

    result = service.create_category(CategoryCreateSchema(name="Новая задача"))

    repository_mock.create.assert_called_once_with(name="Новая задача")
    db_mock.commit.assert_called_once_with()
    assert result.model_dump() == {
        "id": "task-1",
        "name": "Новая задача",
    }


@pytest.mark.parametrize(
    ("payload", "expected_name"),
    [
        pytest.param(
            CategoryUpdateSchema(name="Обновить заголовок"),  # payload
            "Обновить заголовок",  # expected_title # expected_completed
        ),
        pytest.param(
            CategoryUpdateSchema(name="Готово"),  # payload
            "Готово",  # expected_title
        ),
    ],
)
def test_update_category_updates_only_passed_fields(
    service: CategoryService,
    db_mock: Mock,
    repository_mock: Mock,
    payload: CategoryUpdateSchema,
    expected_name: str,
) -> None:
    category = CategoryORM(id="category-1", name="Старая категория")
    repository_mock.get_by_id.return_value = category

    result = service.update_category("category-1", payload)
    repository_mock.get_by_id.assert_called_once_with("category-1")
    db_mock.commit.assert_called_once_with()
    assert result.model_dump() == {
        "id": "category-1",
        "name": expected_name,
    }


def test_update_category_raises_when_category_not_found(
    service: CategoryService,
    db_mock: Mock,
    repository_mock: Mock,
) -> None:
    repository_mock.get_by_id.return_value = None

    with pytest.raises(CategoryNotFoundError):  # Должна произойти указанная ошибка
        service.update_category(
            "missing-category", CategoryUpdateSchema(name="Неважно")
        )

    db_mock.commit.assert_not_called()


def test_delete_category_deletes_existing_category(
    service: CategoryService,
    db_mock: Mock,
    repository_mock: Mock,
) -> None:
    category = CategoryORM(id="category-1", name="Старая категория")
    repository_mock.get_by_id.return_value = category

    service.delete_category("category-1")

    repository_mock.get_by_id.assert_called_once_with("category-1")
    repository_mock.delete.assert_called_once_with(category)
    db_mock.commit.assert_called_once()


def test_delete_category_raises_when_category_not_found(
    service: CategoryService,
    db_mock: Mock,
    repository_mock: Mock,
) -> None:
    repository_mock.get_by_id.return_value = None

    with pytest.raises(CategoryNotFoundError):
        service.delete_category("missing-id")

    repository_mock.get_by_id.assert_called_once_with("missing-id")
    repository_mock.delete.assert_not_called()
    db_mock.commit.assert_not_called()
