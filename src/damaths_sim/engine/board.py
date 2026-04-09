from __future__ import annotations

from damaths_sim.engine.constants import BOARD_OPERATORS, BOARD_SIZE, COUNTING_DAMATH_VALUES, Player
from damaths_sim.engine.endgame import position_key
from damaths_sim.engine.models import GameState, Piece, Position, ScoreBoard


LIGHT_START_SQUARES: tuple[tuple[int, int], ...] = (
    (5, 1), (5, 3), (5, 5), (5, 7),
    (6, 0), (6, 2), (6, 4), (6, 6),
    (7, 1), (7, 3), (7, 5), (7, 7),
)

DARK_START_SQUARES: tuple[tuple[int, int], ...] = (
    (0, 0), (0, 2), (0, 4), (0, 6),
    (1, 1), (1, 3), (1, 5), (1, 7),
    (2, 0), (2, 2), (2, 4), (2, 6),
)


def initial_counting_state() -> GameState:
    pieces: list[Piece] = []
    reflected_values = tuple(reversed(COUNTING_DAMATH_VALUES))

    for index, ((row, col), value) in enumerate(zip(DARK_START_SQUARES, reflected_values, strict=True), start=1):
        pieces.append(
            Piece(
                id=f"dark-{index}",
                player=Player.DARK,
                value=value,
                position=Position(row=row, col=col),
            )
        )

    for index, ((row, col), value) in enumerate(zip(LIGHT_START_SQUARES, COUNTING_DAMATH_VALUES, strict=True), start=1):
        pieces.append(
            Piece(
                id=f"light-{index}",
                player=Player.LIGHT,
                value=value,
                position=Position(row=row, col=col),
            )
        )

    state = GameState(turn=Player.DARK, scores=ScoreBoard(), pieces=pieces)
    state.position_counts[position_key(state)] = 1
    return state


def board_operator(row: int, col: int) -> str | None:
    _validate_position(row, col)
    return BOARD_OPERATORS[row][col]


def _validate_position(row: int, col: int) -> None:
    if row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE:
        raise ValueError(f"Position out of bounds: ({row}, {col})")
