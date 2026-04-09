from __future__ import annotations

from damaths_sim.engine.constants import PieceKind, Player
from damaths_sim.engine.models import GameState, ScoreBoard


def position_key(state: GameState) -> str:
    """
    Canonical, stable key for repetition detection.

    Includes turn + every piece's identity and board placement.
    """
    pieces = sorted(
        state.pieces,
        key=lambda piece: (
            piece.player,
            piece.id,
            piece.kind,
            piece.value,
            piece.position.row,
            piece.position.col,
        ),
    )
    parts: list[str] = [f"turn={state.turn}"]
    for piece in pieces:
        parts.append(
            f"{piece.player}:{piece.id}:{piece.kind}:{piece.value}:{piece.position.row},{piece.position.col}"
        )
    return "|".join(parts)


def compute_final_scores(state: GameState) -> ScoreBoard:
    totals = state.scores.model_copy(deep=True)

    for piece in state.pieces:
        value = piece.value * (2 if piece.kind == PieceKind.DAMA else 1)
        if piece.player == Player.DARK:
            totals.dark += value
        else:
            totals.light += value

    return totals
