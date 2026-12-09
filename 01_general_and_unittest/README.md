# Звіт до роботи
## Тема: Загальне тестування та Unit тестування
### Мета роботи: навчитися перевіряти дані через `assert` і `raise`, писати юніт-тести з бібліотекою `unittest`, використовувати життєвий цикл тесту, `subTest` і `mock`.

**Виконав:** студент групи КН-42 Бейгул Володимир

---
### Виконання роботи

Файли: [`app.py`](./app.py) (код), [`test.py`](./test.py) (тести), [`unittest_output.txt`](./unittest_output.txt) (повний вивід).

#### 1. Команди запуску
```bash
cd 01_general_and_unittest
python test.py
python -m unittest -v
python app.py          # демонстрація перевірки числа
```

#### 2. Перевірка даних (⭐ власна перевірка числа)
```python
def check_number(value: str) -> int:
    if not value.strip().lstrip("-").isdigit():
        raise ValueError(f"'{value}' не є цілим числом")
    number = int(value)
    if not 1 <= number <= 100:
        raise ValueError("Число має бути від 1 до 100")
    return number
```
Результат для правильного й неправильного введення (`python app.py`):
```text
42 -> 42
0 -> помилка: Число має бути від 1 до 100
abc -> помилка: 'abc' не є цілим числом
```
`assert` використано в конструкторі `Figure` (перевірка довжини й типу), а `raise ValueError` — у `check_number`, бо це помилка аргументу, про яку треба повідомити користувача.

#### 3. Тестування функцій
- `count_symbols` — звичайний і порожній рядок;
- `divide` — звичайне ділення та `ZeroDivisionError`;
- ⭐ `count_vowels` — 3 основні тести (англійське слово, великі літери, рядок без голосних);
- 🔥 додаткові тести: порожній рядок, рядок з цифрами, українські слова «Україна» і «молоко».

#### 4. Тест, який спочатку не проходив, і виправлення
Перша версія `count_vowels` знала тільки англійські голосні `VOWELS = "aeiou"`. Тест з українськими літерами впав:
```text
======================================================================
FAIL: test_ukrainian (test.TestCountVowels.test_ukrainian)
----------------------------------------------------------------------
    self.assertEqual(4, count_vowels("Україна"))   # У, а, ї, а
AssertionError: 4 != 0

Ran 25 tests in 0.003s
FAILED (failures=1)
```
Виправлення — додали українські голосні:
```python
VOWELS = "aeiou" + "аеєиіїоуюя"
```
Після виправлення: `Ran 25 tests ... OK`.

> У поточній версії прикладу викладача тест довжини `test_figure_length` вже розкоментований і проходить, тому помилки в `get_figure_length` не знайдено. Він залишений у [`test.py`](./test.py).

#### 5. Клас Figure: ⭐ `get_angles` і 🔥 граничні випадки
```python
ANGLES = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}

@property
def get_angles(self) -> int:
    return self.ANGLES[self.type]
```
Тести: `test_square_angles`, `test_rectangle_angles`, `test_triangle_angles`, а також 🔥 `test_zero_length`, `test_negative_length`, `test_unknown_figure`.

#### 6. Життєвий цикл тесту
- `setUpClass` / `tearDownClass` друкують повідомлення один раз на клас (видно у виводі);
- `setUp` створює `Figure("квадрат", 5)` перед кожним тестом, `tearDown` його видаляє.

#### 7. `subTest` і `mock`
**⭐ subTest** перевіряє всі типи фігур в одному тесті. Якщо один набір даних не пройде, unittest покаже, який саме (`figure_type=...`), і продовжить перевіряти інші:
```python
def test_all_figures_subtest(self):
    expected = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}
    for figure_type in Figure.FIGURES:
        with self.subTest(figure_type=figure_type):
            figure = Figure(figure_type, 3)
            self.assertEqual(expected[figure_type], figure.get_angles)
```
**⭐ mock** підміняє `input()`, щоб протестувати `ask_number()` без ручного введення. Також перевіряється, що `input` викликали рівно один раз:
```python
@patch("builtins.input", return_value="5")
def test_ask_number(self, mock_input):
    self.assertEqual(5, ask_number())
    mock_input.assert_called_once()
```

#### 8. Результат виконання тестів
```text
$ python -m unittest -v
test_ask_number (test.TestCheckNumber.test_ask_number) ... ok
test_ask_number_invalid (test.TestCheckNumber.test_ask_number_invalid) ... ok
test_bounds (test.TestCheckNumber.test_bounds) ... ok
test_not_a_number (test.TestCheckNumber.test_not_a_number) ... ok
test_out_of_range (test.TestCheckNumber.test_out_of_range) ... ok
test_valid_number (test.TestCheckNumber.test_valid_number) ... ok
test_digits (test.TestCountVowels.test_digits) ... ok
test_empty_string (test.TestCountVowels.test_empty_string) ... ok
test_english_word (test.TestCountVowels.test_english_word) ... ok
test_no_vowels (test.TestCountVowels.test_no_vowels) ... ok
test_ukrainian (test.TestCountVowels.test_ukrainian) ... ok
test_uppercase (test.TestCountVowels.test_uppercase) ... ok

[setUpClass] початок тестів Figure
test_all_figures_subtest (test.TestFigure.test_all_figures_subtest) ... ok
test_figure_length (test.TestFigure.test_figure_length) ... ok
test_figure_lengths (test.TestFigure.test_figure_lengths) ... ok
test_figure_type (test.TestFigure.test_figure_type) ... ok
test_negative_length (test.TestFigure.test_negative_length) ... ok
test_rectangle_angles (test.TestFigure.test_rectangle_angles) ... ok
test_square_angles (test.TestFigure.test_square_angles) ... ok
test_triangle_angles (test.TestFigure.test_triangle_angles) ... ok
test_unknown_figure (test.TestFigure.test_unknown_figure) ... ok
test_zero_length (test.TestFigure.test_zero_length) ... ok
[tearDownClass] кінець тестів Figure
test_count_symbols (test.TestFunctions.test_count_symbols) ... ok
test_divide (test.TestFunctions.test_divide) ... ok
test_divide_by_zero (test.TestFunctions.test_divide_by_zero) ... ok

----------------------------------------------------------------------
Ran 25 tests in 0.003s

OK
```

---
### Висновок:
- **Що зроблено:** написано 25 юніт-тестів для класу `Figure` і функцій `count_symbols`, `divide`, `count_vowels`, `check_number`, `ask_number`. Додано метод `get_angles`.
- **Чи досягнуто мети:** так.
- **Нові знання:** різниця між `assert` і `raise`, методи `assertEqual`/`assertRaises`, життєвий цикл `setUp`/`tearDown`/`setUpClass`, `subTest`, `unittest.mock.patch`.
- **Чи виконано всі завдання:** так, основні, ⭐ і 🔥.
- **Складності:** тест з українськими літерами показав, що перша версія функції працювала лише з англійськими голосними. Тест знайшов реальну помилку.
- **Feedback / Suggestions:** зручно, що є готовий приклад. Можна додати завдання на тестування класу з кількома методами.
