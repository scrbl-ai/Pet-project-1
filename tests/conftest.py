from unittest.mock import Mock

import pytest
from sqlalchemy.orm import Session

from app.repositories.category import CategoryRepository
from app.services.CategoryService import CategoryService


@pytest.fixture
def db_mock() -> Mock:
    """Создаём мок сессии БД один раз и переиспользуем в тестах"""
    return Mock(spec=Session)


@pytest.fixture
def repository_mock() -> Mock:
    """Создаём мок CategoryRepository один раз и переиспользуем в тестах"""
    return Mock(spec=CategoryRepository)


@pytest.fixture
def service(db_mock: Mock, repository_mock: Mock) -> CategoryService:
    """Создаём TaskService один раз, чтобы переиспользовать в тестах"""
    category_service = CategoryService(db_mock)
    category_service.repository = repository_mock
    return category_service
