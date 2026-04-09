from __future__ import annotations

from pydantic import BaseModel

from damaths_sim.engine.models import GameState


class HealthResponse(BaseModel):
    status: str


class MoveDestination(BaseModel):
    row: int
    col: int


class MoveRequest(BaseModel):
    piece_id: str
    to: MoveDestination


class GameStateResponse(BaseModel):
    game: GameState


class LegalMovesResponse(BaseModel):
    game: GameState
    moves: list[dict]
