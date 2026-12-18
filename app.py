import secrets

from flask import Flask, jsonify, render_template, request, session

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
app.secret_key = secrets.token_hex(32)

games = {}


def new_game():
    """Initialize a new game."""
    game_id = secrets.token_hex(16)

    games[game_id] = {
        "board": create_board(),
        "current_player": PLAYER,
        "game_over": False,
        "winner": None,
    }

    return game_id


@app.route("/")
def index():
    """Display the game interface."""
    if "game_id" not in session or session["game_id"] not in games:
        session["game_id"] = new_game()

    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    """Return the current game state."""
    game_id = session.get("game_id")

    if game_id not in games:
        session["game_id"] = new_game()
        game_id = session["game_id"]

    game = games[game_id]

    return jsonify(
        {
            "board": game["board"],
            "current_player": game["current_player"],
            "valid_moves": get_valid_locations(game["board"]),
            "game_over": game["game_over"],
            "winner": game["winner"],
        }
    )


@app.route("/api/move", methods=["POST"])
def make_move():
    """Process a player's move."""
    game_id = session.get("game_id")

    if game_id not in games:
        return jsonify({"error": "Game not found."}), 404

    game = games[game_id]

    if game["game_over"]:
        return jsonify({"error": "Game has already ended."}), 400

    data = request.get_json(silent=True) or {}
    col = data.get("column")

    if type(col) is not int or col not in get_valid_locations(game["board"]):
        return jsonify({"error": "Invalid column."}), 400

    player = game["current_player"]

    play_move(game["board"], col, player)

    if winning_move(game["board"], player):
        game["game_over"] = True
        game["winner"] = player

    elif is_draw(game["board"]):
        game["game_over"] = True
        game["winner"] = None

    else:
        game["current_player"] = AI if player == PLAYER else PLAYER

    return jsonify(
        {
            "board": game["board"],
            "current_player": game["current_player"],
            "game_over": game["game_over"],
            "winner": game["winner"],
            "valid_moves": get_valid_locations(game["board"]),
        }
    )


@app.route("/api/restart", methods=["POST"])
def restart():
    """Start a fresh game."""
    session["game_id"] = new_game()

    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(debug=True)
