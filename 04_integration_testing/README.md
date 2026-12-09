# Звіт до роботи
## Тема: Інтеграційне тестування
### Мета роботи: навчитися перевіряти спільну роботу кількох компонентів програми (вебмаршрутів Flask, бази даних SQLite та файлової системи) за допомогою pytest без заміни їх mock-об'єктами.

**Виконав:** студент групи КН-42 Бейгул Володимир

---
### Виконання роботи

#### 1. Підготовка
Встановлення залежностей і запуск тестів:
```bash
cd 04_integration_testing
pip install -r requirements.txt      # або: pip install flask pytest
pytest -v                            # усі тести
pytest test_app.py::test_create_task -v   # один тест
```

Файли роботи:
- [`app.py`](./app.py) — Flask-застосунок: `GET /tasks`, `POST /tasks`, `DELETE /tasks/<id>`, збереження в SQLite та експорт у JSON;
- [`test_app.py`](./test_app.py) — інтеграційні тести;
- [`requirements.txt`](./requirements.txt) — залежності;
- [`pytest_output.txt`](./pytest_output.txt) — повний вивід pytest.

#### 2. Як ізолюються тести
Fixture `resources` для кожного тесту створює **окрему тимчасову базу** `tasks.db` і **окремий файл** `tasks.json` у папці `tmp_path`. Після тесту pytest видаляє ці файли сам, тому робоча база не змінюється, а тести не впливають один на одного.
```python
@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path
```

#### 3. Тестування вебзастосунку
Flask `test_client()` надсилає запити без запуску справжнього сервера. Перевіряються статуси `200`, `201`, `400`, `404` і вміст JSON-відповіді:
```python
response = client.post("/tasks", json={"title": "Вивчити pytest"})
assert response.status_code == 201
assert response.get_json()["title"] == "Вивчити pytest"
```
- ⭐ `test_create_task_requires_title` — POST без поля `title` повертає `400`, у базі нічого не з'являється, а JSON-файл не створюється;
- `test_create_task_invalid_payloads` — те саме для порожнього `title`, рядка з пробілів і тіла, яке не є JSON.

#### 4. Тестування бази даних
Тести перевіряють не тільки відповідь сервера, а й **фактичні записи в таблиці SQLite**:
```python
with sqlite3.connect(db_path) as connection:
    rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
assert rows == [(first["id"], "Перше"), (second["id"], "Друге")]
```
- `test_init_db_creates_table` — `init_db` створює таблицю `tasks`;
- ⭐ `test_two_tasks_order_in_db` — два завдання зберігаються в порядку створення, `id` зростає.

#### 5. Тестування файлів
- ⭐ `test_export_empty_list` — порожня база експортується як `[]`;
- ⭐ `test_read_corrupted_json` — пошкоджений файл викликає `ValueError("Пошкоджений JSON-файл ...")` (для цього в `app.py` додано функцію `read_exported_tasks`);
- `test_read_json_not_a_list` — JSON, який не є списком, теж вважається помилкою;
- ⭐ `test_corrupted_json_is_overwritten_by_new_task` — після нового POST пошкоджений файл перезаписується коректними даними.

#### 6. 🔥 Видалення завдання
У `app.py` додано маршрут:
```python
@app.delete("/tasks/<int:task_id>")
def delete_task(task_id: int):
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount
    if not deleted:
        return jsonify({"error": f"Завдання з id={task_id} не знайдено"}), 404
    export_tasks(db_path, export_path)
    return jsonify({"deleted": task_id}), 200
```
- `test_delete_task` перевіряє, що запис зник **і з SQLite, і з JSON-файла, і з відповіді `GET /tasks`**;
- `test_delete_missing_task` — видалення неіснуючого `id` повертає `404` і не змінює дані.

#### 7. Які компоненти взаємодіють у кожному тесті

| Тест | HTTP (Flask) | SQLite | JSON-файл |
|---|:-:|:-:|:-:|
| `test_create_task` | ✅ POST 201 | ✅ запис | ✅ експорт |
| `test_get_tasks` | ✅ POST + GET 200 | ✅ | — |
| `test_get_tasks_empty` | ✅ GET 200 | ✅ порожня | — |
| `test_create_task_requires_title` | ✅ POST 400 | ✅ без запису | ✅ файлу немає |
| `test_create_task_invalid_payloads` | ✅ POST 400 | ✅ без запису | — |
| `test_init_db_creates_table` | — | ✅ таблиця | — |
| `test_two_tasks_order_in_db` | ✅ POST ×2 | ✅ порядок | — |
| `test_export_empty_list` | — | ✅ | ✅ `[]` |
| `test_read_corrupted_json` | — | — | ✅ помилка |
| `test_read_json_not_a_list` | — | — | ✅ помилка |
| `test_corrupted_json_is_overwritten_by_new_task` | ✅ POST 201 | ✅ | ✅ перезапис |
| `test_delete_task` | ✅ DELETE 200 + GET | ✅ видалено | ✅ видалено |
| `test_delete_missing_task` | ✅ DELETE 404 | ✅ без змін | ✅ без змін |

#### 8. Результат виконання pytest
```text
$ pytest -v
collected 15 items

test_app.py::test_create_task PASSED                                     [  6%]
test_app.py::test_get_tasks PASSED                                       [ 13%]
test_app.py::test_get_tasks_empty PASSED                                 [ 20%]
test_app.py::test_create_task_requires_title PASSED                      [ 26%]
test_app.py::test_create_task_invalid_payloads[payload0] PASSED          [ 33%]
test_app.py::test_create_task_invalid_payloads[payload1] PASSED          [ 40%]
test_app.py::test_create_task_invalid_payloads[None] PASSED              [ 46%]
test_app.py::test_init_db_creates_table PASSED                           [ 53%]
test_app.py::test_two_tasks_order_in_db PASSED                           [ 60%]
test_app.py::test_export_empty_list PASSED                               [ 66%]
test_app.py::test_read_corrupted_json PASSED                             [ 73%]
test_app.py::test_read_json_not_a_list PASSED                            [ 80%]
test_app.py::test_corrupted_json_is_overwritten_by_new_task PASSED       [ 86%]
test_app.py::test_delete_task PASSED                                     [ 93%]
test_app.py::test_delete_missing_task PASSED                             [100%]

============================== 15 passed ==============================
```
Ці ж тести автоматично запускаються в GitHub Actions (workflow `Tests`, див. звіт до роботи з GitHub Actions).

#### 9. Юніт-тест, інтеграційний і системний тест
- **юніт-тест** перевіряє одну функцію ізольовано (наприклад, лише `read_exported_tasks`);
- **інтеграційний тест** перевіряє спільну роботу кількох компонентів (маршрут → SQLite → JSON-файл), як `test_create_task` чи `test_delete_task`;
- **системний тест** перевіряє програму майже так, як нею користується кінцевий користувач (запущений сервер, справжні HTTP-запити).

---
### Висновок:
- **Що зроблено:** протестовано Flask-застосунок, який зберігає завдання в SQLite і експортує їх у JSON. Написано 15 тестів (з параметризацією), додано маршрут `DELETE /tasks/<id>` і функцію читання експорту з перевіркою пошкодженого файла.
- **Чи досягнуто мети:** так. Тести перевіряють повні сценарії від HTTP-запиту до даних у базі та у файлі.
- **Нові знання:** робота з `tmp_path` для тимчасових ресурсів, тестовий клієнт Flask, перевірка стану SQLite після запиту, різниця між юніт-, інтеграційним і системним тестуванням.
- **Чи виконано всі завдання:** так, усі основні, усі ⭐ і 🔥.
- **Складності:** треба було вирішити, як поводитися з пошкодженим JSON-файлом. Обрано зрозумілу помилку `ValueError` під час читання і перезапис файла під час наступного експорту.
- **Feedback:** формат здачі через GitHub зручний, бо код і звіт лежать разом.
- **Suggestions:** додати приклад з фікстурою на рівні модуля (`scope="module"`) для порівняння швидкості.
