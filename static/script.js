const boardElement = document.getElementById("board");
const statusElement = document.getElementById("status");
const restartButton = document.getElementById("restart");

let gameOver = false;

async function getGameState() {
  const response = await fetch("/api/state");
  const data = await response.json();

  renderBoard(data);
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
      } else if (value === 2) {
        cell.classList.add("yellow");
      }

      cell.disabled =
        gameOver || value !== 0 || !data.valid_moves.includes(col);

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
      statusElement.textContent = "Yellow wins!";
    } else {
      statusElement.textContent = "It's a draw!";
    }

    return;
  }

  statusElement.textContent =
    data.current_player === 1 ? "Red's turn" : "Yellow's turn";
}

async function makeMove(column) {
  if (gameOver) return;

  const response = await fetch("/api/move", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ column }),
  });

  const data = await response.json();

  if (!response.ok) {
    alert(data.error || "Move failed.");
    return;
  }

  renderBoard(data);
}

async function restartGame() {
  const response = await fetch("/api/restart", {
    method: "POST",
  });

  if (!response.ok) {
    alert("Could not restart the game.");
    return;
  }

  await getGameState();
}

restartButton.addEventListener("click", restartGame);

getGameState();
