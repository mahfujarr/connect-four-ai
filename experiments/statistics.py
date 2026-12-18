
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "results"
PLOTS_DIR = RESULTS_DIR / "plots"

SUMMARY_FILE = RESULTS_DIR / "results.csv"
MATCHUP_FILE = RESULTS_DIR / "matchup_results.csv"


def load_csv(filepath):
    """Load a CSV file and return its rows."""

    if not filepath.exists():
        raise FileNotFoundError(
            f"File not found: {filepath}\n"
            "Run the tournament first."
        )

    with open(filepath, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def safe_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def safe_ratio(wins, losses):
    if losses == 0:
        return float("inf") if wins > 0 else 0.0

    return wins / losses


def load_results():
    """Load overall and head-to-head tournament results."""

    summary = load_csv(SUMMARY_FILE)
    matchups = load_csv(MATCHUP_FILE)

    if not summary or not matchups:
        raise ValueError("Tournament result files are empty.")

    return summary, matchups



def calculate_statistics(matchups):
    """Calculate overall statistics directly from head-to-head results."""

    statistics = {}

    for row in matchups:
        agent_a = row["Agent A"]
        agent_b = row["Agent B"]

        games = int(row["Games"])
        a_wins = int(row["Agent A Wins"])
        b_wins = int(row["Agent B Wins"])
        draws = int(row["Draws"])

        for name in (agent_a, agent_b):
            if name not in statistics:
                statistics[name] = {
                    "Heuristic": name,
                    "Games": 0,
                    "Wins": 0,
                    "Losses": 0,
                    "Draws": 0,
                }

        statistics[agent_a]["Games"] += games
        statistics[agent_a]["Wins"] += a_wins
        statistics[agent_a]["Losses"] += b_wins
        statistics[agent_a]["Draws"] += draws

        statistics[agent_b]["Games"] += games
        statistics[agent_b]["Wins"] += b_wins
        statistics[agent_b]["Losses"] += a_wins
        statistics[agent_b]["Draws"] += draws

    results = []

    for row in statistics.values():
        games = row["Games"]
        wins = row["Wins"]
        losses = row["Losses"]
        draws = row["Draws"]

        row["Win Rate (%)"] = wins / games * 100
        row["Loss Rate (%)"] = losses / games * 100
        row["Draw Rate (%)"] = draws / games * 100
        row["Win/Loss Ratio"] = safe_ratio(wins, losses)
        row["Points"] = wins + 0.5 * draws
        row["Points Rate (%)"] = (
            (wins + 0.5 * draws) / games
        ) * 100

        results.append(row)

    return sorted(
        results,
        key=lambda item: (
            item["Points Rate (%)"],
            item["Win Rate (%)"],
        ),
        reverse=True,
    )



def save_leaderboard(statistics):
    """Save calculated metrics to a new CSV file."""

    output_file = RESULTS_DIR / "leaderboard.csv"

    fieldnames = [
        "Heuristic",
        "Games",
        "Wins",
        "Losses",
        "Draws",
        "Win Rate (%)",
        "Loss Rate (%)",
        "Draw Rate (%)",
        "Win/Loss Ratio",
        "Points Rate (%)",
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for row in statistics:
            formatted = row.copy()
            formatted.pop("Points", None)

            for key in (
                "Win Rate (%)",
                "Loss Rate (%)",
                "Draw Rate (%)",
                "Points Rate (%)",
            ):
                formatted[key] = round(formatted[key], 2)

            ratio = formatted["Win/Loss Ratio"]

            if ratio == float("inf"):
                formatted["Win/Loss Ratio"] = "Infinity"
            else:
                formatted["Win/Loss Ratio"] = round(ratio, 3)

            writer.writerow(formatted)

    print(f"Leaderboard saved: {output_file}")


def print_leaderboard(statistics):
    """Print the tournament leaderboard."""

    print("\n" + "=" * 100)
    print("CONNECT FOUR AI - HEURISTIC PERFORMANCE")
    print("=" * 100)

    print(
        f"{'Rank':<6}"
        f"{'Heuristic':<25}"
        f"{'Games':>8}"
        f"{'Wins':>8}"
        f"{'Losses':>9}"
        f"{'Draws':>8}"
        f"{'Win Rate':>12}"
        f"{'Points Rate':>14}"
    )

    print("-" * 100)

    for rank, row in enumerate(statistics, start=1):
        print(
            f"{rank:<6}"
            f"{row['Heuristic']:<25}"
            f"{row['Games']:>8}"
            f"{row['Wins']:>8}"
            f"{row['Losses']:>9}"
            f"{row['Draws']:>8}"
            f"{row['Win Rate (%)']:>11.2f}%"
            f"{row['Points Rate (%)']:>13.2f}%"
        )

    print("=" * 100)

    if statistics:
        print(
            "\nTop heuristic by points rate:",
            statistics[0]["Heuristic"],
        )


def save_figure(filename):
    """Save a chart in the plots directory."""

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = PLOTS_DIR / filename

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Chart saved: {output_file}")


def plot_win_rates(statistics):
    """Compare heuristic win rates."""

    names = [row["Heuristic"] for row in statistics]
    rates = [row["Win Rate (%)"] for row in statistics]

    plt.figure(figsize=(10, 6))

    bars = plt.bar(names, rates)

    plt.title("Win Rate Comparison")
    plt.xlabel("Heuristic")
    plt.ylabel("Win Rate (%)")
    plt.ylim(0, 100)

    plt.xticks(rotation=20, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, rate in zip(bars, rates):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            f"{rate:.1f}%",
            ha="center",
        )

    save_figure("win_rates.png")


def plot_game_outcomes(statistics):
    """Compare wins, losses, and draws."""

    names = [row["Heuristic"] for row in statistics]

    wins = [row["Wins"] for row in statistics]
    losses = [row["Losses"] for row in statistics]
    draws = [row["Draws"] for row in statistics]

    plt.figure(figsize=(10, 6))

    plt.bar(names, wins, label="Wins")
    plt.bar(names, losses, bottom=wins, label="Losses")

    loss_bottoms = [
        wins[i] + losses[i]
        for i in range(len(names))
    ]

    plt.bar(
        names,
        draws,
        bottom=loss_bottoms,
        label="Draws",
    )

    plt.title("Tournament Game Outcomes")
    plt.xlabel("Heuristic")
    plt.ylabel("Number of Games")
    plt.xticks(rotation=20, ha="right")
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    save_figure("game_outcomes.png")


def plot_points_rates(statistics):
    """Compare overall tournament points rates."""

    names = [row["Heuristic"] for row in statistics]
    rates = [row["Points Rate (%)"] for row in statistics]

    plt.figure(figsize=(10, 6))

    bars = plt.bar(names, rates)

    plt.title("Overall Points Rate Comparison")
    plt.xlabel("Heuristic")
    plt.ylabel("Points Rate (%)")
    plt.ylim(0, 100)

    plt.xticks(rotation=20, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, rate in zip(bars, rates):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            f"{rate:.1f}%",
            ha="center",
        )

    save_figure("points_rates.png")


def plot_head_to_head(matchups):
    """Generate a head-to-head win percentage heatmap."""

    agents = sorted({
        row["Agent A"] for row in matchups
    } | {
        row["Agent B"] for row in matchups
    })

    matrix: dict[str, dict[str, float | None]] = {
        agent: {opponent: None for opponent in agents}
        for agent in agents
    }

    for row in matchups:
        a = row["Agent A"]
        b = row["Agent B"]

        games = int(row["Games"])
        a_wins = int(row["Agent A Wins"])
        b_wins = int(row["Agent B Wins"])

        if games == 0:
            continue

        matrix[a][b] = (a_wins / games) * 100
        matrix[b][a] = (b_wins / games) * 100

    plt.figure(figsize=(9, 7))

    values = np.array([
        [
            matrix[a][b] if matrix[a][b] is not None else 0
            for b in agents
        ]
        for a in agents
    ], dtype=float)

    plt.imshow(values, vmin=0, vmax=100, aspect="auto")

    plt.colorbar(label="Win Rate (%)")

    plt.xticks(range(len(agents)), agents, rotation=25, ha="right")
    plt.yticks(range(len(agents)), agents)

    plt.title("Head-to-Head Win Rate Heatmap")
    plt.xlabel("Opponent")
    plt.ylabel("Heuristic")

    for i, agent in enumerate(agents):
        for j, opponent in enumerate(agents):
            value = matrix[agent][opponent]

            if i == j:
                label = "-"
            elif value is None:
                label = "N/A"
            else:
                label = f"{value:.1f}%"

            plt.text(
                j,
                i,
                label,
                ha="center",
                va="center",
            )

    save_figure("head_to_head.png")


def save_text_report(statistics):
    """Generate a text summary for the assignment report."""

    output_file = RESULTS_DIR / "analysis_report.txt"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("CONNECT FOUR AI - TOURNAMENT ANALYSIS\n")
        file.write("=" * 55 + "\n\n")

        for rank, row in enumerate(statistics, start=1):
            file.write(f"Rank: {rank}\n")
            file.write(f"Heuristic: {row['Heuristic']}\n")
            file.write(f"Games: {row['Games']}\n")
            file.write(f"Wins: {row['Wins']}\n")
            file.write(f"Losses: {row['Losses']}\n")
            file.write(f"Draws: {row['Draws']}\n")
            file.write(
                f"Win Rate: {row['Win Rate (%)']:.2f}%\n"
            )
            file.write(
                f"Loss Rate: {row['Loss Rate (%)']:.2f}%\n"
            )
            file.write(
                f"Draw Rate: {row['Draw Rate (%)']:.2f}%\n"
            )

            ratio = row["Win/Loss Ratio"]

            if ratio == float("inf"):
                ratio = "Infinity"

            file.write(f"Win/Loss Ratio: {ratio}\n")
            file.write(
                f"Points Rate: {row['Points Rate (%)']:.2f}%\n"
            )
            file.write("-" * 55 + "\n")

        if statistics:
            winner = statistics[0]

            file.write("\nBEST PERFORMING HEURISTIC\n")
            file.write("=" * 55 + "\n")
            file.write(f"{winner['Heuristic']}\n")
            file.write(
                f"Points Rate: {winner['Points Rate (%)']:.2f}%\n"
            )

    print(f"Analysis report saved: {output_file}")


def main():
    print("Loading tournament results...")

    summary, matchups = load_results()

    statistics = calculate_statistics(matchups)

    if not statistics:
        raise ValueError("No valid heuristic statistics found.")

    print_leaderboard(statistics)

    save_leaderboard(statistics)
    save_text_report(statistics)

    print("\nGenerating charts...")

    plot_win_rates(statistics)
    plot_game_outcomes(statistics)
    plot_points_rates(statistics)
    plot_head_to_head(matchups)

    print("\nAnalysis completed successfully.")


if __name__ == "__main__":
    main()
