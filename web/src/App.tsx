import { useEffect, useState } from "react";

type Player = "light" | "dark";
type PieceKind = "man" | "dama";

type Piece = {
  id: string;
  player: Player;
  kind: PieceKind;
  value: number;
  position: { row: number; col: number };
};

type GameState = {
  turn: Player;
  move_number: number;
  scores: { light: number; dark: number };
  final_scores?: { light: number; dark: number } | null;
  is_over?: boolean;
  pieces: Piece[];
  winner: Player | null;
};

type Move = {
  piece_id: string;
  piece_kind: PieceKind;
  player: Player;
  from: { row: number; col: number };
  to: { row: number; col: number };
  path: Array<{ row: number; col: number }>;
  captures: Array<{
    piece_id: string;
    player: Player;
    kind: PieceKind;
    value: number;
    row: number;
    col: number;
  }>;
  is_capture: boolean;
};

type ScoreSheetEntry = {
  turn: number;
  player: Player;
  moveText: string;
  scoreText: string;
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const operators = [
  ["x", "", "÷", "", "-", "", "+", ""],
  ["", "÷", "", "x", "", "+", "", "-"],
  ["-", "", "+", "", "x", "", "÷", ""],
  ["", "+", "", "-", "", "÷", "", "x"],
  ["x", "", "÷", "", "-", "", "+", ""],
  ["", "÷", "", "x", "", "+", "", "-"],
  ["-", "", "+", "", "x", "", "÷", ""],
  ["", "+", "", "-", "", "÷", "", "x"],
];

const fallbackGame: GameState = {
  turn: "dark",
  move_number: 1,
  scores: { light: 0, dark: 0 },
  final_scores: null,
  is_over: false,
  winner: null,
  pieces: [
    { id: "dark-1", player: "dark", kind: "man", value: 3, position: { row: 0, col: 0 } },
    { id: "dark-2", player: "dark", kind: "man", value: 6, position: { row: 0, col: 2 } },
    { id: "dark-3", player: "dark", kind: "man", value: 9, position: { row: 0, col: 4 } },
    { id: "dark-4", player: "dark", kind: "man", value: 12, position: { row: 0, col: 6 } },
    { id: "dark-5", player: "dark", kind: "man", value: 8, position: { row: 1, col: 1 } },
    { id: "dark-6", player: "dark", kind: "man", value: 11, position: { row: 1, col: 3 } },
    { id: "dark-7", player: "dark", kind: "man", value: 4, position: { row: 1, col: 5 } },
    { id: "dark-8", player: "dark", kind: "man", value: 1, position: { row: 1, col: 7 } },
    { id: "dark-9", player: "dark", kind: "man", value: 5, position: { row: 2, col: 0 } },
    { id: "dark-10", player: "dark", kind: "man", value: 2, position: { row: 2, col: 2 } },
    { id: "dark-11", player: "dark", kind: "man", value: 7, position: { row: 2, col: 4 } },
    { id: "dark-12", player: "dark", kind: "man", value: 10, position: { row: 2, col: 6 } },
    { id: "light-1", player: "light", kind: "man", value: 10, position: { row: 5, col: 1 } },
    { id: "light-2", player: "light", kind: "man", value: 7, position: { row: 5, col: 3 } },
    { id: "light-3", player: "light", kind: "man", value: 2, position: { row: 5, col: 5 } },
    { id: "light-4", player: "light", kind: "man", value: 5, position: { row: 5, col: 7 } },
    { id: "light-5", player: "light", kind: "man", value: 1, position: { row: 6, col: 0 } },
    { id: "light-6", player: "light", kind: "man", value: 4, position: { row: 6, col: 2 } },
    { id: "light-7", player: "light", kind: "man", value: 11, position: { row: 6, col: 4 } },
    { id: "light-8", player: "light", kind: "man", value: 8, position: { row: 6, col: 6 } },
    { id: "light-9", player: "light", kind: "man", value: 12, position: { row: 7, col: 1 } },
    { id: "light-10", player: "light", kind: "man", value: 9, position: { row: 7, col: 3 } },
    { id: "light-11", player: "light", kind: "man", value: 6, position: { row: 7, col: 5 } },
    { id: "light-12", player: "light", kind: "man", value: 3, position: { row: 7, col: 7 } },
  ],
};

const fallbackMoves: Move[] = [];

function App() {
  const [game, setGame] = useState<GameState>(fallbackGame);
  const [moves, setMoves] = useState<Move[]>(fallbackMoves);
  const [selectedPieceId, setSelectedPieceId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState("Loading game state");
  const [isBusy, setIsBusy] = useState(false);
  const [usingFallback, setUsingFallback] = useState(false);
  const [lastMoveSummary, setLastMoveSummary] = useState<string | null>(null);
  const [scoreSheet, setScoreSheet] = useState<ScoreSheetEntry[]>([]);

  useEffect(() => {
    void refreshGame();
  }, []);

  async function refreshGame() {
    setIsBusy(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/game/legal-moves`);
      if (!response.ok) {
        throw new Error(`API returned ${response.status}`);
      }

      const payload = (await response.json()) as { game: GameState; moves: Move[] };
      setGame(payload.game);
      setMoves(payload.moves);
      setSelectedPieceId(null);
      setError(null);
      setUsingFallback(false);
      setStatus(`Turn: ${displayPlayer(payload.game.turn)}`);
    } catch (err) {
      setGame(fallbackGame);
      setMoves(fallbackMoves);
      setSelectedPieceId(null);
      setUsingFallback(true);
      setError(
        err instanceof Error
          ? `Backend unavailable at ${API_BASE_URL}. Showing local fallback board. ${err.message}`
          : `Backend unavailable at ${API_BASE_URL}. Showing local fallback board.`,
      );
      setStatus("Fallback board");
    } finally {
      setIsBusy(false);
    }
  }

  async function handleReset() {
    setIsBusy(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/game/reset`, { method: "POST" });
      if (!response.ok) {
        throw new Error(`Reset failed with ${response.status}`);
      }
      setScoreSheet([]);
      setLastMoveSummary("Board reset to the starting position.");
      await refreshGame();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reset failed");
      setIsBusy(false);
    }
  }

  async function handleCoinToss() {
    if (usingFallback || game.move_number !== 1) {
      return;
    }

    setIsBusy(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/game/coin-toss`, { method: "POST" });
      if (!response.ok) {
        const payload = (await response.json()) as { detail?: string };
        throw new Error(payload.detail ?? `Coin toss failed with ${response.status}`);
      }

      const payload = (await response.json()) as { game: GameState };
      setLastMoveSummary(`Starter coin: ${displayPlayer(payload.game.turn)} moves first.`);
      await refreshGame();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Coin toss failed");
      setIsBusy(false);
    }
  }

  async function handleCellClick(row: number, col: number) {
    const piece = pieceMap.get(keyFor(row, col));

    if (selectedPieceId) {
      const selectedMove = selectedMoves.find((move) => move.to.row === row && move.to.col === col);
      if (selectedMove) {
        await submitMove(selectedMove);
        return;
      }
    }

    if (!piece || usingFallback || piece.player !== game.turn) {
      setSelectedPieceId(null);
      return;
    }

    const pieceMoves = moves.filter((move) => move.piece_id === piece.id);
    setSelectedPieceId(pieceMoves.length > 0 ? piece.id : null);
  }

  async function submitMove(move: Move) {
    setIsBusy(true);
    try {
      const previousGame = game;
      const response = await fetch(`${API_BASE_URL}/api/v1/game/move`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          piece_id: move.piece_id,
          to: move.to,
        }),
      });

      if (!response.ok) {
        const payload = (await response.json()) as { detail?: string };
        throw new Error(payload.detail ?? `Move failed with ${response.status}`);
      }

      const movePayload = (await response.json()) as { game: GameState };
      const delta = scoreDelta(previousGame, movePayload.game, move.player);
      const movingPiece = previousGame.pieces.find((piece) => piece.id === move.piece_id);
      setLastMoveSummary(buildMoveSummary(move, delta));
      setScoreSheet((current) => [
        ...current,
        {
          turn: previousGame.move_number,
          player: move.player,
          moveText: formatScoreSheetMove(move, movingPiece),
          scoreText: delta === 0 ? "" : formatScore(delta),
        },
      ]);
      await refreshGame();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Move failed");
      setIsBusy(false);
    }
  }

  const pieceMap = new Map<string, Piece>();
  game.pieces.forEach((piece) => {
    pieceMap.set(keyFor(piece.position.row, piece.position.col), piece);
  });

  const selectedMoves = selectedPieceId ? moves.filter((move) => move.piece_id === selectedPieceId) : [];
  const selectedTargetMap = new Map(selectedMoves.map((move) => [keyFor(move.to.row, move.to.col), move]));
  const movablePieceIds = new Set(moves.map((move) => move.piece_id));
  const captureOnly = moves.some((move) => move.is_capture);
  const darkEntries = scoreSheet.filter((entry) => entry.player === "dark");
  const lightEntries = scoreSheet.filter((entry) => entry.player === "light");
  const rowCount = Math.max(darkEntries.length, lightEntries.length, 8);
  const displayedScores = game.is_over && game.final_scores ? game.final_scores : game.scores;

  return (
    <main className="page">
      <section className="hero">
        <p className="eyebrow">Counting Damath</p>
        <h1>Simulation Console</h1>
        <p className="lede">
          The board now talks to the backend engine, lists legal moves for the current player,
          and applies moves directly through the API.
        </p>
        <div className="hero-meta">
          <div className="starter-coin-stack">
            <div className="starter-coin-row">
              <button
                className="starter-coin"
                type="button"
                aria-label="Red and blue starter coin"
                onClick={() => void handleCoinToss()}
                disabled={isBusy || usingFallback || game.move_number !== 1}
                title={game.move_number !== 1 ? "Reset the board to toss again." : "Click to toss for the first move."}
              >
                <span className="coin-face red">R</span>
                <span className="coin-rim">Starter Coin</span>
                <span className="coin-face blue">B</span>
              </button>
              <button
                className="reset-button compact hero-reset"
                type="button"
                onClick={() => void handleReset()}
                disabled={isBusy || usingFallback}
              >
                Reset
              </button>
            </div>
            <p className="coin-caption">Use the yellow R/B coin toss to determine which side moves first.</p>
          </div>

          {!usingFallback ? (
            <div className={`notice hero-notice ${captureOnly ? "warning" : ""}`} aria-label="Turn status notice">
              <div>Turn: {displayPlayer(game.turn)}</div>
              <div>
                {captureOnly
                  ? "Forced capture is active. Only capture moves are legal this turn."
                  : "Select a current-turn piece to see legal destinations."}
              </div>
            </div>
          ) : null}

          {lastMoveSummary ? <div className="notice subtle hero-notice">{lastMoveSummary}</div> : null}
        </div>
      </section>

      <section className="game-shell">
        <section className="panel">
          <div className="panel-header">
            <h2>Board</h2>
            {!usingFallback ? (
              <div className="scoresheet-turn compact" aria-label="Current turn">
                <span className={`turn-indicator blue ${game.turn === "light" ? "active" : ""}`}>
                  Blue <span className="turn-dot" aria-hidden="true" />
                </span>
                <span className={`turn-indicator red ${game.turn === "dark" ? "active" : ""}`}>
                  Red <span className="turn-dot" aria-hidden="true" />
                </span>
              </div>
            ) : null}
          </div>

          {error ? <p>{error}</p> : null}

          <div className="board">
            {operators.flatMap((row, rowIndex) =>
              row.map((operator, colIndex) => {
                const piece = pieceMap.get(keyFor(rowIndex, colIndex));
                const move = selectedTargetMap.get(keyFor(rowIndex, colIndex));
                const isDarkSquare = (rowIndex + colIndex) % 2 === 1;
                const isSelected = piece?.id === selectedPieceId;
                const isTarget = selectedTargetMap.has(keyFor(rowIndex, colIndex));
                const isMovableCurrentTurnPiece = !!piece && !usingFallback && piece.player === game.turn && movablePieceIds.has(piece.id);

                return (
                  <button
                    key={keyFor(rowIndex, colIndex)}
                    className={`cell ${isDarkSquare ? "dark" : "light"} ${isSelected ? "selected" : ""} ${isTarget ? "target" : ""}`}
                    type="button"
                    onClick={() => void handleCellClick(rowIndex, colIndex)}
                    disabled={isBusy}
                  >
                    <span className="operator">{operator}</span>
                    {piece ? (
                      <div className={`piece ${piece.player} ${piece.kind === "dama" ? "dama" : ""} ${isMovableCurrentTurnPiece ? "active" : ""}`}>
                        {piece.kind === "dama" ? <span>D{piece.value}</span> : <span>{piece.value}</span>}
                      </div>
                    ) : null}
                    {move ? (
                      <span className={`target-badge ${move.is_capture ? "capture" : ""}`}>
                        {move.is_capture ? `${move.captures.length}x` : "go"}
                      </span>
                    ) : null}
                  </button>
                );
              }),
            )}
          </div>
        </section>

        <aside className="panel scoresheet-panel">
          <div className="scoresheet-header">
            <div className="scoresheet-title">Score Sheet</div>
            <div className="scoresheet-controls" aria-label="Score sheet controls">
              <div className="scoresheet-turn" aria-label="Current turn">
                <span className={`turn-indicator blue ${game.turn === "light" ? "active" : ""}`}>
                  Blue <span className="turn-dot" aria-hidden="true" />
                </span>
                <span className={`turn-indicator red ${game.turn === "dark" ? "active" : ""}`}>
                  Red <span className="turn-dot" aria-hidden="true" />
                </span>
              </div>
              <button
                className="reset-button compact"
                type="button"
                onClick={() => void handleReset()}
                disabled={isBusy || usingFallback}
              >
                Reset
              </button>
            </div>
          </div>
          <div className="scoresheet-frame">
            <div className="scoresheet-top">
              <div>
                <h3>Player 1</h3>
                <p>Red</p>
              </div>
              <div>
                <h3>Player 2</h3>
                <p>Blue</p>
              </div>
            </div>
            <div className="scoresheet-subhead">
              <span>Move</span>
              <span>Score</span>
              <span>Move</span>
              <span>Score</span>
            </div>
            <div className="scoresheet-body">
              {Array.from({ length: rowCount }, (_, index) => {
                const darkEntry = darkEntries[index];
                const lightEntry = lightEntries[index];
                return (
                  <div key={`row-${index}`} className="scoresheet-row">
                    <span className="move-cell">{darkEntry ? `${darkEntry.turn}. ${darkEntry.moveText}` : ""}</span>
                    <span className="score-cell">{darkEntry?.scoreText ?? ""}</span>
                    <span className="move-cell">{lightEntry ? `${lightEntry.turn}. ${lightEntry.moveText}` : ""}</span>
                    <span className="score-cell">{lightEntry?.scoreText ?? ""}</span>
                  </div>
                );
              })}
              <div className="scoresheet-row scoresheet-total" aria-label="Total scores">
                <span className="move-cell total-label">Total</span>
                <span className="score-cell">{formatScore(displayedScores.dark)}</span>
                <span className="move-cell total-label">Total</span>
                <span className="score-cell">{formatScore(displayedScores.light)}</span>
              </div>
            </div>
          </div>
        </aside>
      </section>
    </main>
  );
}

function keyFor(row: number, col: number) {
  return `${row}-${col}`;
}

function scoreDelta(previousGame: GameState, nextGame: GameState, player: Player) {
  if (player === "dark") {
    return nextGame.scores.dark - previousGame.scores.dark;
  }
  return nextGame.scores.light - previousGame.scores.light;
}

function buildMoveSummary(move: Move, delta: number) {
  const pieceLabel = formatPieceLabel(move.player, move.piece_id);
  if (!move.is_capture) {
    return `${pieceLabel} moved to (${move.to.row}, ${move.to.col}).`;
  }

  const captureLabel = `${move.captures.length} capture${move.captures.length === 1 ? "" : "s"}`;
  const scoreLabel = delta !== 0 ? ` Score ${formatScore(delta)}.` : "";
  return `${pieceLabel} completed ${captureLabel} to (${move.to.row}, ${move.to.col}).${scoreLabel}`;
}

function formatScoreSheetMove(move: Move, piece?: Piece) {
  const pieceLabel = piece ? `${displayPlayer(piece.player)} ${piece.value}` : formatPieceLabel(move.player, move.piece_id);

  if (!move.is_capture || move.captures.length === 0) {
    return `${pieceLabel} -> (${move.to.row}, ${move.to.col})`;
  }

  const operations = move.captures.map((capture, index) => {
    const step = move.path[index];
    const operatorSymbol = step ? formatOperationSymbol(operators[step.row][step.col]) : "?";
    return `${pieceLabel} ${operatorSymbol} ${displayPlayer(capture.player)} ${capture.value}`;
  });

  return `${operations.join(", ")} -> (${move.to.row}, ${move.to.col})`;
}

function formatOperationSymbol(operator: string) {
  if (operator === "x") {
    return "*";
  }
  if (operator === "Ã·") {
    return "/";
  }
  return operator;
}

function formatScore(value: number) {
  const rounded = Math.sign(value) * Math.round(Math.abs(value) + Number.EPSILON);
  const normalized = Object.is(rounded, -0) ? 0 : rounded;
  return `${normalized}`;
}

function displayPlayer(player: Player) {
  return player === "dark" ? "Red" : "Blue";
}

function formatPieceLabel(player: Player, pieceId: string) {
  return pieceId.replace(player, displayPlayer(player).toLowerCase());
}

export default App;
