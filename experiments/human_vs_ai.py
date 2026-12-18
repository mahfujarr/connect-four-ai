
import csv
import argparse
from pathlib import Path

from game import (
    create_board,
    get_valid_locations,
    get_next_open_row,
    drop_piece,
    winning_move,
    is_draw,
    PLAYER,
    AI,
)

from ai.minimax import get_best_move
from ai.heuristics import HEURISTICS


RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = RESULTS_DIR / "human_vs_ai_comparison.csv"


def print_board(board):
    print("\n 1 2 3 4 5 6 7")
    for board_row in reversed(board):
        print(
            "|" + "|".join(
                " " if cell == 0 else ("X" if cell == PLAYER else "O")
                for cell in board_row
            ) + "|"
        )


def count_player_threats(board, piece):
    """Count immediate winning moves available to a player."""
    threats = 0

    for col in get_valid_locations(board):
        temp = [row[:] for row in board]
        row = get_next_open_row(temp, col)
        temp[row][col] = piece

        if winning_move(temp, piece):
            threats += 1

    return threats


def play_game(depth, heuristic_name, heuristic):
    board = create_board()
    current_player = PLAYER
    move_number = 0

    ai_winning_moves = 0
    ai_blocking_moves = 0
    ai_normal_moves = 0

    print(f"\nPlaying against: {heuristic_name}")

    while True:
        valid_moves = get_valid_locations(board)

        if not valid_moves:
            result = "Draw"
            break

        if current_player == PLAYER:
            print("\nYour turn.")
            print("Available columns:", [c + 1 for c in valid_moves])

            while True:
                try:
                    col = int(input("Choose a column (1-7): ")) - 1

                    if col in valid_moves:
                        break

                    print("Invalid column. Try again.")

                except ValueError:
                    print("Enter a number from 1 to 7.")

        else:
            print("\nAI is thinking...")

            threats_before = count_player_threats(board, PLAYER)

            col = get_best_move(
                board,
                depth=depth,
                heuristic=heuristic,
                piece=AI,
            )

            if col is None:
                result = "Draw"
                break

            # Simulate the AI move for classification.
            temp = [row[:] for row in board]
            row = get_next_open_row(temp, col)
            temp[row][col] = AI

            if winning_move(temp, AI):
                ai_winning_moves += 1

            else:
                threats_after = count_player_threats(temp, PLAYER)

                if threats_after < threats_before:
                    ai_blocking_moves += 1
                else:
                    ai_normal_moves += 1

            print(f"AI chooses column {col + 1}.")

        row = get_next_open_row(board, col)
        drop_piece(board, row, col, current_player)
        move_number += 1

        print_board(board)

        if winning_move(board, current_player):
            result = "Human" if current_player == PLAYER else "AI"
            print(f"\n{result} wins!")
            break

        if is_draw(board):
            result = "Draw"
            print("\nThe game is a draw.")
            break

        current_player = AI if current_player == PLAYER else PLAYER

    return {
        "result": result,
        "moves": move_number,
        "ai_winning_moves": ai_winning_moves,
        "ai_blocking_moves": ai_blocking_moves,
        "ai_normal_moves": ai_normal_moves,
    }


def print_summary(records):
    print("\n" + "=" * 65)
    print("HUMAN VS AI COMPARATIVE SUMMARY")
    print("=" * 65)

    print(
        f"{'Heuristic':<23} {'Games':>6} {'Human':>7} "
        f"{'AI':>6} {'Draws':>7} {'AI Win %':>10}"
    )

    print("-" * 65)

    for name in HEURISTICS:
        group = [r for r in records if r["heuristic"] == name]

        if not group:
            continue

        games = len(group)
        human_wins = sum(r["result"] == "Human" for r in group)
        ai_wins = sum(r["result"] == "AI" for r in group)
        draws = sum(r["result"] == "Draw" for r in group)

        ai_win_rate = ai_wins / games * 100

        print(
            f"{name:<23} {games:>6} {human_wins:>7} "
            f"{ai_wins:>6} {draws:>7} {ai_win_rate:>9.2f}%"
        )

    print("=" * 65)


def main():
    parser = argparse.ArgumentParser(
        description="Play Connect Four against all four AI heuristics."
    )

    parser.add_argument(
        "--games",
        type=int,
        default=1,
        help="Number of games against each heuristic (default: 1)",
    )

    parser.add_argument(
        "--depth",
        type=int,
        default=5,
        help="Minimax search depth (default: 5)",
    )

    args = parser.parse_args()

    if args.games < 1 or args.depth < 1:
        parser.error("--games and --depth must be positive integers")

    records = []

    print("\nCONNECT FOUR: HUMAN VS FOUR AI HEURISTICS")
    print(f"Games per heuristic: {args.games}")
    print(f"Search depth: {args.depth}")
    print(f"Total games: {args.games * len(HEURISTICS)}")

    game_number = 0

    for heuristic_name, heuristic in HEURISTICS.items():

        print("\n" + "#" * 65)
        print(f"HEURISTIC: {heuristic_name}")
        print("#" * 65)

        for local_game in range(1, args.games + 1):
            game_number += 1

            print("\n" + "=" * 45)
            print(
                f"GAME {game_number} | {heuristic_name} "
                f"| Game {local_game}/{args.games}"
            )
            print("=" * 45)

            result = play_game(
                depth=args.depth,
                heuristic_name=heuristic_name,
                heuristic=heuristic,
            )

            result["game"] = game_number
            result["heuristic"] = heuristic_name
            result["game_against_heuristic"] = local_game

            records.append(result)

    fieldnames = [
        "game",
        "heuristic",
        "game_against_heuristic",
        "result",
        "moves",
        "ai_winning_moves",
        "ai_blocking_moves",
        "ai_normal_moves",
    ]

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print_summary(records)

    print(f"\nDetailed results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
