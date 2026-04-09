from fastapi import HTTPException

import damaths_sim.api.main as api
from damaths_sim.api.schemas import MoveDestination, MoveRequest


def test_coin_toss_sets_turn_before_first_move() -> None:
    api.reset_game_state()
    response = api.coin_toss()
    assert response.game.move_number == 1
    assert response.game.turn in {"dark", "light"}


def test_coin_toss_rejected_after_first_move() -> None:
    api.reset_game_state()
    legal = api.get_legal_moves()
    assert legal.moves

    first_move = legal.moves[0]
    api.post_move(
        MoveRequest(
            piece_id=first_move["piece_id"],
            to=MoveDestination(**first_move["to"]),
        )
    )

    try:
        api.coin_toss()
    except HTTPException as exc:
        assert exc.status_code == 400
    else:
        raise AssertionError("Expected coin_toss to raise HTTPException(status_code=400)")
