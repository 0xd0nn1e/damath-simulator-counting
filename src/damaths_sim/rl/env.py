from __future__ import annotations

from damaths_sim.engine.board import initial_counting_state
from damaths_sim.engine.models import GameState


class CountingDamathEnv:
    """
    Minimal RL environment shell.

    This will later expose reset/step methods compatible with Gymnasium.
    """

    def reset(self) -> GameState:
        return initial_counting_state()
