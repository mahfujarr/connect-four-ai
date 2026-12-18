const boardElement = document.getElementById("board");
const statusElement = document.getElementById("status");
const restartButton = document.getElementById("restart");
const modeSelector = document.getElementById("mode");

const redLabel = document.getElementById("red-label");
const yellowLabel = document.getElementById("yellow-label");

let gameOver = false;
let busy = false;

async function getGameState() {
  const response = await fetch("/api/state");

  if (!response.ok) {
    throw new Error("Could not load game.");
  }

  const data = await response.json();

  modeSelector.value = data.mode;

  updateLabels(data.mode);
  renderBoard(data);
}

function updateLabels(mode) {
  redLabel.textContent = "Player 1";

  yellowLabel.textContent = mode === "ai" ? "AI (Minimax)" : "Player 2";
}

function renderBoard(data) {
  boardElement.innerHTML = "";

  gameOver = data.game_over;

  for (let row = 0; row < 6; row++) {
    for (let col = 0; col < 7; col++) {
      const cell = document.createElement("button");

      cell.className = "cell";

      const value = data.board[row][col];

      if (value === 1) {
        cell.classList.add("red");
      }

      if (value === 2) {
        cell.classList.add("yellow");
      }

      cell.disabled =
        gameOver ||
        busy ||
        value !== 0 ||
        !data.valid_moves.includes(col) ||
        (data.mode === "ai" && data.current_player !== 1);

      cell.setAttribute("aria-label", `Row ${row + 1}, column ${col + 1}`);

      cell.addEventListener("click", () => {
        makeMove(col);
      });

      boardElement.appendChild(cell);
    }
  }

  updateStatus(data);
}

function updateStatus(data) {
  if (data.game_over) {
    if (data.winner === 1) {
      statusElement.textContent = "Red wins!";
    } else if (data.winner === 2) {
      statusElement.textContent =
        data.mode === "ai" ? "AI wins!" : "Yellow wins!";
    } else {
      statusElement.textContent = "It's a draw!";
    }

    return;
  }

  if (busy) {
    statusElement.textContent = "Processing...";
    return;
  }

  if (data.current_player === 1) {
    statusElement.textContent = "Red's turn";
  } else {
    statusElement.textContent =
      data.mode === "ai" ? "AI is thinking..." : "Yellow's turn";
  }
}

async function makeMove(column) {
  if (gameOver || busy) return;

  busy = true;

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

    renderBoard(data);
  } catch (error) {
    alert(error.message);
    await getGameState();
  } finally {
    busy = false;
    await getGameState();
  }
}

async function restartGame() {
  if (busy) return;

  busy = true;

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
      throw new Error("Could not start a new game.");
    }

    await getGameState();
  } catch (error) {
    alert(error.message);
  } finally {
    busy = false;
    await getGameState();
  }
}

restartButton.addEventListener("click", restartGame);

getGameState().catch((error) => {
  statusElement.textContent = error.message;
});
