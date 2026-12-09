import unittest
from unittest.mock import patch

from app import Figure, ask_number, check_number, count_symbols, count_vowels, divide


class TestFigure(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        print("\n[setUpClass] початок тестів Figure")

    @classmethod
    def tearDownClass(cls) -> None:
        print("[tearDownClass] кінець тестів Figure")

    def setUp(self) -> None:
        # виконується перед кожним тестом
        self.obj = Figure("квадрат", 5)

    def tearDown(self) -> None:
        # виконується після кожного тесту
        del self.obj

    def test_figure_type(self):
        self.assertEqual("квадрат", self.obj.get_figure_type)

    def test_figure_length(self):
        # ⭐ розкоментований тест довжини
        self.assertEqual(5, self.obj.get_figure_length)

    # ⭐ get_angles для кожної фігури
    def test_square_angles(self):
        self.assertEqual(4, Figure("квадрат", 2).get_angles)

    def test_rectangle_angles(self):
        self.assertEqual(4, Figure("прямокутник", 2).get_angles)

    def test_triangle_angles(self):
        self.assertEqual(3, Figure("трикутник", 2).get_angles)

    # ⭐ subTest для всіх типів фігур
    def test_all_figures_subtest(self):
        expected = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}
        for figure_type in Figure.FIGURES:
            with self.subTest(figure_type=figure_type):
                figure = Figure(figure_type, 3)
                self.assertEqual(figure_type, figure.get_figure_type)
                self.assertEqual(expected[figure_type], figure.get_angles)

    def test_figure_lengths(self):
        for length in [1, 5, 10]:
            with self.subTest(length=length):
                self.assertEqual(length, Figure("квадрат", length).get_figure_length)

    # 🔥 нульова, від'ємна довжина та невідомий тип
    def test_zero_length(self):
        with self.assertRaises(AssertionError):
            Figure("квадрат", 0)

    def test_negative_length(self):
        with self.assertRaises(AssertionError):
            Figure("трикутник", -3)

    def test_unknown_figure(self):
        with self.assertRaises(AssertionError):
            Figure("коло", 1)


class TestFunctions(unittest.TestCase):
    def test_count_symbols(self):
        self.assertEqual(3, count_symbols("abc"))
        self.assertEqual(0, count_symbols(""))

    def test_divide(self):
        self.assertEqual(2.5, divide(5, 2))

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(1, 0)


class TestCountVowels(unittest.TestCase):
    # ⭐ щонайменше три тести
    def test_english_word(self):
        self.assertEqual(2, count_vowels("hello"))

    def test_uppercase(self):
        self.assertEqual(3, count_vowels("AbEcIg"))

    def test_no_vowels(self):
        self.assertEqual(0, count_vowels("bcd fgh"))

    # 🔥 порожній рядок, цифри, українські літери
    def test_empty_string(self):
        self.assertEqual(0, count_vowels(""))

    def test_digits(self):
        self.assertEqual(0, count_vowels("12345"))

    def test_ukrainian(self):
        self.assertEqual(4, count_vowels("Україна"))   # У, а, ї, а
        self.assertEqual(3, count_vowels("молоко"))


class TestCheckNumber(unittest.TestCase):
    # ⭐ власна перевірка введеного числа
    def test_valid_number(self):
        self.assertEqual(42, check_number("42"))

    def test_bounds(self):
        for value, expected in [("1", 1), ("100", 100)]:
            with self.subTest(value=value):
                self.assertEqual(expected, check_number(value))

    def test_out_of_range(self):
        for value in ["0", "101", "-5"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    check_number(value)

    def test_not_a_number(self):
        for value in ["abc", "", "4.5"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    check_number(value)

    # ⭐ mock: підміняємо input(), щоб не вводити число вручну
    @patch("builtins.input", return_value="5")
    def test_ask_number(self, mock_input):
        self.assertEqual(5, ask_number())
        mock_input.assert_called_once()

    @patch("builtins.input", return_value="сто")
    def test_ask_number_invalid(self, mock_input):
        with self.assertRaises(ValueError):
            ask_number()


if __name__ == "__main__":
    unittest.main(verbosity=2)
