import warnings


def dough(flour: int, water: float = 0.65) -> float:
    if flour <= 0:
        raise ValueError(f"no dough with {flour} g of flour")
    return flour * (1 + water)


def loaves(flour: int, each: int = 800) -> int:
    return int(dough(flour) // each)


def old_name(flour):
    warnings.warn("old_name is gone in 2.0, use dough", DeprecationWarning, stacklevel=2)
    return dough(flour)
