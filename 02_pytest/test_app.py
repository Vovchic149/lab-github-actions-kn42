import pytest

from app import Figure


def test_triangle_type():
    assert Figure("трикутник", 4).type == "трикутник"


# ⭐ параметризований тест для всіх дозволених фігур
@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).type == figure_type


# ⭐ fixture з довжиною 10
def test_square_length(square):
    assert square.get_figure_length == 10


def test_square_type_and_perimeter(square):
    assert square.type == "квадрат"
    assert square.perimeter == 40


@pytest.mark.parametrize(
    ("figure_type", "length", "expected"),
    [("квадрат", 2, 8), ("прямокутник", 2, 12), ("трикутник", 2, 6)],
)
def test_perimeter(figure_type, length, expected):
    assert Figure(figure_type, length).perimeter == expected


# 🔥 кожен неправильний тип
@pytest.mark.parametrize("bad_type", ["коло", "ромб", "", "Квадрат", "square"])
def test_invalid_figure(bad_type):
    with pytest.raises(AssertionError, match="Невідомий тип"):
        Figure(bad_type, 1)


# 🔥 кожне неправильне значення довжини
@pytest.mark.parametrize("bad_length", [0, -1, -100])
def test_invalid_length(bad_length):
    with pytest.raises(AssertionError, match="більшою за 0"):
        Figure("квадрат", bad_length)


# ⭐ маркер unit на двох тестах
@pytest.mark.unit
def test_unit_square_length():
    assert Figure("квадрат", 3).get_figure_length == 3


@pytest.mark.unit
def test_unit_triangle_perimeter():
    assert Figure("трикутник", 3).perimeter == 9


# ⭐ fixture scope="module" використана у двох тестах
def test_module_fixture_count(allowed_figures):
    assert len(allowed_figures) == 3


def test_module_fixture_content(allowed_figures):
    assert "трикутник" in allowed_figures


# yield-fixture з tmp_path: код після yield виконується під час очищення
@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "result.txt"
    path.write_text("готово", encoding="utf-8")
    yield path
    path.unlink()


def test_text_file(text_file):
    assert text_file.read_text(encoding="utf-8") == "готово"


# capsys перевіряє вивід у консоль
def test_describe_output(capsys):
    Figure("квадрат", 7).describe()
    assert capsys.readouterr().out == "квадрат, довжина 7\n"
