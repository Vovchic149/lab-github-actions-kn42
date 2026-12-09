"""Програма з попередніх занять (ООП), яку запускає GitHub Actions.

Запуск:  python 08_github_actions/lab.py [ім'я]
"""

import sys
from datetime import datetime, timezone


class Student:
    def __init__(self, name: str, group: str):
        self.name = name
        self.group = group
        self.grades: dict[str, int] = {}

    def add_grade(self, subject: str, grade: int) -> None:
        if not 1 <= grade <= 5:
            raise ValueError("Оцінка має бути від 1 до 5")
        self.grades[subject] = grade

    def average(self) -> float:
        return round(sum(self.grades.values()) / len(self.grades), 2) if self.grades else 0.0

    def __str__(self) -> str:
        return f"{self.name} ({self.group}), середній бал: {self.average()}"


def main(argv: list[str]) -> int:
    name = argv[1] if len(argv) > 1 else "Бейгул Володимир"
    student = Student(name, "КН-42")
    student.add_grade("Тестування ПС та К", 5)
    student.add_grade("Python", 5)
    student.add_grade("WEB-програмування", 4)

    print("Запуск з GitHub Actions:", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    print(student)
    assert student.average() == 4.67, "Неправильний середній бал"
    print("Перевірка пройдена ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
