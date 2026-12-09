"""Робота 07.3 — покриття коду."""


class Figure:
    FIGURES = ["квадрат", "прямокутник", "трикутник"]

    def __init__(self, figure_type: str, length: int) -> None:
        assert length > 0, "Довжина має бути більшою за 0!"
        assert figure_type in self.FIGURES, "Невідомий тип фігури"
        self.type = figure_type
        self.length = length

    @property
    def get_angles(self) -> int:
        if self.type in ["квадрат", "прямокутник"]:
            return 4
        if self.type == "трикутник":
            return 3
        return 0

    @property
    def area(self) -> float:
        if self.type == "квадрат":
            return self.length ** 2
        if self.type == "прямокутник":
            return self.length * 2 * self.length
        return round(self.length ** 2 * 3 ** 0.5 / 4, 2)


def main() -> None:
    for name in Figure.FIGURES:
        figure = Figure(name, 2)
        print(f"{name}: кутів {figure.get_angles}, площа {figure.area}")


if __name__ == "__main__":  # pragma: no cover
    main()
