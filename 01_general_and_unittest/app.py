"""Робота 07.1 — загальне тестування та юніт-тести."""


class Figure:
    FIGURES = ["квадрат", "прямокутник", "трикутник"]
    ANGLES = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}

    def __init__(self, figure_type: str, length: int) -> None:
        assert length > 0, "Довжина має бути більшою за 0!"
        assert figure_type in self.FIGURES, "Невідомий тип фігури"
        self.type = figure_type
        self.length = length

    @property
    def get_figure_type(self) -> str:
        return self.type

    @property
    def get_figure_length(self) -> int:
        return self.length

    @property
    def get_angles(self) -> int:
        """Кількість кутів фігури."""
        return self.ANGLES[self.type]


def count_symbols(text: str) -> int:
    return len(text)


def divide(a: float, b: float) -> float:
    return a / b


# англійські + українські голосні (спершу були лише англійські — тест з "Україна" падав)
VOWELS = "aeiou" + "аеєиіїоуюя"


def count_vowels(text: str) -> int:
    """Рахує кількість голосних літер у рядку."""
    return sum(1 for char in text.lower() if char in VOWELS)


def check_number(value: str) -> int:
    """Перевіряє, що рядок є цілим числом від 1 до 100, і повертає його."""
    if not value.strip().lstrip("-").isdigit():
        raise ValueError(f"'{value}' не є цілим числом")
    number = int(value)
    if not 1 <= number <= 100:
        raise ValueError("Число має бути від 1 до 100")
    return number


def ask_number() -> int:
    """Просить користувача ввести число та перевіряє його."""
    return check_number(input("Введіть число від 1 до 100: "))


if __name__ == "__main__":  # pragma: no cover
    for raw in ["42", "0", "abc"]:
        try:
            print(raw, "->", check_number(raw))
        except ValueError as error:
            print(raw, "-> помилка:", error)
