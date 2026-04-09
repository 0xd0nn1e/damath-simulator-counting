import pytest
from fastapi import HTTPException

from damaths_sim.api.main import get_current_state, get_legal_moves, post_move, reset_game
from damaths_sim.api.schemas import MoveDestination, MoveRequest


def setup_function() -> None:
    reset_game()


def test_get_current_state_returns_live_game() -> None:
    response = get_current_state()

    assert response.game.turn == "dark"
    assert len(response.game.pieces) == 24


def test_get_legal_moves_returns_available_moves() -> None:
    response = get_legal_moves()

    assert response.game.turn == "dark"
    assert response.moves
    assert all("piece_id" in move for move in response.moves)


def test_post_move_updates_current_game_state() -> None:
    post_move(MoveRequest(piece_id="dark-9", to=MoveDestination(row=3, col=1)))

    state_response = get_current_state()
    moved_piece = next(piece for piece in state_response.game.pieces if piece.id == "dark-9")
    assert moved_piece.position.row == 3
    assert moved_piece.position.col == 1
    assert state_response.game.turn == "light"


def test_post_move_rejects_illegal_move() -> None:
    with pytest.raises(HTTPException, match="400"):
        post_move(MoveRequest(piece_id="dark-1", to=MoveDestination(row=7, col=7)))


def test_reset_restores_starting_position() -> None:
    post_move(MoveRequest(piece_id="dark-9", to=MoveDestination(row=3, col=1)))

    response = reset_game()

    piece = next(piece for piece in response.game.pieces if piece.id == "dark-9")
    assert piece.position.row == 2
    assert piece.position.col == 0
    assert response.game.turn == "dark"
