import math
import sys
from pathlib import Path

try:
    from game import (
        AI,
        COLS,
        EMPTY,
        PLAYER,
        ROWS,
        copy_board,
        get_valid_locations,
        is_terminal_node,
        play_move,
        winning_move,
    )
except ModuleNotFoundError:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from game import (
        AI,
        COLS,
        EMPTY,
        PLAYER,
        ROWS,
        copy_board,
        get_valid_locations,
        is_terminal_node,
        play_move,
        winning_move,
    )


# Search configuration
SEARCH_DEPTH = 5

# Terminal scores
WIN_SCORE = 1_000_000


def evaluate_window(window, piece):
    """
    Evaluate a group of four cells.

    Positive scores favor the AI.
    Negative scores favor the opponent.
    """

    opponent = PLAYER if piece == AI else AI

    score = 0

    own_count = window.count(piece)
    opponent_count = window.count(opponent)
    empty_count = window.count(EMPTY)

    if own_count == 4:
        score += 100

    elif own_count == 3 and empty_count == 1:
        score += 10

    elif own_count == 2 and empty_count == 2:
        score += 3

    if opponent_count == 3 and empty_count == 1:
        score -= 12

    return score


def evaluate_board(board, piece):
    """
    Evaluate the complete board.

    This is our temporary heuristic.
    """

    score = 0

    # Center column preference
    center_col = COLS // 2

    center_array = [board[row][center_col] for row in range(ROWS)]

    center_count = center_array.count(piece)

    score += center_count * 6

    # Horizontal windows
    for row in range(ROWS):
        for col in range(COLS - 3):
            window = [board[row][col + i] for i in range(4)]

            score += evaluate_window(window, piece)

    # Vertical windows
    for row in range(ROWS - 3):
        for col in range(COLS):
            window = [board[row + i][col] for i in range(4)]

            score += evaluate_window(window, piece)

    # Positive diagonal
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            window = [board[row + i][col + i] for i in range(4)]

            score += evaluate_window(window, piece)

    # Negative diagonal
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            window = [board[row - i][col + i] for i in range(4)]

            score += evaluate_window(window, piece)

    return score


def minimax(board, depth, alpha, beta, maximizing_player):
    """
    Minimax algorithm with Alpha-Beta pruning.

    maximizing_player:
        True  = AI's turn
        False = Human's turn
    """

    valid_locations = get_valid_locations(board)

    terminal = is_terminal_node(board)

    # Terminal conditions
    if terminal:
        if winning_move(board, AI):
            return None, WIN_SCORE + depth

        elif winning_move(board, PLAYER):
            return None, -WIN_SCORE - depth

        else:
            return None, 0

    # Search depth reached
    if depth == 0:
        return None, evaluate_board(board, AI)

    if maximizing_player:
        value = -math.inf
        best_col = valid_locations[0]

        for col in valid_locations:
            temp_board = copy_board(board)

            play_move(temp_board, col, AI)

            _, new_score = minimax(temp_board, depth - 1, alpha, beta, False)

            if new_score is None:
                continue

            if new_score > value:
                value = new_score
                best_col = col

            alpha = max(alpha, value)

            if alpha >= beta:
                break

        return best_col, value

    else:
        value = math.inf
        best_col = valid_locations[0]

        for col in valid_locations:
            temp_board = copy_board(board)

            play_move(temp_board, col, PLAYER)

            _, new_score = minimax(temp_board, depth - 1, alpha, beta, True)

            if new_score is None:
                continue

            if new_score < value:
                value = new_score
                best_col = col

            beta = min(beta, value)

            if alpha >= beta:
                break

        return best_col, value


def get_best_move(board, depth=SEARCH_DEPTH):
    """Return the AI's best move."""

    if is_terminal_node(board):
        return None

    valid_locations = get_valid_locations(board)

    if not valid_locations:
        return None

    best_col, _ = minimax(board, depth, -math.inf, math.inf, True)

    return best_col


if __name__ == "__main__":
    from game import create_board, print_board

    board = create_board()

    # Simulate a few human moves
    play_move(board, 3, PLAYER)
    play_move(board, 2, PLAYER)
    play_move(board, 4, AI)

    print("Current board:")
    print_board(board)

    best_move = get_best_move(board)

    print("AI selected column:", best_move)
