#!/usr/bin/env python3
"""
Underdog parlay agent.

Given a list of player-prop picks with win probabilities (e.g. copied by
hand from Linemate's hit-rate/probability numbers), find the highest
combined-probability 4-6 leg parlays for Underdog Fantasy pick'em.

Data is entered manually via a CSV -- see props.example.csv. There is no
live data source wired up: Linemate has no public API or web app to pull
from (mobile-app-only, and its site is behind bot protection), and
Underdog doesn't expose one either.
"""
import argparse
import csv
import itertools
import json
import sys
from collections import defaultdict

REQUIRED_COLUMNS = ["player", "stat", "line", "side", "probability", "game_id"]


def load_props(path):
    props = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"props file is missing required column(s): {', '.join(missing)}")
        for i, row in enumerate(reader, start=2):
            try:
                prob = float(row["probability"])
            except ValueError:
                sys.exit(f"line {i}: probability {row['probability']!r} is not a number")
            if not 0 < prob < 1:
                sys.exit(f"line {i}: probability {prob} must be between 0 and 1 (use 0.71, not 71)")
            row["probability"] = prob
            row["label"] = f'{row["player"]} {row["side"]} {row["line"]} {row["stat"]}'
            props.append(row)
    if not props:
        sys.exit("props file has no rows")
    return props


def apply_filters(props, min_prob, pool_size):
    before = len(props)
    props = [p for p in props if p["probability"] >= min_prob]
    dropped_min_prob = before - len(props)

    props.sort(key=lambda p: p["probability"], reverse=True)
    dropped_pool = 0
    if pool_size and len(props) > pool_size:
        dropped_pool = len(props) - pool_size
        props = props[:pool_size]

    if dropped_min_prob:
        print(f"dropped {dropped_min_prob} prop(s) below --min-prob {min_prob}", file=sys.stderr)
    if dropped_pool:
        print(
            f"dropped {dropped_pool} lowest-probability prop(s) to stay under --pool-size {pool_size} "
            "(raise --pool-size to consider more, at the cost of slower combinatorics)",
            file=sys.stderr,
        )
    return props


def valid_combo(combo, max_per_game):
    if max_per_game is None:
        return True
    counts = defaultdict(int)
    for p in combo:
        counts[p["game_id"]] += 1
        if counts[p["game_id"]] > max_per_game:
            return False
    return True


def combined_probability(combo):
    result = 1.0
    for p in combo:
        result *= p["probability"]
    return result


def rank_parlays(props, size, max_per_game, top):
    best = []
    for combo in itertools.combinations(props, size):
        if not valid_combo(combo, max_per_game):
            continue
        best.append((combined_probability(combo), combo))
    best.sort(key=lambda x: x[0], reverse=True)
    return best[:top]


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--props", required=True, help="CSV of props (see props.example.csv)")
    parser.add_argument("--sizes", default="4,5,6", help="parlay leg counts to evaluate, comma-separated")
    parser.add_argument("--top", type=int, default=10, help="how many parlays to show per size")
    parser.add_argument(
        "--max-per-game",
        type=int,
        default=1,
        help="max legs allowed from the same game_id (correlated picks); set 0 to disable the cap",
    )
    parser.add_argument(
        "--min-prob",
        type=float,
        default=0.5,
        help="drop individual props below this probability before combining",
    )
    parser.add_argument(
        "--pool-size",
        type=int,
        default=30,
        help="cap the number of props considered (by highest probability) to keep combinatorics fast",
    )
    parser.add_argument(
        "--payouts",
        help='optional JSON file mapping leg count -> payout multiplier, e.g. {"4": 10, "5": 20, "6": 37.5}. '
        "Underdog changes these over time -- fill in current values from the app yourself.",
    )
    args = parser.parse_args()

    props = load_props(args.props)
    max_per_game = None if args.max_per_game == 0 else args.max_per_game
    props = apply_filters(props, args.min_prob, args.pool_size)

    payouts = {}
    if args.payouts:
        with open(args.payouts) as f:
            payouts = {int(k): float(v) for k, v in json.load(f).items()}

    sizes = [int(s) for s in args.sizes.split(",")]

    print(f"\nconsidering {len(props)} prop(s) after filtering\n")
    print(
        "NOTE: combined probability multiplies individual probabilities and assumes\n"
        "independence. Legs from the same game are correlated (positively or\n"
        "negatively) even when --max-per-game caps them, so treat this as a ranking\n"
        "tool, not a guaranteed probability.\n"
    )

    for size in sizes:
        if size > len(props):
            print(f"-- {size}-leg parlays: skipped, only {len(props)} prop(s) available --\n")
            continue
        results = rank_parlays(props, size, max_per_game, args.top)
        print(f"-- top {len(results)} {size}-leg parlay(s) by combined probability --")
        for rank, (prob, combo) in enumerate(results, start=1):
            legs = " | ".join(p["label"] for p in combo)
            line = f"{rank}. {prob:.1%}  {legs}"
            if size in payouts:
                ev = prob * payouts[size] - 1
                line += f"   (payout {payouts[size]}x, EV per $1 stake: {ev:+.2f})"
            print(line)
        print()


if __name__ == "__main__":
    main()
