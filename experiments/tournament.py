import argparse
import csv
import itertools
import os
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai.heuristics import HEURISTICS
from ai.minimax import SEARCH_DEPTH, get_best_move
from game import create_board, get_valid_locations, play_move, winning_move

# Tournament configuration
DEFAULT_GAMES = 100

RESULTS_DIR = "results"
SUMMARY_FILE = os.path.join(RESULTS_DIR, "results.csv")
MATCHUP_FILE = os.path.join(RESULTS_DIR, "matchup_results.csv")


def play_game(agent1, agent2, depth):
    """
    Play one game between two heuristic agents.

    agent1 plays as PLAYER (1).
    agent2 plays as AI (2).
    """

    board = create_board()

    agents = {
        1: agent1,
        2: agent2,
    }

    current_piece = 1
    moves = 0

    while True:
        agent = agents[current_piece]

        column = get_best_move(
            board,
            depth=depth,
            heuristic=agent["heuristic"],
            piece=current_piece,
        )

        if column is None:
            return None, moves

        play_move(board, column, current_piece)
        moves += 1

        # Check whether the current player won.
        if winning_move(board, current_piece):
            return agent["name"], moves

        # Check for a draw.
        if not get_valid_locations(board):
            return None, moves

        # Switch players.
        current_piece = 2 if current_piece == 1 else 1


def calculate_win_rate(wins, games):
    if games == 0:
        return 0.0

    return (wins / games) * 100


def calculate_win_loss_ratio(wins, losses):
    if losses == 0:
        return "Infinity" if wins > 0 else "0"

    return round(wins / losses, 3)


def run_tournament(games_per_matchup=DEFAULT_GAMES, depth=SEARCH_DEPTH):
    os.makedirs(RESULTS_DIR, exist_ok=True)

    # Create the four agents.
    agents = [
        {
            "name": name,
            "heuristic": heuristic,
        }
        for name, heuristic in HEURISTICS.items()
    ]

    # Initialize overall statistics.
    statistics = {
        agent["name"]: {
            "games": 0,
            "wins": 0,
            "losses": 0,
            "draws": 0,
        }
        for agent in agents
    }

    matchup_results = []

    # Generate all unique pairs.
    matchups = list(itertools.combinations(agents, 2))

    total_games = len(matchups) * games_per_matchup
    completed_games = 0

    print("=" * 65)
    print("CONNECT FOUR - AI HEURISTIC TOURNAMENT")
    print("=" * 65)
    print(f"Agents: {len(agents)}")
    print(f"Matchups: {len(matchups)}")
    print(f"Games per matchup: {games_per_matchup}")
    print(f"Total games: {total_games}")
    print(f"Minimax depth: {depth}")
    print("=" * 65)

    for agent_a, agent_b in matchups:
        a_wins = 0
        b_wins = 0
        draws = 0

        print(f"\nMatch: {agent_a['name']} vs {agent_b['name']}")

        for game_number in range(games_per_matchup):
            # Alternate who plays first.
            if game_number % 2 == 0:
                first_agent = agent_a
                second_agent = agent_b
            else:
                first_agent = agent_b
                second_agent = agent_a

            winner, moves = play_game(
                first_agent,
                second_agent,
                depth,
            )

            completed_games += 1

            # Update individual statistics.
            statistics[agent_a["name"]]["games"] += 1
            statistics[agent_b["name"]]["games"] += 1

            if winner is None:
                draws += 1
                statistics[agent_a["name"]]["draws"] += 1
                statistics[agent_b["name"]]["draws"] += 1

            elif winner == agent_a["name"]:
                a_wins += 1
                statistics[agent_a["name"]]["wins"] += 1
                statistics[agent_b["name"]]["losses"] += 1

            else:
                b_wins += 1
                statistics[agent_b["name"]]["wins"] += 1
                statistics[agent_a["name"]]["losses"] += 1

            # Display progress.
            if game_number == 0 or (game_number + 1) % 10 == 0:
                print(
                    f"  Game {game_number + 1}/{games_per_matchup} "
                    f"| Overall: {completed_games}/{total_games}"
                )

        matchup_results.append(
            {
                "Agent A": agent_a["name"],
                "Agent B": agent_b["name"],
                "Games": games_per_matchup,
                "Agent A Wins": a_wins,
                "Agent B Wins": b_wins,
                "Draws": draws,
            }
        )

        print(
            f"  Result: {agent_a['name']} {a_wins} - "
            f"{b_wins} {agent_b['name']} "
            f"| Draws: {draws}"
        )

    # Save overall agent statistics.
    with open(SUMMARY_FILE, "w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "Heuristic",
            "Games",
            "Wins",
            "Losses",
            "Draws",
            "Win Rate (%)",
            "Win/Loss Ratio",
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for name, stats in statistics.items():
            writer.writerow(
                {
                    "Heuristic": name,
                    "Games": stats["games"],
                    "Wins": stats["wins"],
                    "Losses": stats["losses"],
                    "Draws": stats["draws"],
                    "Win Rate (%)": round(
                        calculate_win_rate(
                            stats["wins"],
                            stats["games"],
                        ),
                        2,
                    ),
                    "Win/Loss Ratio": calculate_win_loss_ratio(
                        stats["wins"],
                        stats["losses"],
                    ),
                }
            )

    # Save individual matchup results.
    with open(MATCHUP_FILE, "w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "Agent A",
            "Agent B",
            "Games",
            "Agent A Wins",
            "Agent B Wins",
            "Draws",
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(matchup_results)

    # Print final leaderboard.
    print("\n" + "=" * 75)
    print("FINAL TOURNAMENT RESULTS")
    print("=" * 75)

    print(
        f"{'Heuristic':<25}"
        f"{'Games':>8}"
        f"{'Wins':>8}"
        f"{'Losses':>9}"
        f"{'Draws':>8}"
        f"{'Win Rate':>12}"
    )

    print("-" * 75)

    for name, stats in sorted(
        statistics.items(),
        key=lambda item: calculate_win_rate(
            item[1]["wins"],
            item[1]["games"],
        ),
        reverse=True,
    ):
        print(
            f"{name:<25}"
            f"{stats['games']:>8}"
            f"{stats['wins']:>8}"
            f"{stats['losses']:>9}"
            f"{stats['draws']:>8}"
            f"{calculate_win_rate(stats['wins'], stats['games']):>11.2f}%"
        )

    print("=" * 75)
    print(f"Summary saved to: {SUMMARY_FILE}")
    print(f"Matchup details saved to: {MATCHUP_FILE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Connect Four AI heuristic tournament")

    parser.add_argument(
        "--games",
        type=int,
        default=DEFAULT_GAMES,
        help="Number of games per matchup (default: 100)",
    )

    parser.add_argument(
        "--depth",
        type=int,
        default=SEARCH_DEPTH,
        help="Minimax search depth (default: 5)",
    )

    args = parser.parse_args()

    if args.games <= 0 or args.depth <= 0:
        parser.error("Games and depth must be positive integers.")

    run_tournament(args.games, args.depth)
