from __future__ import annotations

from enum import StrEnum


BOARD_SIZE = 8


class Player(StrEnum):
    LIGHT = "light"
    DARK = "dark"


class PieceKind(StrEnum):
    MAN = "man"
    DAMA = "dama"


class Operator(StrEnum):
    ADD = "+"
    SUB = "-"
    MUL = "x"
    DIV = "\u00f7"


class EndReason(StrEnum):
    NO_MOVES = "no_moves"
    REPETITION = "repetition"


# Operation layout taken from the official Damath board image.
BOARD_OPERATORS: tuple[tuple[str | None, ...], ...] = (
    ("x", None, "\u00f7", None, "-", None, "+", None),
    (None, "\u00f7", None, "x", None, "+", None, "-"),
    ("-", None, "+", None, "x", None, "\u00f7", None),
    (None, "+", None, "-", None, "\u00f7", None, "x"),
    ("x", None, "\u00f7", None, "-", None, "+", None),
    (None, "\u00f7", None, "x", None, "+", None, "-"),
    ("-", None, "+", None, "x", None, "\u00f7", None),
    (None, "+", None, "-", None, "\u00f7", None, "x"),
)


# Counting Damath chip values arranged to match the official opening position.
COUNTING_DAMATH_VALUES: tuple[int, ...] = (10, 7, 2, 5, 1, 4, 11, 8, 12, 9, 6, 3)
