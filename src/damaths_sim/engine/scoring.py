from __future__ import annotations

from damaths_sim.engine.constants import Operator


SCORE_DECIMAL_PLACES = 3


def round_score(value: float) -> float:
    rounded = round(value, SCORE_DECIMAL_PLACES)
    return 0.0 if rounded == 0 else rounded


def apply_operator(left: float, right: float, operator_symbol: str) -> float:
    if operator_symbol == Operator.ADD:
        return left + right
    if operator_symbol == Operator.SUB:
        return left - right
    if operator_symbol == Operator.MUL:
        return left * right
    if operator_symbol == Operator.DIV:
        if right == 0:
            raise ZeroDivisionError("Cannot divide by zero in Damath scoring")
        return left / right
    raise ValueError(f"Unsupported operator: {operator_symbol}")
