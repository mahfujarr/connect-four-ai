import secrets

from flask import Flask, jsonify, render_template, request, session

from ai.minimax import get_best_move
from game import (
    AI,
    PLAYER,
    create_board,
    get_valid_locations,
    is_draw,
    play_move,
    winning_move,
)

app = Flask(__name__)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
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
    }

    return game_id


def process_move(game, col, piece):
    """Process a move and update the game state."""

    if game["game_over"]:
        return False

    row = play_move(game["board"], col, piece)

    if row is None:
        return False

    if winning_move(game["board"], piece):
        game["game_over"] = True
        game["winner"] = piece

    elif is_draw(game["board"]):
        game["game_over"] = True
        game["winner"] = None

    else:
        game["current_player"] = AI if piece == PLAYER else PLAYER

    return True


def game_state(game):
    return {
        "board": game["board"],
        "current_player": game["current_player"],
        "valid_moves": get_valid_locations(game["board"]),
        "game_over": game["game_over"],
        "winner": game["winner"],
        "mode": game["mode"],
    }


@app.route("/")
def index():
    if "game_id" not in session or session["game_id"] not in games:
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

    if type(col) is not int or col not in get_valid_locations(game["board"]):
        return jsonify({"error": "Invalid column."}), 400

    if not process_move(game, col, game["current_player"]):
        return jsonify({"error": "Invalid move."}), 400

    # AI automatically responds in Human vs AI mode.
    if game["mode"] == "ai" and not game["game_over"]:
        ai_col = get_best_move(game["board"])

        if ai_col is not None:
            process_move(game, ai_col, AI)

    return jsonify(game_state(game))


if __name__ == "__main__":
    app.run(debug=True)
