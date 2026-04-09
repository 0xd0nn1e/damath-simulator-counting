from __future__ import annotations

import random

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from damaths_sim.api.schemas import GameStateResponse, HealthResponse, LegalMovesResponse, MoveRequest
from damaths_sim.engine.board import initial_counting_state
from damaths_sim.engine.constants import Player
from damaths_sim.engine.models import GameState
from damaths_sim.engine.rules import apply_move, legal_moves

app = FastAPI(title="Counting Damath Simulator API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_current_game: GameState = initial_counting_state()
_history: list[GameState] = []


def reset_game_state() -> GameState:
    global _current_game
    _history.clear()
    _current_game = initial_counting_state()
    return _current_game


def get_game_state() -> GameState:
    return _current_game


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/api/v1/game/initial-state", response_model=GameStateResponse)
def get_initial_state() -> GameStateResponse:
    return GameStateResponse(game=initial_counting_state())


@app.get("/api/v1/game/state", response_model=GameStateResponse)
def get_current_state() -> GameStateResponse:
    return GameStateResponse(game=get_game_state())


@app.post("/api/v1/game/reset", response_model=GameStateResponse)
def reset_game() -> GameStateResponse:
    return GameStateResponse(game=reset_game_state())


@app.get("/api/v1/game/legal-moves", response_model=LegalMovesResponse)
def get_legal_moves() -> LegalMovesResponse:
    game = get_game_state()
    return LegalMovesResponse(game=game, moves=legal_moves(game))


@app.post("/api/v1/game/move", response_model=GameStateResponse)
def post_move(payload: MoveRequest) -> GameStateResponse:
    global _current_game

    try:
        _history.append(_current_game.model_copy(deep=True))
        _current_game = apply_move(_current_game, payload.piece_id, payload.to.row, payload.to.col)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return GameStateResponse(game=_current_game)


@app.post("/api/v1/game/coin-toss", response_model=GameStateResponse)
def coin_toss() -> GameStateResponse:
    global _current_game

    game = get_game_state()
    if game.move_number != 1:
        raise HTTPException(
            status_code=400,
            detail="Starter coin is only available before the first move. Reset the game to toss again.",
        )

    starter = random.choice([Player.DARK, Player.LIGHT])
    _history.append(game.model_copy(deep=True))
    next_state = game.model_copy(deep=True)
    next_state.turn = starter
    _current_game = next_state

    return GameStateResponse(game=_current_game)


@app.post("/api/v1/game/undo", response_model=GameStateResponse)
def undo_last_action() -> GameStateResponse:
    global _current_game

    if not _history:
        raise HTTPException(status_code=400, detail="No moves to undo.")

    _current_game = _history.pop()
    return GameStateResponse(game=_current_game)
