from damaths_sim.engine.constants import PieceKind, Player
from damaths_sim.engine.models import GameState, Piece, Position, ScoreBoard
import pytest

from damaths_sim.engine.rules import apply_move, legal_moves


def _state(*pieces: Piece, turn: Player) -> GameState:
    return GameState(turn=turn, scores=ScoreBoard(), pieces=list(pieces))


def _piece(
    piece_id: str,
    player: Player,
    row: int,
    col: int,
    value: int = 1,
    kind: PieceKind = PieceKind.MAN,
) -> Piece:
    return Piece(id=piece_id, player=player, value=value, kind=kind, position=Position(row=row, col=col))


def test_initial_dark_moves_are_forward_diagonals_from_front_rank() -> None:
    state = _state(
        _piece("dark-1", Player.DARK, 0, 0, value=3),
        _piece("dark-2", Player.DARK, 0, 2, value=6),
        _piece("dark-3", Player.DARK, 0, 4, value=9),
        _piece("dark-4", Player.DARK, 0, 6, value=12),
        _piece("dark-5", Player.DARK, 1, 1, value=8),
        _piece("dark-6", Player.DARK, 1, 3, value=11),
        _piece("dark-7", Player.DARK, 1, 5, value=4),
        _piece("dark-8", Player.DARK, 1, 7, value=1),
        _piece("dark-9", Player.DARK, 2, 0, value=5),
        _piece("dark-10", Player.DARK, 2, 2, value=2),
        _piece("dark-11", Player.DARK, 2, 4, value=7),
        _piece("dark-12", Player.DARK, 2, 6, value=10),
        _piece("light-1", Player.LIGHT, 5, 1, value=10),
        _piece("light-2", Player.LIGHT, 5, 3, value=7),
        _piece("light-3", Player.LIGHT, 5, 5, value=2),
        _piece("light-4", Player.LIGHT, 5, 7, value=5),
        _piece("light-5", Player.LIGHT, 6, 0, value=1),
        _piece("light-6", Player.LIGHT, 6, 2, value=4),
        _piece("light-7", Player.LIGHT, 6, 4, value=11),
        _piece("light-8", Player.LIGHT, 6, 6, value=8),
        _piece("light-9", Player.LIGHT, 7, 1, value=12),
        _piece("light-10", Player.LIGHT, 7, 3, value=9),
        _piece("light-11", Player.LIGHT, 7, 5, value=6),
        _piece("light-12", Player.LIGHT, 7, 7, value=3),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    assert len(moves) == 7
    destinations = {(move["piece_id"], move["to"]["row"], move["to"]["col"]) for move in moves}
    assert ("dark-9", 3, 1) in destinations
    assert ("dark-10", 3, 1) in destinations
    assert ("dark-10", 3, 3) in destinations
    assert ("dark-11", 3, 3) in destinations
    assert ("dark-11", 3, 5) in destinations
    assert ("dark-12", 3, 5) in destinations
    assert ("dark-12", 3, 7) in destinations


def test_mandatory_capture_filters_out_simple_moves() -> None:
    state = _state(
        _piece("dark-man", Player.DARK, 2, 2),
        _piece("light-blocker", Player.LIGHT, 3, 3),
        _piece("dark-other", Player.DARK, 1, 1),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    assert len(moves) == 1
    assert moves[0]["piece_id"] == "dark-man"
    assert moves[0]["is_capture"] is True
    assert moves[0]["to"] == {"row": 4, "col": 4}
    assert len(moves[0]["captures"]) == 1


def test_man_can_capture_backward() -> None:
    state = _state(
        _piece("dark-man", Player.DARK, 4, 4),
        _piece("light-man", Player.LIGHT, 3, 3),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    assert len(moves) == 1
    assert moves[0]["to"] == {"row": 2, "col": 2}
    assert moves[0]["captures"][0]["piece_id"] == "light-man"


def test_greater_capture_count_is_required() -> None:
    state = _state(
        _piece("dark-double", Player.DARK, 4, 2),
        _piece("light-a", Player.LIGHT, 3, 3),
        _piece("light-b", Player.LIGHT, 1, 5),
        _piece("dark-single", Player.DARK, 2, 6),
        _piece("light-c", Player.LIGHT, 3, 5),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    assert len(moves) == 3
    assert all(len(move["captures"]) == 2 for move in moves)
    assert {move["piece_id"] for move in moves} == {"dark-double", "dark-single"}


def test_dama_slides_across_all_open_diagonals() -> None:
    state = _state(_piece("dark-dama", Player.DARK, 3, 3, kind=PieceKind.DAMA), turn=Player.DARK)

    moves = legal_moves(state)

    assert len(moves) == 13
    destinations = {(move["to"]["row"], move["to"]["col"]) for move in moves}
    assert (0, 0) in destinations
    assert (0, 6) in destinations
    assert (6, 0) in destinations
    assert (7, 7) in destinations


def test_dama_slides_are_blocked_by_any_piece() -> None:
    state = _state(
        _piece("dark-dama", Player.DARK, 2, 2, kind=PieceKind.DAMA),
        _piece("dark-blocker", Player.DARK, 4, 4),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    # The (3,3) square is still reachable, but the blocker at (4,4) stops further slides.
    destinations = {
        (move["to"]["row"], move["to"]["col"])
        for move in moves
        if move["piece_id"] == "dark-dama" and not move["is_capture"]
    }
    assert (3, 3) in destinations
    assert (5, 5) not in destinations
    assert (6, 6) not in destinations
    assert (7, 7) not in destinations


def test_dama_can_capture_and_land_on_any_empty_square_beyond_target() -> None:
    state = _state(
        _piece("dark-dama", Player.DARK, 2, 2, kind=PieceKind.DAMA),
        _piece("light-man", Player.LIGHT, 4, 4),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    assert moves
    assert all(move["piece_id"] == "dark-dama" for move in moves)
    assert all(move["is_capture"] for move in moves)

    destinations = {(move["to"]["row"], move["to"]["col"]) for move in moves}
    assert destinations.issuperset({(5, 5), (6, 6), (7, 7)})

    for move in moves:
        assert len(move["captures"]) == 1
        assert move["captures"][0]["piece_id"] == "light-man"


def test_dama_capture_is_not_legal_without_an_empty_landing_square() -> None:
    state = _state(
        _piece("dark-dama", Player.DARK, 2, 2, kind=PieceKind.DAMA),
        _piece("light-man", Player.LIGHT, 3, 3),
        _piece("dark-blocker", Player.DARK, 4, 4),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    # The enemy is seen, but there is no empty square beyond it along that diagonal.
    dama_moves = [move for move in moves if move["piece_id"] == "dark-dama"]
    assert dama_moves
    assert all(not move["is_capture"] for move in dama_moves)
    assert all(move["captures"] == [] for move in dama_moves)


def test_dama_capture_prevails_over_man_capture() -> None:
    state = _state(
        _piece("dark-man", Player.DARK, 2, 4),
        _piece("dark-dama", Player.DARK, 4, 0, kind=PieceKind.DAMA),
        _piece("light-for-man", Player.LIGHT, 3, 5),
        _piece("light-for-dama", Player.LIGHT, 3, 1),
        turn=Player.DARK,
    )

    moves = legal_moves(state)

    assert moves
    assert all(move["piece_id"] == "dark-dama" for move in moves)
    assert all(move["is_capture"] for move in moves)


def test_apply_move_updates_position_turn_and_move_number() -> None:
    state = _state(_piece("dark-man", Player.DARK, 2, 2), turn=Player.DARK)

    updated = apply_move(state, "dark-man", 3, 1)

    moved_piece = next(piece for piece in updated.pieces if piece.id == "dark-man")
    assert moved_piece.position.row == 3
    assert moved_piece.position.col == 1
    assert updated.turn == Player.LIGHT
    assert updated.move_number == 2


def test_apply_move_removes_captured_piece_and_adds_score() -> None:
    state = _state(
        _piece("dark-man", Player.DARK, 2, 2, value=8),
        _piece("light-man", Player.LIGHT, 3, 3, value=2),
        turn=Player.DARK,
    )

    updated = apply_move(state, "dark-man", 4, 4)

    assert all(piece.id != "light-man" for piece in updated.pieces)
    assert updated.scores.dark == 6
    assert updated.scores.light == 0


def test_apply_move_promotes_light_piece_to_dama() -> None:
    state = _state(_piece("light-man", Player.LIGHT, 1, 5), turn=Player.LIGHT)

    updated = apply_move(state, "light-man", 0, 6)

    moved_piece = next(piece for piece in updated.pieces if piece.id == "light-man")
    assert moved_piece.kind == PieceKind.DAMA


def test_apply_move_promotes_dark_piece_to_dama() -> None:
    state = _state(_piece("dark-man", Player.DARK, 6, 2), turn=Player.DARK)

    updated = apply_move(state, "dark-man", 7, 1)

    moved_piece = next(piece for piece in updated.pieces if piece.id == "dark-man")
    assert moved_piece.kind == PieceKind.DAMA


def test_apply_move_rejects_illegal_destination() -> None:
    state = _state(_piece("dark-man", Player.DARK, 2, 2), turn=Player.DARK)

    with pytest.raises(ValueError, match="Illegal move"):
        apply_move(state, "dark-man", 4, 4)


def test_apply_move_rounds_division_capture_score_to_three_decimals() -> None:
    state = _state(
        _piece("dark-man", Player.DARK, 2, 0, value=1),
        _piece("light-man", Player.LIGHT, 1, 1, value=3),
        turn=Player.DARK,
    )

    updated = apply_move(state, "dark-man", 0, 2)

    assert updated.scores.dark == 0.333


def test_apply_move_rounds_dama_division_capture_score_to_three_decimals() -> None:
    state = _state(
        _piece("dark-dama", Player.DARK, 2, 0, value=1, kind=PieceKind.DAMA),
        _piece("light-man", Player.LIGHT, 1, 1, value=3),
        turn=Player.DARK,
    )

    updated = apply_move(state, "dark-dama", 0, 2)

    assert updated.scores.dark == 0.667
