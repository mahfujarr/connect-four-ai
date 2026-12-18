ROWS = 6
COLS = 7

EMPTY = 0
PLAYER = 1
AI = 2


def create_board():
    """Create an empty 6x7 Connect Four board."""
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def is_valid_location(board, col):
    """Check whether a column can accept another piece."""
    if not isinstance(col, int) or not 0 <= col < COLS:
        return False

    return board[0][col] == EMPTY


def get_next_open_row(board, col):
    """Find the lowest available row in a column."""
    if not is_valid_location(board, col):
        return None

    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            return row

    return None


def drop_piece(board, row, col, piece):
    """Place a player's piece at a specified position."""
    if piece not in (PLAYER, AI):
        raise ValueError("Invalid player piece.")

    if not (0 <= row < ROWS and 0 <= col < COLS):
        raise ValueError("Invalid board position.")

    if board[row][col] != EMPTY:
        raise ValueError("Position is already occupied.")

    board[row][col] = piece


def play_move(board, col, piece):
    """
    Drop a piece into a column.

    Returns the row where the piece lands.
    Returns None if the move is invalid.
    """
    if piece not in (PLAYER, AI):
        raise ValueError("Invalid player piece.")

    row = get_next_open_row(board, col)

    if row is None:
        return None

    drop_piece(board, row, col, piece)

    return row


def get_valid_locations(board):
    """Return all columns where a move is possible."""
    return [col for col in range(COLS) if is_valid_location(board, col)]


def winning_move(board, piece):
    """Check horizontal, vertical and diagonal winning conditions."""

    # 1. Horizontal check
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(board[row][col + i] == piece for i in range(4)):
                return True

    # 2. Vertical check
    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(board[row + i][col] == piece for i in range(4)):
                return True

    # 3. Positive diagonal (\)
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(board[row + i][col + i] == piece for i in range(4)):
                return True

    # 4. Negative diagonal (/)
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(board[row - i][col + i] == piece for i in range(4)):
                return True

    return False


def is_draw(board):
    """Check whether the board is full and neither player has won."""
    return (
        not get_valid_locations(board)
        and not winning_move(board, PLAYER)
        and not winning_move(board, AI)
    )


def is_terminal_node(board):
    """
    Check whether the game has reached its terminal state.

    Used later by the Minimax algorithm.
    """
    return (
        winning_move(board, PLAYER)
        or winning_move(board, AI)
        or not get_valid_locations(board)
    )


def copy_board(board):
    """Create an independent copy of the board."""
    return [row[:] for row in board]


def print_board(board):
    """Display the board in the terminal."""
    symbols = {EMPTY: ".", PLAYER: "X", AI: "O"}

    print()

    for row in board:
        print("| " + " | ".join(symbols[cell] for cell in row) + " |")

    print("  " + "   ".join(str(col) for col in range(COLS)))
    print()


if __name__ == "__main__":
    board = create_board()

    print("Connect Four Game Engine")
    print_board(board)

    print("Valid columns:", get_valid_locations(board))

    # Test horizontal winning condition
    test_board = create_board()

    for col in range(4):
        play_move(test_board, col, PLAYER)

    assert winning_move(test_board, PLAYER)

    print("Horizontal win test: PASSED")

    # Test vertical winning condition
    test_board = create_board()

    for _ in range(4):
        play_move(test_board, 0, AI)

    assert winning_move(test_board, AI)

    print("Vertical win test: PASSED")

    # Test diagonal winning condition
    test_board = create_board()

    diagonal_positions = [(5, 0), (4, 1), (3, 2), (2, 3)]

    for row, col in diagonal_positions:
        test_board[row][col] = PLAYER

    assert winning_move(test_board, PLAYER)

    print("Diagonal win test: PASSED")

    print("All basic engine tests passed!")
