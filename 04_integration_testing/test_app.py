"""Інтеграційні тести для app.py.

Кожен тест отримує власну тимчасову базу SQLite та власний JSON-файл
(fixture tmp_path), тому робочі дані користувача не змінюються.
"""

import json
import sqlite3

import pytest

from app import create_app, export_tasks, init_db, read_exported_tasks


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    app.config["TESTING"] = True
    return app.test_client(), db_path, export_path


def db_titles(db_path):
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT title FROM tasks ORDER BY id").fetchall()
    return [title for (title,) in rows]


# ---------- Тестування вебзастосунку + БД + файлу (повний сценарій) ----------

def test_create_task(resources):
    """HTTP POST -> запис у SQLite -> експорт у JSON."""
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json()["title"] == "Вивчити pytest"
    assert db_titles(db_path) == ["Вивчити pytest"]
    assert read_exported_tasks(export_path)[0]["title"] == "Вивчити pytest"


def test_get_tasks(resources):
    """Дані, збережені через POST, повертаються через GET."""
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == [
        "Перше завдання",
        "Друге завдання",
    ]


def test_get_tasks_empty(resources):
    """Порожня база -> порожній список у відповіді."""
    client, _, _ = resources

    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task_requires_title(resources):
    """⭐ POST без поля title -> 400, у БД нічого немає, файл не створено."""
    client, db_path, export_path = resources

    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert "title" in response.get_json()["error"]
    assert db_titles(db_path) == []
    assert not export_path.exists()


@pytest.mark.parametrize("payload", [{"title": ""}, {"title": "   "}, None])
def test_create_task_invalid_payloads(resources, payload):
    """Порожній title, пробіли або взагалі не JSON -> 400."""
    client, db_path, _ = resources

    if payload is None:
        response = client.post("/tasks", data="не json", content_type="text/plain")
    else:
        response = client.post("/tasks", json=payload)

    assert response.status_code == 400
    assert db_titles(db_path) == []


# ---------- Тестування бази даних ----------

def test_init_db_creates_table(tmp_path):
    db_path = tmp_path / "tasks.db"

    init_db(db_path)

    with sqlite3.connect(db_path) as connection:
        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'"
        ).fetchall()
    assert tables == [("tasks",)]


def test_two_tasks_order_in_db(resources):
    """⭐ Два завдання зберігаються в БД у порядку створення (id зростає)."""
    client, db_path, _ = resources

    first = client.post("/tasks", json={"title": "Перше"}).get_json()
    second = client.post("/tasks", json={"title": "Друге"}).get_json()

    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    assert rows == [(first["id"], "Перше"), (second["id"], "Друге")]
    assert first["id"] < second["id"]


# ---------- Тестування файлів ----------

def test_export_empty_list(tmp_path):
    """⭐ Порожня база експортується як порожній JSON-список."""
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    init_db(db_path)

    export_tasks(db_path, export_path)

    assert export_path.read_text(encoding="utf-8") == "[]"
    assert read_exported_tasks(export_path) == []


def test_read_corrupted_json(tmp_path):
    """⭐ Пошкоджений JSON-файл -> зрозуміла помилка ValueError."""
    export_path = tmp_path / "tasks.json"
    export_path.write_text("{це не json", encoding="utf-8")

    with pytest.raises(ValueError, match="Пошкоджений JSON"):
        read_exported_tasks(export_path)


def test_read_json_not_a_list(tmp_path):
    export_path = tmp_path / "tasks.json"
    export_path.write_text('{"id": 1}', encoding="utf-8")

    with pytest.raises(ValueError, match="список"):
        read_exported_tasks(export_path)


def test_corrupted_json_is_overwritten_by_new_task(resources):
    """⭐ Якщо файл був пошкоджений, новий POST перезаписує його коректними даними."""
    client, _, export_path = resources
    export_path.write_text("зламаний файл", encoding="utf-8")

    response = client.post("/tasks", json={"title": "Нове завдання"})

    assert response.status_code == 201
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Нове завдання"}
    ]


# ---------- 🔥 Видалення ----------

def test_delete_task(resources):
    """🔥 DELETE видаляє запис і з SQLite, і з JSON-файла."""
    client, db_path, export_path = resources
    keep = client.post("/tasks", json={"title": "Залишити"}).get_json()
    remove = client.post("/tasks", json={"title": "Видалити"}).get_json()

    response = client.delete(f"/tasks/{remove['id']}")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": remove["id"]}
    assert db_titles(db_path) == ["Залишити"]
    assert read_exported_tasks(export_path) == [keep]
    assert client.get("/tasks").get_json() == [keep]


def test_delete_missing_task(resources):
    """DELETE неіснуючого id -> 404, дані не змінюються."""
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Єдине"})

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert db_titles(db_path) == ["Єдине"]
    assert [t["title"] for t in read_exported_tasks(export_path)] == ["Єдине"]
