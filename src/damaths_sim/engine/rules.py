from __future__ import annotations

from collections.abc import Iterable

from damaths_sim.engine.constants import BOARD_SIZE, EndReason, PieceKind, Player
from damaths_sim.engine.board import board_operator
from damaths_sim.engine.endgame import compute_final_scores, position_key
from damaths_sim.engine.models import GameState, Piece, Position
from damaths_sim.engine.scoring import apply_operator, round_score


Direction = tuple[int, int]

MAN_CAPTURE_DIRECTIONS: tuple[Direction, ...] = ((-1, -1), (-1, 1), (1, -1), (1, 1))
PLAYER_FORWARD_DIRECTIONS: dict[Player, tuple[Direction, ...]] = {
    Player.DARK: ((1, -1), (1, 1)),
    Player.LIGHT: ((-1, -1), (-1, 1)),
}
DAMA_DIRECTIONS: tuple[Direction, ...] = MAN_CAPTURE_DIRECTIONS


def legal_moves(state: GameState) -> list[dict]:
    if state.is_over:
        return []

    pieces_by_position = _pieces_by_position(state.pieces)
    active_pieces = [piece for piece in state.pieces if piece.player == state.turn]

    capture_moves: list[dict] = []
    simple_moves: list[dict] = []

    for piece in active_pieces:
        if piece.kind == PieceKind.DAMA:
            piece_capture_moves = _generate_dama_captures(piece, pieces_by_position)
            piece_simple_moves = _generate_dama_slides(piece, pieces_by_position)
        else:
            piece_capture_moves = _generate_man_captures(piece, pieces_by_position)
            piece_simple_moves = _generate_man_slides(piece, pieces_by_position)

        capture_moves.extend(piece_capture_moves)
        simple_moves.extend(piece_simple_moves)

    if capture_moves:
        preferred_captures = _filter_capture_priority(capture_moves)
        return _sort_moves(preferred_captures)

    return _sort_moves(simple_moves)


def apply_move(state: GameState, piece_id: str, to_row: int, to_col: int) -> GameState:
    if state.is_over:
        raise ValueError("Game is already over")

    if not state.position_counts:
        state.position_counts[position_key(state)] = 1

    legal = legal_moves(state)
    selected_move = next(
        (move for move in legal if move["piece_id"] == piece_id and move["to"] == {"row": to_row, "col": to_col}),
        None,
    )
    if selected_move is None:
        raise ValueError(f"Illegal move for piece {piece_id} to ({to_row}, {to_col})")

    pieces = [piece.model_copy(deep=True) for piece in state.pieces]
    piece_by_id = {piece.id: piece for piece in pieces}
    moving_piece = piece_by_id.get(piece_id)
    if moving_piece is None:
        raise ValueError(f"Piece not found: {piece_id}")

    captured_ids = {capture["piece_id"] for capture in selected_move["captures"]}
    remaining_pieces = [piece for piece in pieces if piece.id not in captured_ids and piece.id != piece_id]

    moving_piece.position = Position(row=to_row, col=to_col)
    moving_piece.kind = _promote_kind_if_needed(moving_piece)
    remaining_pieces.append(moving_piece)

    updated_scores = state.scores.model_copy(deep=True)
    score_delta = _score_move(piece_by_id[piece_id], selected_move)
    if moving_piece.player == Player.DARK:
        updated_scores.dark = round_score(updated_scores.dark + score_delta)
    else:
        updated_scores.light = round_score(updated_scores.light + score_delta)

    next_state = GameState(
        turn=_next_player(state.turn),
        move_number=state.move_number + 1,
        scores=updated_scores,
        pieces=remaining_pieces,
        winner=None,
        position_counts=dict(state.position_counts),
    )
    return evaluate_end_state(next_state)


def evaluate_end_state(state: GameState) -> GameState:
    """
    Updates terminal flags and winner/loser/tie when the game is ended.

    Implemented end conditions from `rules.txt`:
    - a player has no more chips to move (no legal moves)
    - the moves are repetitive (3x repetition of the same position + turn)

    The 20-minute timer condition is intentionally not implemented here; callers can
    enforce a wall-clock or move-limit policy externally.
    """
    if state.is_over:
        return state

    key = position_key(state)
    state.position_counts[key] = state.position_counts.get(key, 0) + 1
    if state.position_counts[key] >= 3:
        return _finalize_game(state, EndReason.REPETITION)

    if not legal_moves(state):
        return _finalize_game(state, EndReason.NO_MOVES)

    return state


def _finalize_game(state: GameState, reason: EndReason) -> GameState:
    totals = compute_final_scores(state)
    state.final_scores = totals
    state.is_over = True
    state.end_reason = reason

    if totals.dark > totals.light:
        state.winner = Player.DARK
        state.loser = Player.LIGHT
        state.is_tie = False
    elif totals.light > totals.dark:
        state.winner = Player.LIGHT
        state.loser = Player.DARK
        state.is_tie = False
    else:
        state.winner = None
        state.loser = None
        state.is_tie = True

    return state


def _generate_man_slides(piece: Piece, pieces_by_position: dict[tuple[int, int], Piece]) -> list[dict]:
    moves: list[dict] = []

    for row_delta, col_delta in PLAYER_FORWARD_DIRECTIONS[piece.player]:
        destination = (piece.position.row + row_delta, piece.position.col + col_delta)
        if not _in_bounds(*destination) or destination in pieces_by_position:
            continue
        moves.append(_build_move(piece, [destination], []))

    return moves


def _generate_dama_slides(piece: Piece, pieces_by_position: dict[tuple[int, int], Piece]) -> list[dict]:
    moves: list[dict] = []

    for row_delta, col_delta in DAMA_DIRECTIONS:
        row = piece.position.row + row_delta
        col = piece.position.col + col_delta

        while _in_bounds(row, col) and (row, col) not in pieces_by_position:
            moves.append(_build_move(piece, [(row, col)], []))
            row += row_delta
            col += col_delta

    return moves


def _generate_man_captures(piece: Piece, pieces_by_position: dict[tuple[int, int], Piece]) -> list[dict]:
    captures = _search_man_captures(piece, pieces_by_position)
    return captures


def _search_man_captures(
    piece: Piece,
    pieces_by_position: dict[tuple[int, int], Piece],
) -> list[dict]:
    capture_extensions: list[dict] = []
    found_capture = False

    for row_delta, col_delta in MAN_CAPTURE_DIRECTIONS:
        jumped_position = (piece.position.row + row_delta, piece.position.col + col_delta)
        landing_position = (piece.position.row + (2 * row_delta), piece.position.col + (2 * col_delta))

        if not _in_bounds(*jumped_position) or not _in_bounds(*landing_position):
            continue

        jumped_piece = pieces_by_position.get(jumped_position)
        if jumped_piece is None or jumped_piece.player == piece.player:
            continue

        if landing_position in pieces_by_position:
            continue

        found_capture = True
        next_piece = piece.model_copy(deep=True)
        next_piece.position = Position(row=landing_position[0], col=landing_position[1])
        next_board = _clone_without_positions(pieces_by_position, [jumped_position, (piece.position.row, piece.position.col)])
        next_board[landing_position] = next_piece

        tail_moves = _search_man_captures(next_piece, next_board)
        if tail_moves:
            for tail_move in tail_moves:
                capture_extensions.append(
                    _build_move(
                        piece,
                        [landing_position, *_path_tuples(tail_move["path"])],
                        [jumped_piece, *_pieces_from_capture_entries(tail_move["captures"])],
                    )
                )
        else:
            capture_extensions.append(_build_move(piece, [landing_position], [jumped_piece]))

    if found_capture:
        return capture_extensions

    return []


def _generate_dama_captures(piece: Piece, pieces_by_position: dict[tuple[int, int], Piece]) -> list[dict]:
    return _search_dama_captures(piece, pieces_by_position)


def _search_dama_captures(
    piece: Piece,
    pieces_by_position: dict[tuple[int, int], Piece],
) -> list[dict]:
    capture_extensions: list[dict] = []
    found_capture = False

    for row_delta, col_delta in DAMA_DIRECTIONS:
        row = piece.position.row + row_delta
        col = piece.position.col + col_delta
        encountered_enemy: Piece | None = None

        while _in_bounds(row, col):
            occupant = pieces_by_position.get((row, col))

            if occupant is None:
                if encountered_enemy is not None:
                    found_capture = True
                    landing_position = (row, col)
                    next_piece = piece.model_copy(deep=True)
                    next_piece.position = Position(row=row, col=col)
                    next_board = _clone_without_positions(
                        pieces_by_position,
                        [(encountered_enemy.position.row, encountered_enemy.position.col), (piece.position.row, piece.position.col)],
                    )
                    next_board[landing_position] = next_piece

                    tail_moves = _search_dama_captures(next_piece, next_board)
                    if tail_moves:
                        for tail_move in tail_moves:
                            capture_extensions.append(
                                _build_move(
                                    piece,
                                    [landing_position, *_path_tuples(tail_move["path"])],
                                    [encountered_enemy, *_pieces_from_capture_entries(tail_move["captures"])],
                                )
                            )
                    else:
                        capture_extensions.append(_build_move(piece, [landing_position], [encountered_enemy]))

                row += row_delta
                col += col_delta
                continue

            if occupant.player == piece.player:
                break

            if encountered_enemy is not None:
                break

            encountered_enemy = occupant
            row += row_delta
            col += col_delta

    if found_capture:
        return capture_extensions

    return []


def _filter_capture_priority(capture_moves: list[dict]) -> list[dict]:
    filtered = capture_moves

    if any(move["piece_kind"] == PieceKind.DAMA for move in filtered):
        filtered = [move for move in filtered if move["piece_kind"] == PieceKind.DAMA]

    max_capture_count = max(len(move["captures"]) for move in filtered)
    filtered = [move for move in filtered if len(move["captures"]) == max_capture_count]

    return filtered


def _build_move(piece: Piece, path: list[tuple[int, int]], captures: Iterable[Piece]) -> dict:
    captures_list = list(captures)
    destination_row, destination_col = path[-1]
    return {
        "piece_id": piece.id,
        "piece_kind": piece.kind,
        "player": piece.player,
        "from": {"row": piece.position.row, "col": piece.position.col},
        "to": {"row": destination_row, "col": destination_col},
        "path": [{"row": row, "col": col} for row, col in path],
        "captures": [
            {
                "piece_id": captured_piece.id,
                "player": captured_piece.player,
                "kind": captured_piece.kind,
                "value": captured_piece.value,
                "row": captured_piece.position.row,
                "col": captured_piece.position.col,
            }
            for captured_piece in captures_list
        ],
        "is_capture": bool(captures_list),
    }


def _score_move(piece: Piece, move: dict) -> float:
    if not move["captures"]:
        return 0

    total_score = 0.0
    current_kind = piece.kind
    for step, capture in zip(move["path"], move["captures"], strict=True):
        operator_symbol = board_operator(step["row"], step["col"])
        if operator_symbol is None:
            continue

        capture_score = apply_operator(piece.value, capture["value"], operator_symbol)
        capture_kind = capture["kind"]
        if current_kind == PieceKind.DAMA and capture_kind == PieceKind.DAMA:
            capture_score *= 4
        elif current_kind == PieceKind.DAMA or capture_kind == PieceKind.DAMA:
            capture_score *= 2
        capture_score = round_score(capture_score)
        total_score = round_score(total_score + capture_score)

    return total_score


def _pieces_by_position(pieces: Iterable[Piece]) -> dict[tuple[int, int], Piece]:
    return {(piece.position.row, piece.position.col): piece for piece in pieces}


def _clone_without_positions(
    pieces_by_position: dict[tuple[int, int], Piece],
    removed_positions: list[tuple[int, int]],
) -> dict[tuple[int, int], Piece]:
    next_board = dict(pieces_by_position)
    for position in removed_positions:
        next_board.pop(position, None)
    return next_board


def _pieces_from_capture_entries(captures: list[dict]) -> list[Piece]:
    return [
        Piece(
            id=capture["piece_id"],
            player=capture["player"],
            kind=capture["kind"],
            value=capture["value"],
            position=Position(row=capture["row"], col=capture["col"]),
        )
        for capture in captures
    ]


def _path_tuples(path: list[dict]) -> list[tuple[int, int]]:
    return [(step["row"], step["col"]) for step in path]


def _sort_moves(moves: list[dict]) -> list[dict]:
    return sorted(
        moves,
        key=lambda move: (
            move["piece_id"],
            move["to"]["row"],
            move["to"]["col"],
            len(move["captures"]),
            tuple((step["row"], step["col"]) for step in move["path"]),
        ),
    )


def _promote_kind_if_needed(piece: Piece) -> PieceKind:
    if piece.kind == PieceKind.DAMA:
        return PieceKind.DAMA

    if piece.player == Player.DARK and (piece.position.row, piece.position.col) in {(7, 1), (7, 3), (7, 5), (7, 7)}:
        return PieceKind.DAMA

    if piece.player == Player.LIGHT and (piece.position.row, piece.position.col) in {(0, 0), (0, 2), (0, 4), (0, 6)}:
        return PieceKind.DAMA

    return PieceKind.MAN


def _next_player(player: Player) -> Player:
    return Player.LIGHT if player == Player.DARK else Player.DARK


def _in_bounds(row: int, col: int) -> bool:
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE
