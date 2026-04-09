from damaths_sim.engine.board import board_operator, initial_counting_state
from damaths_sim.engine.constants import BOARD_OPERATORS, BOARD_SIZE, Player


def test_board_operator_layout_has_expected_shape() -> None:
    assert len(BOARD_OPERATORS) == BOARD_SIZE
    assert all(len(row) == BOARD_SIZE for row in BOARD_OPERATORS)


def test_initial_state_has_24_pieces() -> None:
    state = initial_counting_state()
    assert len(state.pieces) == 24


def test_initial_state_starts_with_dark_turn() -> None:
    state = initial_counting_state()
    assert state.turn == Player.DARK


def test_initial_state_matches_reference_opening_positions() -> None:
    state = initial_counting_state()
    values_by_position = {(piece.position.row, piece.position.col): piece.value for piece in state.pieces}

    assert values_by_position[(0, 0)] == 3
    assert values_by_position[(0, 2)] == 6
    assert values_by_position[(0, 4)] == 9
    assert values_by_position[(0, 6)] == 12
    assert values_by_position[(1, 1)] == 8
    assert values_by_position[(1, 3)] == 11
    assert values_by_position[(1, 5)] == 4
    assert values_by_position[(1, 7)] == 1
    assert values_by_position[(2, 0)] == 5
    assert values_by_position[(2, 2)] == 2
    assert values_by_position[(2, 4)] == 7
    assert values_by_position[(2, 6)] == 10
    assert values_by_position[(5, 1)] == 10
    assert values_by_position[(5, 3)] == 7
    assert values_by_position[(5, 5)] == 2
    assert values_by_position[(5, 7)] == 5
    assert values_by_position[(6, 0)] == 1
    assert values_by_position[(6, 2)] == 4
    assert values_by_position[(6, 4)] == 11
    assert values_by_position[(6, 6)] == 8
    assert values_by_position[(7, 1)] == 12
    assert values_by_position[(7, 3)] == 9
    assert values_by_position[(7, 5)] == 6
    assert values_by_position[(7, 7)] == 3


def test_board_operator_known_values() -> None:
    assert board_operator(0, 0) == "x"
    assert board_operator(0, 2) == "\u00f7"
    assert board_operator(7, 7) == "x"
