# Звіт до роботи
## Тема: Тестування з використанням бібліотеки pytest
### Мета роботи: навчитися писати тести у вигляді функцій pytest, використовувати параметризацію, fixtures (зокрема зі `scope` і `yield`), `conftest.py`, маркери та команди для пошуку помилок.

**Виконав:** студент групи КН-42 Бейгул Володимир

---
### Виконання роботи

Файли: [`app.py`](./app.py), [`test_app.py`](./test_app.py), [`conftest.py`](./conftest.py) (спільні fixtures), [`pytest.ini`](./pytest.ini) (маркери), [`pytest_output.txt`](./pytest_output.txt).

#### 1. Встановлення та запуск
```bash
pip install pytest            # або: poetry add --group dev pytest
cd 02_pytest
pytest -v
pytest test_app.py::test_triangle_type -v
```

#### 2. Результат запуску з `-v`
```text
collecting ... collected 23 items

test_app.py::test_triangle_type PASSED                                   [  4%]
test_app.py::test_allowed_figure[квадрат] PASSED                         [  8%]
test_app.py::test_allowed_figure[прямокутник] PASSED                     [ 13%]
test_app.py::test_allowed_figure[трикутник] PASSED                       [ 17%]
test_app.py::test_square_length PASSED                                   [ 21%]
test_app.py::test_square_type_and_perimeter PASSED                       [ 26%]
test_app.py::test_perimeter[квадрат-2-8] PASSED                          [ 30%]
test_app.py::test_perimeter[прямокутник-2-12] PASSED                     [ 34%]
test_app.py::test_perimeter[трикутник-2-6] PASSED                        [ 39%]
test_app.py::test_invalid_figure[коло] PASSED                            [ 43%]
test_app.py::test_invalid_figure[ромб] PASSED                            [ 47%]
test_app.py::test_invalid_figure[] PASSED                                [ 52%]
test_app.py::test_invalid_figure[Квадрат] PASSED                         [ 56%]
test_app.py::test_invalid_figure[square] PASSED                          [ 60%]
test_app.py::test_invalid_length[0] PASSED                               [ 65%]
test_app.py::test_invalid_length[-1] PASSED                              [ 69%]
test_app.py::test_invalid_length[-100] PASSED                            [ 73%]
test_app.py::test_unit_square_length PASSED                              [ 78%]
test_app.py::test_unit_triangle_perimeter PASSED                         [ 82%]
test_app.py::test_module_fixture_count PASSED                            [ 86%]
test_app.py::test_module_fixture_content PASSED                          [ 91%]
test_app.py::test_text_file PASSED                                       [ 95%]
test_app.py::test_describe_output PASSED                                 [100%]

============================== 23 passed in 0.04s ==============================
```

#### 3. ⭐ Параметризація
Один тест виконується для всіх дозволених фігур (3 запуски):
```python
@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).type == figure_type
```
🔥 Окремі параметризовані тести для **кожного неправильного типу** (`коло`, `ромб`, порожній рядок, `Квадрат` з великої літери, `square`) і **кожної неправильної довжини** (`0`, `-1`, `-100`):
```python
@pytest.mark.parametrize("bad_length", [0, -1, -100])
def test_invalid_length(bad_length):
    with pytest.raises(AssertionError, match="більшою за 0"):
        Figure("квадрат", bad_length)
```

#### 4. ⭐ Fixtures
Fixtures лежать у `conftest.py`, тому pytest знаходить їх сам, без імпорту. Fixture `square` залежить від fixture `length` і повертає квадрат із довжиною 10:
```python
@pytest.fixture
def length():
    return 10

@pytest.fixture
def square(length):
    return Figure("квадрат", length)

def test_square_length(square):
    assert square.get_figure_length == 10
```
⭐ Fixture зі `scope="module"` використовується у двох тестах (`test_module_fixture_count`, `test_module_fixture_content`). Запуск з `-s` показує, що вона створюється **лише один раз**:
```text
$ pytest -k module_fixture -s -q
[allowed_figures] створено один раз для модуля
..
2 passed, 21 deselected
```
Також використано `yield`-fixture з `tmp_path` (файл видаляється після тесту) і вбудовану fixture `capsys` для перевірки виводу `describe()`.

#### 5. ⭐ Маркери
Маркер `unit` зареєстровано в `pytest.ini` і додано до двох тестів. Запуск тільки цих тестів:
```text
$ pytest -m unit -v
collected 23 items / 21 deselected / 2 selected

test_app.py::test_unit_square_length PASSED                              [ 50%]
test_app.py::test_unit_triangle_perimeter PASSED                         [100%]

======================= 2 passed, 21 deselected in 0.01s =======================
```

#### 6. 🔥 Навмисно зламаний тест і `pytest -x --tb=short`
У копії проєкту в тесті периметра замінено `40` на `50`:
```text
$ pytest -x --tb=short
collected 23 items

test_app.py .....F

=================================== FAILURES ===================================
________________________ test_square_type_and_perimeter ________________________
test_app.py:23: in test_square_type_and_perimeter
    assert square.perimeter == 50  # навмисно зламано
E   assert 40 == 50
=========================== short test summary info ============================
FAILED test_app.py::test_square_type_and_perimeter - assert 40 == 50
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
========================= 1 failed, 5 passed in 0.03s ==========================
```
**Пояснення:** `-x` зупинив запуск одразу після першої помилки, тому з 23 тестів виконано лише 6 (5 пройшли, 1 впав). `--tb=short` показав короткий traceback: файл, рядок і порівняння `40 == 50`. Pytest сам розкрив значення `square.perimeter`, тому одразу видно, що програма правильна, а помилка в очікуваному значенні тесту. У репозиторії тест залишено правильним.

#### 7. Різниця між `unittest.TestCase` і функцією pytest
| `unittest.TestCase` | функція pytest |
|---|---|
| тест — метод класу, який наслідує `TestCase` | тест — звичайна функція `test_*` |
| перевірки через `self.assertEqual`, `self.assertRaises` | звичайний `assert` і `pytest.raises` |
| підготовка через `setUp` / `tearDown` | fixtures, які передаються аргументами й можуть залежати одна від одної |
| набори даних через `subTest` | `@pytest.mark.parametrize`, кожен набір — окремий тест |
| входить у стандартну бібліотеку | стороння бібліотека, але вміє запускати й тести `unittest` |

---
### Висновок:
- **Що зроблено:** написано 23 тести pytest для класу `Figure` (з методом `perimeter`), використано параметризацію, fixtures (залежні, `scope="module"`, `yield`, `tmp_path`, `capsys`), `conftest.py`, маркер `unit`, команди `-m`, `-x`, `--tb=short`, `-s`.
- **Чи досягнуто мети:** так.
- **Нові знання:** fixtures і їх області дії, реєстрація маркерів, швидкий пошук помилок через `-x --tb=short`.
- **Чи виконано всі завдання:** так, основні, ⭐ і 🔥.
- **Складності:** назви параметризованих тестів з кирилицею pytest за замовчуванням показує як `у...`. Для читабельності в `pytest.ini` вимкнено екранування ID.
- **Feedback / Suggestions:** pytest зручніший за unittest. Можна додати завдання з `monkeypatch`.
