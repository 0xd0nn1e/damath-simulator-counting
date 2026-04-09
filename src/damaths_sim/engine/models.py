from __future__ import annotations

from pydantic import BaseModel, Field

from damaths_sim.engine.constants import EndReason, PieceKind, Player


class Position(BaseModel):
    row: int = Field(ge=0, le=7)
    col: int = Field(ge=0, le=7)


class Piece(BaseModel):
    id: str
    player: Player
    kind: PieceKind = PieceKind.MAN
    value: int
    position: Position


class ScoreBoard(BaseModel):
    light: float = 0
    dark: float = 0


class GameState(BaseModel):
    turn: Player
    move_number: int = 1
    scores: ScoreBoard
    final_scores: ScoreBoard | None = None
    pieces: list[Piece]
    winner: Player | None = None
    loser: Player | None = None
    is_over: bool = False
    is_tie: bool = False
    end_reason: EndReason | None = None
    position_counts: dict[str, int] = Field(default_factory=dict, exclude=True)
