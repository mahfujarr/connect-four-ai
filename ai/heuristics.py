from game import (
    AI,
    COLS,
    PLAYER,
    ROWS,
    copy_board,
    get_valid_locations,
    play_move,
    winning_move,
)


# Heuristic 1: Center Control
def center_control(board, piece):
    score = 0

    center_col = COLS // 2

    for row in range(ROWS):
        if board[row][center_col] == piece:
            score += 10

    return score


# Heuristic 2: Window-Based Evaluation
def evaluate_window(window, piece):
    opponent = PLAYER if piece == AI else AI
    score = 0

    own = window.count(piece)
    enemy = window.count(opponent)
    empty = window.count(0)

    if own == 4:
        score += 100

    elif own == 3 and empty == 1:
        score += 10

    elif own == 2 and empty == 2:
        score += 3

    if enemy == 3 and empty == 1:
        score -= 12

    return score


def window_based(board, piece):
    score = 0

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

    # Positive diagonal windows
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            window = [board[row + i][col + i] for i in range(4)]
            score += evaluate_window(window, piece)

    # Negative diagonal windows
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            window = [board[row - i][col + i] for i in range(4)]
            score += evaluate_window(window, piece)

    return score


# Heuristic 3: Threat Detection
def count_immediate_wins(board, piece):
    threats = 0

    for col in get_valid_locations(board):
        temp_board = copy_board(board)

        row = play_move(temp_board, col, piece)

        if row is not None and winning_move(temp_board, piece):
            threats += 1

    return threats


def threat_detection(board, piece):
    opponent = PLAYER if piece == AI else AI

    own_threats = count_immediate_wins(board, piece)
    opponent_threats = count_immediate_wins(board, opponent)

    return (own_threats * 1000) - (opponent_threats * 1200)


# Heuristic 4: Combined Evaluation
def combined_evaluation(board, piece):
    center_score = center_control(board, piece)
    window_score = window_based(board, piece)
    threat_score = threat_detection(board, piece)

    return center_score * 2 + window_score * 3 + threat_score


# All available heuristics
HEURISTICS = {
    "Center Control": center_control,
    "Window Based": window_based,
    "Threat Detection": threat_detection,
    "Combined Evaluation": combined_evaluation,
}
