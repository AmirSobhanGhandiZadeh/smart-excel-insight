from app.utils import allowed_file


def test_allowed_file():
    assert allowed_file("test.xlsx", {"xlsx"})
    assert not allowed_file("test.exe", {"xlsx"})