import pytest

from bakery import dough, loaves


@pytest.fixture
def flour():
    return 1000


@pytest.mark.parametrize("grams,count", [(500, 1), (1000, 2), (2000, 4)])
def test_loaves(grams, count):
    assert loaves(grams) == count


def test_dough(flour):
    assert dough(flour) == pytest.approx(1650)


def test_no_flour():
    with pytest.raises(ValueError, match="no dough"):
        dough(0)
