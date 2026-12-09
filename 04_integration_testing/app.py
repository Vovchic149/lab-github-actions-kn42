"""Невеликий Flask-застосунок для інтеграційного тестування.

Компоненти, які взаємодіють між собою:
    HTTP-маршрути Flask -> бізнес-логіка -> база даних SQLite -> JSON-файл експорту.
"""

import json
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request


def init_db(db_path: Path) -> None:
    """Створює таблицю tasks, якщо її ще немає."""
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS tasks "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL)"
        )


def fetch_tasks(db_path: Path) -> list[dict]:
    """Повертає всі завдання з бази у порядку їх створення."""
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    return [{"id": task_id, "title": title} for task_id, title in rows]


def export_tasks(db_path: Path, export_path: Path) -> None:
    """Записує поточний список завдань з бази у JSON-файл."""
    export_path.write_text(
        json.dumps(fetch_tasks(db_path), ensure_ascii=False),
        encoding="utf-8",
    )


def read_exported_tasks(export_path: Path) -> list[dict]:
    """Читає JSON-файл експорту.

    Якщо файл пошкоджений або містить не список, піднімає ValueError
    з зрозумілим повідомленням.
    """
    try:
        data = json.loads(export_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Пошкоджений JSON-файл: {export_path.name}") from error
    if not isinstance(data, list):
        raise ValueError("JSON-файл має містити список завдань")
    return data


def create_app(db_path: Path, export_path: Path) -> Flask:
    init_db(db_path)
    app = Flask(__name__)
    app.json.ensure_ascii = False

    @app.get("/tasks")
    def get_tasks():
        return jsonify(fetch_tasks(db_path)), 200

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        if not title:
            return jsonify({"error": "Поле title є обов'язковим"}), 400

        with sqlite3.connect(db_path) as connection:
            cursor = connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            task_id = cursor.lastrowid
        export_tasks(db_path, export_path)
        return jsonify({"id": task_id, "title": title}), 201

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id: int):
        with sqlite3.connect(db_path) as connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            deleted = cursor.rowcount
        if not deleted:
            return jsonify({"error": f"Завдання з id={task_id} не знайдено"}), 404
        export_tasks(db_path, export_path)
        return jsonify({"deleted": task_id}), 200

    return app


if __name__ == "__main__":
    base = Path(__file__).parent
    create_app(base / "tasks.db", base / "tasks.json").run(debug=True)
