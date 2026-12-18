import csv
import io

from flask import Flask, render_template, make_response, request, jsonify, session
import secrets

from game import (
    create_board,
    play_move,
    get_valid_locations,
    winning_move,
    is_draw,
    PLAYER,
    AI,
)

from ai.minimax import get_best_move
from ai.heuristics import (
    HEURISTICS,
    count_immediate_wins,
)


app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

games = {}


def new_game(mode="human"):
    game_id = secrets.token_hex(16)

    games[game_id] = {
        "board": create_board(),
        "current_player": PLAYER,
        "game_over": False,
        "winner": None,
        "mode": mode,
        "history": [],
        "move_number": 0,
    }

    return game_id


def process_move(game, col, piece):
    """Process a move and record its details."""

    if game["game_over"]:
        return False

    board = game["board"]

    # Count opponent threats before the move.
    opponent = AI if piece == PLAYER else PLAYER

    threats_before = count_immediate_wins(
        board,
        opponent,
    )

    row = play_move(board, col, piece)

    if row is None:
        return False

    game["move_number"] += 1

    # Determine whether the move wins.
    is_winning = winning_move(board, piece)

    # Check whether the move blocks an immediate threat.
    threats_after = count_immediate_wins(
        board,
        opponent,
    )

    if is_winning:
        move_type = "Winning"

    elif threats_before > 0 and threats_after < threats_before:
        move_type = "Blocking"

    else:
        move_type = "Normal"

    # Record the move.
    game["history"].append({
        "move_number": game["move_number"],
        "player": piece,
        "player_name": "Human" if piece == PLAYER else "AI",
        "column": col,
        "row": row,
        "move_type": move_type,
        "board": [board_row[:] for board_row in board],
    })

    # Check game result.
    if is_winning:
        game["game_over"] = True
        game["winner"] = piece

    elif is_draw(board):
        game["game_over"] = True
        game["winner"] = None

    else:
        game["current_player"] = opponent

    return True


def game_state(game):
    return {
        "board": game["board"],
        "current_player": game["current_player"],
        "valid_moves": get_valid_locations(game["board"]),
        "game_over": game["game_over"],
        "winner": game["winner"],
        "mode": game["mode"],
        "move_number": game["move_number"],
    }


@app.route("/")
def index():
    if (
        "game_id" not in session
        or session["game_id"] not in games
    ):
        session["game_id"] = new_game()

    return render_template("index.html")


@app.route("/api/state")
def get_state():
    game_id = session.get("game_id")

    if game_id not in games:
        session["game_id"] = new_game()
        game_id = session["game_id"]

    return jsonify(game_state(games[game_id]))


@app.route("/api/new-game", methods=["POST"])
def restart():
    data = request.get_json(silent=True) or {}

    mode = data.get("mode", "human")

    if mode not in ("human", "ai"):
        return jsonify({"error": "Invalid game mode."}), 400

    session["game_id"] = new_game(mode)

    return jsonify({"success": True})


@app.route("/api/move", methods=["POST"])
def make_move():
    game_id = session.get("game_id")

    if game_id not in games:
        return jsonify({"error": "Game not found."}), 404

    game = games[game_id]

    if game["game_over"]:
        return jsonify({"error": "Game has ended."}), 400

    if game["mode"] == "ai" and game["current_player"] != PLAYER:
        return jsonify({"error": "It is not your turn."}), 400

    data = request.get_json(silent=True) or {}
    col = data.get("column")

    if (
        type(col) is not int
        or col not in get_valid_locations(game["board"])
    ):
        return jsonify({"error": "Invalid column."}), 400

    if not process_move(game, col, game["current_player"]):
        return jsonify({"error": "Invalid move."}), 400

    # AI responds automatically in Human vs AI mode.
    if game["mode"] == "ai" and not game["game_over"]:

        ai_col = get_best_move(
            game["board"],
            heuristic=HEURISTICS["Combined Evaluation"],
            piece=AI,
        )

        if ai_col is not None:
            process_move(game, ai_col, AI)

    return jsonify(game_state(game))


@app.route("/api/history")
def get_history():
    game_id = session.get("game_id")

    if game_id not in games:
        return jsonify({"error": "Game not found."}), 404

    game = games[game_id]

    return jsonify({
        "history": game["history"],
        "move_number": game["move_number"],
        "game_over": game["game_over"],
        "winner": game["winner"],
    })


@app.route("/api/game-report")
def get_game_report():
    game_id = session.get("game_id")

    if game_id not in games:
        return jsonify({"error": "Game not found."}), 404

    game = games[game_id]
    history = game["history"]

    def player_stats(piece):
        moves = [
            move for move in history
            if move["player"] == piece
        ]

        return {
            "total_moves": len(moves),
            "winning_moves": sum(
                move["move_type"] == "Winning"
                for move in moves
            ),
            "blocking_moves": sum(
                move["move_type"] == "Blocking"
                for move in moves
            ),
            "normal_moves": sum(
                move["move_type"] == "Normal"
                for move in moves
            ),
        }

    human = player_stats(PLAYER)
    ai = player_stats(AI)

    if not game["game_over"]:
        result = "In Progress"
    elif game["winner"] == AI:
        result = "AI Won"
    elif game["winner"] == PLAYER:
        result = "Human Won"
    else:
        result = "Draw"

    return jsonify({
        "mode": game["mode"],
        "game_over": game["game_over"],
        "result": result,
        "winner": game["winner"],
        "total_moves": len(history),
        "human": human,
        "ai": ai,
    })


@app.route("/api/download-history")
def download_history():
    game_id = session.get("game_id")

    if game_id not in games:
        return jsonify({"error": "Game not found."}), 404

    game = games[game_id]

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Move Number",
        "Player",
        "Column",
        "Row",
        "Move Classification",
    ])

    for move in game["history"]:
        writer.writerow([
            move["move_number"],
            move["player_name"],
            move["column"] + 1,
            move["row"] + 1,
            move["move_type"],
        ])

    response = make_response(output.getvalue())

    response.headers["Content-Type"] = "text/csv"
    response.headers["Content-Disposition"] = (
        "attachment; filename=connect_four_game_report.csv"
    )

    return response

if __name__ == "__main__":
    app.run(debug=True)
