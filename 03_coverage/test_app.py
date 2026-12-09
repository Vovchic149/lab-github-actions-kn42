import pytest

from app import Figure, main


# "до": спочатку був лише тест для трикутника (запускається окремо: -k triangle)
def test_triangle_angles():
    assert Figure("трикутник", 1).get_angles == 3


# ⭐ "після": тести для квадрата, прямокутника і трикутника
@pytest.mark.parametrize(
    ("figure_type", "expected_angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
)
def test_get_angles(figure_type, expected_angles):
    assert Figure(figure_type, 1).get_angles == expected_angles


@pytest.mark.parametrize(
    ("figure_type", "expected_area"),
    [("квадрат", 4), ("прямокутник", 8), ("трикутник", 1.73)],
)
def test_area(figure_type, expected_area):
    assert Figure(figure_type, 2).area == expected_area


def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)


def test_invalid_type():
    with pytest.raises(AssertionError):
        Figure("коло", 1)


def test_unknown_type_uses_fallback():
    figure = Figure("квадрат", 1)
    figure.type = "коло"
    assert figure.get_angles == 0


def test_main_output(capsys):
    main()
    out = capsys.readouterr().out
    assert "квадрат: кутів 4, площа 4" in out
    assert "трикутник: кутів 3, площа 1.73" in out


# Тест БЕЗ перевірки результату: покриває рядки, але нічого не гарантує.
# Запускається окремо, щоб показати, що coverage не доводить якість тестів:
#   coverage run -m pytest test_app.py -k no_assert
def test_calls_get_angles_no_assert():
    for name in Figure.FIGURES:
        Figure(name, 1).get_angles
