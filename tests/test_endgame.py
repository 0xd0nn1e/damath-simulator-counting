import pytest

from damaths_sim.engine.constants import EndReason, PieceKind, Player
from damaths_sim.engine.endgame import position_key
from damaths_sim.engine.models import GameState, Piece, Position, ScoreBoard
from damaths_sim.engine.rules import apply_move, evaluate_end_state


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


def test_game_ends_when_current_player_has_no_legal_moves() -> None:
    state = _state(_piece("dark-stuck", Player.DARK, 7, 7, value=3), turn=Player.DARK)

    ended = evaluate_end_state(state)

    assert ended.is_over is True
    assert ended.end_reason == EndReason.NO_MOVES
    assert ended.winner == Player.DARK
    assert ended.loser == Player.LIGHT
    assert ended.is_tie is False
    assert ended.final_scores is not None
    assert ended.final_scores.dark == 3
    assert ended.final_scores.light == 0


def test_apply_move_finalizes_game_when_opponent_has_no_pieces() -> None:
    # Dark captures Light's last chip.
    state = _state(
        _piece("dark-man", Player.DARK, 2, 2, value=8),
        _piece("light-man", Player.LIGHT, 3, 3, value=2),
        turn=Player.DARK,
    )

    updated = apply_move(state, "dark-man", 4, 4)

    assert updated.is_over is True
    assert updated.end_reason == EndReason.NO_MOVES
    assert updated.winner == Player.DARK
    assert updated.loser == Player.LIGHT
    assert updated.scores.dark == pytest.approx(6.0)
    assert updated.final_scores is not None
    assert updated.final_scores.dark == pytest.approx(14.0)
    assert updated.final_scores.light == pytest.approx(0.0)


def test_repetition_ends_game_on_third_occurrence() -> None:
    state = _state(_piece("dark-dama", Player.DARK, 3, 3, value=1, kind=PieceKind.DAMA), turn=Player.DARK)
    key = position_key(state)
    state.position_counts[key] = 2

    ended = evaluate_end_state(state)

    assert ended.is_over is True
    assert ended.end_reason == EndReason.REPETITION
    assert ended.final_scores is not None
    assert ended.final_scores.dark == 2
