from __future__ import annotations

import math

from damaths_sim.engine.constants import Operator


def round_score(value: float) -> float:
    floored = math.floor(value)
    return 0.0 if floored == 0 else float(floored)


def apply_operator(left: float, right: float, operator_symbol: str) -> float:
    if operator_symbol == Operator.ADD:
        return left + right
    if operator_symbol == Operator.SUB:
        return abs(left - right)
    if operator_symbol == Operator.MUL:
        return left * right
    if operator_symbol == Operator.DIV:
        if right == 0:
            raise ZeroDivisionError("Cannot divide by zero in Damath scoring")
        return left / right
    raise ValueError(f"Unsupported operator: {operator_symbol}")
