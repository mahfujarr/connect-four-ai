const boardElement = document.getElementById("board");
const statusElement = document.getElementById("status");
const modeSelector = document.getElementById("mode");
const restartButton = document.getElementById("restart");

const historyElement = document.getElementById("move-history");
const replayBoardElement = document.getElementById("replay-board");

let currentState = null;
let moveHistory = [];
let replayIndex = 0;
let busy = false;

const ROWS = 6;
const COLS = 7;

async function getGameState() {
  try {
    const response = await fetch("/api/state");

    if (!response.ok) {
      throw new Error("Could not load game state.");
    }

    currentState = await response.json();

    modeSelector.value = currentState.mode;

    renderBoard(currentState.board);
    updateStatus();

    await loadHistory();
  } catch (error) {
    statusElement.textContent = error.message;
    console.error(error);
  }
}

function renderBoard(board) {
  boardElement.innerHTML = "";

  for (let row = 0; row < ROWS; row++) {
    for (let col = 0; col < COLS; col++) {
      const cell = document.createElement("button");
      cell.className = "cell";

      if (board[row][col] === 1) {
        cell.classList.add("player-one");
      } else if (board[row][col] === 2) {
        cell.classList.add("player-two");
      }

      cell.disabled =
        busy ||
        currentState.game_over ||
        board[row][col] !== 0 ||
        !currentState.valid_moves.includes(col) ||
        (currentState.mode === "ai" && currentState.current_player !== 1);

      cell.addEventListener("click", () => {
        makeMove(col);
      });

      boardElement.appendChild(cell);
    }
  }
}

function updateStatus() {
  const isAiMode = currentState.mode === "ai";
  const player1Label = isAiMode ? "Human" : "Red";
  const player2Label = isAiMode ? "AI" : "Yellow";

  if (currentState.game_over) {
    if (currentState.winner === 1) {
      statusElement.textContent = `${player1Label} wins!`;
    } else if (currentState.winner === 2) {
      statusElement.textContent = `${player2Label} wins!`;
    } else {
      statusElement.textContent = "Game ended in a draw.";
    }
  } else if (busy) {
    statusElement.textContent = isAiMode
      ? "AI is thinking..."
      : "Processing...";
  } else if (currentState.current_player === 1) {
    statusElement.textContent = `${player1Label}'s turn`;
  } else {
    statusElement.textContent = `${player2Label}'s turn`;
  }
}

async function makeMove(column) {
  if (busy) return;

  busy = true;
  renderBoard(currentState.board);
  updateStatus();

  try {
    const response = await fetch("/api/move", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ column }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Move failed.");
    }

    currentState = data;
  } catch (error) {
    console.error(error);
    statusElement.textContent = error.message;
  } finally {
    busy = false;
    await getGameState();
  }
}

async function restartGame() {
  if (busy) return;

  busy = true;
  renderBoard(currentState.board);

  try {
    const response = await fetch("/api/new-game", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        mode: modeSelector.value,
      }),
    });

    if (!response.ok) {
      throw new Error("Could not restart game.");
    }

    replayIndex = 0;
    moveHistory = [];

    await getGameState();
  } catch (error) {
    console.error(error);
    statusElement.textContent = error.message;
  } finally {
    busy = false;
    await getGameState();
  }
}

async function loadHistory() {
  try {
    const response = await fetch("/api/history");

    if (!response.ok) {
      throw new Error("Could not load move history.");
    }

    const data = await response.json();

    moveHistory = data.history;

    updateAnalysis();
    renderHistory();

    if (replayIndex > moveHistory.length) {
      replayIndex = moveHistory.length;
    }

    renderReplay();
    await loadFinalReport();
  } catch (error) {
    console.error(error);
  }
}

function updateAnalysis() {
  const humanMoves = moveHistory.filter((move) => move.player === 1).length;

  const aiMoves = moveHistory.filter((move) => move.player === 2).length;

  const winningMoves = moveHistory.filter(
    (move) => move.move_type === "Winning",
  ).length;

  const blockingMoves = moveHistory.filter(
    (move) => move.move_type === "Blocking",
  ).length;

  const normalMoves = moveHistory.filter(
    (move) => move.move_type === "Normal",
  ).length;

  document.getElementById("total-moves").textContent = moveHistory.length;

  document.getElementById("human-moves").textContent = humanMoves;

  document.getElementById("ai-moves").textContent = aiMoves;

  document.getElementById("winning-moves").textContent = winningMoves;

  document.getElementById("blocking-moves").textContent = blockingMoves;

  document.getElementById("normal-moves").textContent = normalMoves;
}

function renderHistory() {
  historyElement.innerHTML = "";

  if (moveHistory.length === 0) {
    historyElement.textContent = "No moves recorded yet.";
    return;
  }

  moveHistory.forEach((move, index) => {
    const item = document.createElement("div");

    item.className = "history-item";

    item.innerHTML = `
            <span>Move ${move.move_number}</span>
            <span>${move.player_name}</span>
            <span>Column ${move.column + 1}</span>
            <span class="move-type ${move.move_type.toLowerCase()}">
                ${move.move_type}
            </span>
        `;

    item.addEventListener("click", () => {
      replayIndex = index + 1;
      renderReplay();
    });

    historyElement.appendChild(item);
  });
}

function renderReplay() {
  const emptyBoard = Array.from({ length: ROWS }, () => Array(COLS).fill(0));

  let board = emptyBoard;

  if (replayIndex > 0) {
    board = moveHistory[replayIndex - 1].board;
  }

  replayBoardElement.innerHTML = "";

  for (let row = 0; row < ROWS; row++) {
    for (let col = 0; col < COLS; col++) {
      const cell = document.createElement("div");
      cell.className = "cell";

      if (board[row][col] === 1) {
        cell.classList.add("player-one");
      } else if (board[row][col] === 2) {
        cell.classList.add("player-two");
      }

      replayBoardElement.appendChild(cell);
    }
  }

  document.getElementById("replay-position").textContent =
    `Move ${replayIndex} / ${moveHistory.length}`;

  document.getElementById("previous-move").disabled = replayIndex === 0;

  document.getElementById("next-move").disabled =
    replayIndex === moveHistory.length;
}

document.getElementById("previous-move").addEventListener("click", () => {
  if (replayIndex > 0) {
    replayIndex--;
    renderReplay();
  }
});

document.getElementById("next-move").addEventListener("click", () => {
  if (replayIndex < moveHistory.length) {
    replayIndex++;
    renderReplay();
  }
});

restartButton.addEventListener("click", restartGame);

getGameState();

async function loadFinalReport() {
  try {
    const response = await fetch("/api/game-report");

    if (!response.ok) {
      throw new Error("Could not load final report.");
    }

    const report = await response.json();

    const container = document.getElementById("final-report");

    if (report.mode !== "ai") {
      container.textContent =
        "Final performance analysis is available in Human vs AI mode.";
      return;
    }

    const human = report.human;
    const ai = report.ai;

    const percentage = (value, total) => {
      if (total === 0) return "0.0";

      return ((value / total) * 100).toFixed(1);
    };

    container.innerHTML = `
            <div class="report-result">
                <h4>Game Result: ${report.result}</h4>
                <p>Total Moves: ${report.total_moves}</p>
                <p>Game Status: ${
                  report.game_over ? "Completed" : "In Progress"
                }</p>
            </div>

            <div class="report-grid">

                <div class="report-card">
                    <h4>Human Performance</h4>
                    <p>Total Moves: ${human.total_moves}</p>
                    <p>Winning Moves: ${human.winning_moves}</p>
                    <p>Blocking Moves: ${human.blocking_moves}</p>
                    <p>Normal Moves: ${human.normal_moves}</p>
                    <p>Winning Move %: ${percentage(
                      human.winning_moves,
                      human.total_moves,
                    )}%</p>
                </div>

                <div class="report-card">
                    <h4>AI Performance</h4>
                    <p>Total Moves: ${ai.total_moves}</p>
                    <p>Winning Moves: ${ai.winning_moves}</p>
                    <p>Blocking Moves: ${ai.blocking_moves}</p>
                    <p>Normal Moves: ${ai.normal_moves}</p>
                    <p>Winning Move %: ${percentage(
                      ai.winning_moves,
                      ai.total_moves,
                    )}%</p>
                </div>

            </div>
        `;
  } catch (error) {
    console.error(error);
  }
}

document.getElementById("download-report").addEventListener("click", () => {
  window.location.href = "/api/download-history";
});
