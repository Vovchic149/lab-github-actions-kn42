"""Спільні fixtures — pytest знаходить їх автоматично, імпортувати не потрібно."""

import pytest

from app import Figure


@pytest.fixture(scope="module")
def allowed_figures():
    """⭐ fixture зі scope="module": створюється один раз для всього файлу тестів."""
    print("\n[allowed_figures] створено один раз для модуля")
    return tuple(Figure.FIGURES)


@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    """⭐ fixture, яка залежить від іншої fixture і повертає фігуру з довжиною 10."""
    return Figure("квадрат", length)
