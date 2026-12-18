
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# --------------------------------------------------
# PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
PLOTS = RESULTS / "plots"

PLOTS.mkdir(parents=True, exist_ok=True)

MATCHUP_FILE = RESULTS / "matchup_results.csv"
SUMMARY_FILE = RESULTS / "results.csv"
LEADERBOARD_FILE = RESULTS / "leaderboard.csv"
OLD_REPORT_FILE = RESULTS / "analysis_report.txt"
HUMAN_FILE = RESULTS / "human_vs_ai_results.csv"

REPORT_FILE = RESULTS / "final_project_analysis.txt"
FINAL_LEADERBOARD = RESULTS / "final_leaderboard.csv"

HEURISTICS = [
    "Center Control",
    "Window Based",
    "Threat Detection",
    "Combined Evaluation",
]


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def read_csv(path):
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def ratio(wins, losses):
    if losses == 0:
        return "Infinity" if wins > 0 else "N/A"
    return f"{wins / losses:.2f}"


def percentage(value, total):
    return value / total * 100 if total else 0.0


def verify_files():
    required = [
        MATCHUP_FILE,
        SUMMARY_FILE,
        LEADERBOARD_FILE,
        OLD_REPORT_FILE,
        HUMAN_FILE,
    ]

    missing = [str(path) for path in required if not path.exists()]

    if missing:
        raise FileNotFoundError(
            "Missing required files:\n" + "\n".join(missing)
        )


# --------------------------------------------------
# TOURNAMENT ANALYSIS
# --------------------------------------------------

def analyze_tournament():
    matchups = read_csv(MATCHUP_FILE)

    stats = {
        name: {
            "Games": 0,
            "Wins": 0,
            "Losses": 0,
            "Draws": 0,
        }
        for name in HEURISTICS
    }

    total_matchup_games = 0

    for match in matchups:
        agent_a = match["Agent A"]
        agent_b = match["Agent B"]

        games = int(match["Games"])
        a_wins = int(match["Agent A Wins"])
        b_wins = int(match["Agent B Wins"])
        draws = int(match["Draws"])

        if agent_a not in stats or agent_b not in stats:
            raise ValueError(f"Unknown heuristic: {agent_a} or {agent_b}")

        if a_wins + b_wins + draws != games:
            raise ValueError(
                f"Inconsistent matchup data: {agent_a} vs {agent_b}"
            )

        stats[agent_a]["Games"] += games
        stats[agent_a]["Wins"] += a_wins
        stats[agent_a]["Losses"] += b_wins
        stats[agent_a]["Draws"] += draws

        stats[agent_b]["Games"] += games
        stats[agent_b]["Wins"] += b_wins
        stats[agent_b]["Losses"] += a_wins
        stats[agent_b]["Draws"] += draws

        total_matchup_games += games

    for name, row in stats.items():
        games = row["Games"]
        wins = row["Wins"]
        losses = row["Losses"]
        draws = row["Draws"]

        if games == 0 or wins + losses + draws != games:
            raise ValueError(f"Invalid aggregate statistics for {name}")

        row["Win Rate (%)"] = percentage(wins, games)
        row["Loss Rate (%)"] = percentage(losses, games)
        row["Draw Rate (%)"] = percentage(draws, games)
        row["Win/Loss Ratio"] = ratio(wins, losses)
        row["Points"] = wins + 0.5 * draws
        row["Points Rate (%)"] = percentage(row["Points"], games)

    return stats, matchups, total_matchup_games


def save_leaderboard(stats):
    fields = [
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

    ranking = sorted(
        stats.items(),
        key=lambda item: item[1]["Points Rate (%)"],
        reverse=True,
    )

    with FINAL_LEADERBOARD.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for name, row in ranking:
            writer.writerow({
                "Heuristic": name,
                **{field: row[field] for field in fields if field != "Heuristic"},
            })

    return ranking


# --------------------------------------------------
# HUMAN VS AI ANALYSIS
# --------------------------------------------------

def analyze_human_games():
    records = read_csv(HUMAN_FILE)

    if not records:
        raise ValueError("Human vs AI results file contains no games.")

    human_wins = sum(r["result"] == "Human" for r in records)
    ai_wins = sum(r["result"] == "AI" for r in records)
    draws = sum(r["result"] == "Draw" for r in records)

    total_games = len(records)
    total_moves = sum(int(r["moves"]) for r in records)

    ai_winning = sum(int(r["ai_winning_moves"]) for r in records)
    ai_blocking = sum(int(r["ai_blocking_moves"]) for r in records)
    ai_normal = sum(int(r["ai_normal_moves"]) for r in records)

    ai_total_moves = ai_winning + ai_blocking + ai_normal

    return {
        "Games": total_games,
        "Human Wins": human_wins,
        "AI Wins": ai_wins,
        "Draws": draws,
        "Human Win Rate": percentage(human_wins, total_games),
        "AI Win Rate": percentage(ai_wins, total_games),
        "Human Win/Loss Ratio": ratio(human_wins, ai_wins),
        "AI Win/Loss Ratio": ratio(ai_wins, human_wins),
        "Average Game Length": total_moves / total_games,
        "Total Moves": total_moves,
        "AI Winning Moves": ai_winning,
        "AI Blocking Moves": ai_blocking,
        "AI Normal Moves": ai_normal,
        "AI Total Moves": ai_total_moves,
        "AI Winning Move Rate": percentage(ai_winning, ai_total_moves),
        "AI Blocking Move Rate": percentage(ai_blocking, ai_total_moves),
        "AI Normal Move Rate": percentage(ai_normal, ai_total_moves),
    }


# --------------------------------------------------
# CHART GENERATION
# --------------------------------------------------

def generate_charts(stats, matchups):
    ranking = sorted(
        stats.items(),
        key=lambda item: item[1]["Points Rate (%)"],
        reverse=True,
    )

    names = [name for name, _ in ranking]
    values = [row for _, row in ranking]

    # Chart 1: Win rates
    plt.figure(figsize=(10, 6))
    plt.bar(
        names,
        [row["Win Rate (%)"] for row in values],
    )
    plt.title("Connect Four: Heuristic Win Rates")
    plt.ylabel("Win Rate (%)")
    plt.ylim(0, 100)
    plt.xticks(rotation=15, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS / "final_win_rates.png", dpi=300)
    plt.close()

    # Chart 2: Points rates
    plt.figure(figsize=(10, 6))
    plt.bar(
        names,
        [row["Points Rate (%)"] for row in values],
    )
    plt.title("Connect Four: Heuristic Points Rates")
    plt.ylabel("Points Rate (%)")
    plt.ylim(0, 100)
    plt.xticks(rotation=15, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS / "final_points_rates.png", dpi=300)
    plt.close()

    # Chart 3: Wins, losses, and draws
    plt.figure(figsize=(10, 6))

    wins = [row["Wins"] for row in values]
    losses = [row["Losses"] for row in values]
    draws = [row["Draws"] for row in values]

    plt.bar(names, wins, label="Wins")
    plt.bar(names, losses, bottom=wins, label="Losses")
    bottoms = [w + l for w, l in zip(wins, losses)]
    plt.bar(names, draws, bottom=bottoms, label="Draws")

    plt.title("Tournament Game Outcomes")
    plt.ylabel("Number of games")
    plt.xticks(rotation=15, ha="right")
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS / "final_game_outcomes.png", dpi=300)
    plt.close()

    # Chart 4: Head-to-head results
    labels = [
        f"{m['Agent A']} vs {m['Agent B']}"
        for m in matchups
    ]

    a_wins = [int(m["Agent A Wins"]) for m in matchups]
    b_wins = [int(m["Agent B Wins"]) for m in matchups]
    matchup_draws = [int(m["Draws"]) for m in matchups]

    positions = list(range(len(labels)))
    height = 0.24

    plt.figure(figsize=(12, 7))
    plt.barh(
        [p - height for p in positions],
        a_wins,
        height,
        label="Agent A wins",
    )
    plt.barh(
        positions,
        b_wins,
        height,
        label="Agent B wins",
    )
    plt.barh(
        [p + height for p in positions],
        matchup_draws,
        height,
        label="Draws",
    )

    plt.yticks(positions, labels)
    plt.xlabel("Games")
    plt.title("Heuristic Head-to-Head Results")
    plt.legend()
    plt.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS / "final_head_to_head.png", dpi=300)
    plt.close()


# --------------------------------------------------
# FINAL TEXT REPORT
# --------------------------------------------------

def save_report(stats, ranking, total_games, human):
    lines = []

    def add(text=""):
        lines.append(text)

    add("=" * 72)
    add("CONNECT FOUR AI - FINAL PROJECT ANALYSIS")
    add("=" * 72)

    add("\n1. EXPERIMENTAL OVERVIEW")
    add("-" * 72)
    add("Game: Connect Four")
    add("Search algorithm: Minimax with Alpha-Beta pruning")
    add("Heuristics evaluated: Four")
    add("Tournament design: Round-robin head-to-head evaluation")
    add("Games per heuristic pairing: 100")
    add(f"Total tournament games: {total_games}")
    add("Search depth: 5 (as configured in the tournament experiment)")

    add("\n2. HEURISTIC TOURNAMENT RESULTS")
    add("-" * 72)
    add(
        f"{'Heuristic':<23} {'Games':>7} {'Wins':>7} "
        f"{'Losses':>8} {'Draws':>7}"
    )
    add("-" * 72)

    for name, row in ranking:
        add(
            f"{name:<23} {row['Games']:>7} {row['Wins']:>7} "
            f"{row['Losses']:>8} {row['Draws']:>7}"
        )

    add("\n3. PERFORMANCE METRICS")
    add("-" * 72)

    for name, row in ranking:
        add(f"\n{name}")
        add(f"  Win rate: {row['Win Rate (%)']:.2f}%")
        add(f"  Loss rate: {row['Loss Rate (%)']:.2f}%")
        add(f"  Draw rate: {row['Draw Rate (%)']:.2f}%")
        add(f"  Win/loss ratio: {row['Win/Loss Ratio']}")
        add(f"  Points rate: {row['Points Rate (%)']:.2f}%")

    best_name, best_row = ranking[0]

    add("\n4. BEST-PERFORMING HEURISTIC")
    add("-" * 72)
    add(f"Best heuristic by points rate: {best_name}")
    add(f"Points rate: {best_row['Points Rate (%)']:.2f}%")
    add(f"Win rate: {best_row['Win Rate (%)']:.2f}%")
    add(f"Wins: {best_row['Wins']}")
    add(f"Losses: {best_row['Losses']}")
    add(f"Draws: {best_row['Draws']}")

    add("\n5. HUMAN VS AI GAMEPLAY EVALUATION")
    add("-" * 72)
    add("This section contains actual manually played games.")
    add(f"Games played: {human['Games']}")
    add(f"Human wins: {human['Human Wins']}")
    add(f"AI wins: {human['AI Wins']}")
    add(f"Draws: {human['Draws']}")
    add(f"Human win rate: {human['Human Win Rate']:.2f}%")
    add(f"AI win rate: {human['AI Win Rate']:.2f}%")
    add(f"AI win/loss ratio: {human['AI Win/Loss Ratio']}")
    add(f"Total moves: {human['Total Moves']}")
    add(f"Average game length: {human['Average Game Length']:.2f} moves")

    add("\nAI move classification:")
    add(f"  Winning moves: {human['AI Winning Moves']}")
    add(f"  Blocking moves: {human['AI Blocking Moves']}")
    add(f"  Normal moves: {human['AI Normal Moves']}")
    add(f"  Total classified AI moves: {human['AI Total Moves']}")
    add(f"  Winning move rate: {human['AI Winning Move Rate']:.2f}%")
    add(f"  Blocking move rate: {human['AI Blocking Move Rate']:.2f}%")
    add(f"  Normal move rate: {human['AI Normal Move Rate']:.2f}%")

    add("\nInterpretation:")
    add(
        f"The AI won {human['AI Wins']} out of "
        f"{human['Games']} manually played games."
    )
    add(
        "This is a small gameplay sample and must not be treated "
        "as statistically conclusive evidence of performance "
        "against human players."
    )

    add("\n6. EXPERIMENTAL LIMITATIONS")
    add("-" * 72)
    add(
        "- Tournament results depend on the selected heuristics, "
        "search depth, and move ordering."
    )
    add(
        "- The tournament evaluates AI agents against one another, "
        "not against a large human participant group."
    )
    add(
        "- Only two manually played Human vs AI games were recorded."
    )
    add(
        "- The AI move classification is based on immediate wins "
        "and changes in immediate opponent threats; it is not a "
        "complete measure of strategic quality."
    )
    add(
        "- Results should be interpreted within the tested "
        "configuration rather than generalized to all Connect Four games."
    )

    add("\n7. GENERATED VISUALIZATIONS")
    add("-" * 72)
    add("plots/final_win_rates.png")
    add("plots/final_points_rates.png")
    add("plots/final_game_outcomes.png")
    add("plots/final_head_to_head.png")

    add("\n" + "=" * 72)
    add("END OF REPORT")
    add("=" * 72)

    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    verify_files()

    print("Loading and verifying experiment data...")

    stats, matchups, total_games = analyze_tournament()
    human = analyze_human_games()

    expected_games = 600

    if total_games != expected_games:
        raise ValueError(
            f"Expected {expected_games} tournament games, "
            f"but found {total_games}."
        )

    for name, row in stats.items():
        if row["Games"] != 300:
            raise ValueError(
                f"{name} has {row['Games']} games instead of 300."
            )

    ranking = save_leaderboard(stats)

    generate_charts(stats, matchups)
    save_report(stats, ranking, total_games, human)

    print("\n" + "=" * 65)
    print("FINAL HEURISTIC LEADERBOARD")
    print("=" * 65)

    for position, (name, row) in enumerate(ranking, start=1):
        print(
            f"{position}. {name}: "
            f"{row['Wins']} wins, {row['Losses']} losses, "
            f"{row['Draws']} draws | "
            f"Win rate: {row['Win Rate (%)']:.2f}% | "
            f"Points rate: {row['Points Rate (%)']:.2f}%"
        )

    print("\nHUMAN VS AI RESULTS")
    print("-" * 65)
    print(f"Games: {human['Games']}")
    print(f"Human wins: {human['Human Wins']}")
    print(f"AI wins: {human['AI Wins']}")
    print(f"Draws: {human['Draws']}")
    print(f"Average game length: {human['Average Game Length']:.2f}")
    print(f"AI winning moves: {human['AI Winning Moves']}")
    print(f"AI blocking moves: {human['AI Blocking Moves']}")
    print(f"AI normal moves: {human['AI Normal Moves']}")

    print("\nGenerated files:")
    print(REPORT_FILE)
    print(FINAL_LEADERBOARD)

    for filename in [
        "final_win_rates.png",
        "final_points_rates.png",
        "final_game_outcomes.png",
        "final_head_to_head.png",
    ]:
        print(PLOTS / filename)

    print("\nAnalysis completed successfully.")


if __name__ == "__main__":
    main()
