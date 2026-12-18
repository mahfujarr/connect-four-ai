import math
from ai.heuristics import HEURISTICS
from game import (
    AI,
    PLAYER,
    copy_board,
    get_valid_locations,
    play_move,
    winning_move,
)


WIN_SCORE = 1_000_000
SEARCH_DEPTH = 5

# Search promising center columns first.
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]


def minimax(
    board,
    depth,
    alpha,
    beta,
    maximizing_player,
    max_piece,
    min_piece,
    heuristic,
):
    valid_locations = get_valid_locations(board)

    max_wins = winning_move(board, max_piece)
    min_wins = winning_move(board, min_piece)

    # Terminal conditions
    if max_wins:
        return None, WIN_SCORE + depth

    if min_wins:
        return None, -WIN_SCORE - depth

    if not valid_locations or depth == 0:
        return None, heuristic(board, max_piece)

    ordered_moves = [col for col in COLUMN_ORDER if col in valid_locations]

    if maximizing_player:
        value = -math.inf
        best_col = ordered_moves[0]

        for col in ordered_moves:
            temp_board = copy_board(board)
            play_move(temp_board, col, max_piece)

            new_score = minimax(
                temp_board,
                depth - 1,
                alpha,
                beta,
                False,
                max_piece,
                min_piece,
                heuristic,
            )[1]

            if new_score > value:
                value = new_score
                best_col = col

            alpha = max(alpha, value)

            if alpha >= beta:
                break

        return best_col, value

    else:
        value = math.inf
        best_col = ordered_moves[0]

        for col in ordered_moves:
            temp_board = copy_board(board)
            play_move(temp_board, col, min_piece)

            new_score = minimax(
                temp_board,
                depth - 1,
                alpha,
                beta,
                True,
                max_piece,
                min_piece,
                heuristic,
            )[1]

            if new_score < value:
                value = new_score
                best_col = col

            beta = min(beta, value)

            if alpha >= beta:
                break

        return best_col, value


def get_best_move(
    board,
    depth=SEARCH_DEPTH,
    heuristic=None,
    piece=AI,
):
    if heuristic is None:
        heuristic = HEURISTICS["Combined Evaluation"]

    opponent = PLAYER if piece == AI else AI

    valid_locations = get_valid_locations(board)

    if not valid_locations:
        return None

    if winning_move(board, piece) or winning_move(board, opponent):
        return None

    best_col, _ = minimax(
        board,
        depth,
        -math.inf,
        math.inf,
        True,
        piece,
        opponent,
        heuristic,
    )

    return best_col


if __name__ == "__main__":
    from game import create_board, print_board

    board = create_board()

    play_move(board, 3, PLAYER)
    play_move(board, 2, AI)
    play_move(board, 4, PLAYER)

    print_board(board)

    for name, heuristic in HEURISTICS.items():
        move = get_best_move(
            board,
            depth=SEARCH_DEPTH,
            heuristic=heuristic,
            piece=AI,
        )

        print(f"{name}: Best column = {move}")
