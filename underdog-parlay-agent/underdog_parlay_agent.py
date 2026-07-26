#!/usr/bin/env python3
"""
Underdog parlay agent.

Given a list of player props copied from the Underdog app -- either its
own Higher/Lower payout multipliers, or a probability you've entered
yourself -- find the highest combined-probability 4-6 leg parlays for
Underdog Fantasy pick'em.

Data is entered manually via a CSV -- see props.example.csv. There is no
live data source wired up: this environment has no general internet
access, and neither Underdog nor Linemate expose a public API to pull
from anyway.
"""
import argparse
import csv
import itertools
import json
import sys
from collections import defaultdict

REQUIRED_COLUMNS = ["player", "stat", "line", "game_id"]


def resolve_probability(row, line_no):
    """Return (probability, side) for one prop row.

    Either both higher_multiplier and lower_multiplier are given, in which
    case Underdog's own implied probability is de-vigged from the pair and
    the favored side is picked automatically, or probability and side are
    given directly (for single-sided lines Underdog doesn't quote both ways
    of, e.g. home runs -- there's nothing to de-vig against, so type in
    your own estimate).
    """
    higher_m = (row.get("higher_multiplier") or "").strip()
    lower_m = (row.get("lower_multiplier") or "").strip()
    prob_raw = (row.get("probability") or "").strip()
    side_raw = (row.get("side") or "").strip().lower()

    if higher_m and lower_m:
        try:
            higher_mult, lower_mult = float(higher_m), float(lower_m)
        except ValueError:
            sys.exit(f"line {line_no}: multipliers must be numbers, got {higher_m!r}/{lower_m!r}")
        inv_higher, inv_lower = 1 / higher_mult, 1 / lower_mult
        total = inv_higher + inv_lower
        prob_higher = inv_higher / total
        if prob_higher >= 0.5:
            return prob_higher, "higher"
        return 1 - prob_higher, "lower"

    if prob_raw and side_raw:
        try:
            prob = float(prob_raw)
        except ValueError:
            sys.exit(f"line {line_no}: probability {prob_raw!r} is not a number")
        if not 0 < prob < 1:
            sys.exit(f"line {line_no}: probability {prob} must be between 0 and 1 (use 0.71, not 71)")
        return prob, side_raw

    sys.exit(
        f"line {line_no}: need either both higher_multiplier and lower_multiplier, "
        "or both probability and side"
    )


def load_props(path):
    props = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"props file is missing required column(s): {', '.join(missing)}")
        for i, row in enumerate(reader, start=2):
            prob, side = resolve_probability(row, i)
            row["probability"] = prob
            row["side"] = side
            row["label"] = f'{row["player"]} {side} {row["line"]} {row["stat"]}'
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
        "NOTE: per-leg probabilities are de-vigged from Underdog's own Higher/Lower\n"
        "multipliers (or your own manual estimate), so this ranks which combination\n"
        "is statistically likeliest to hit -- it is Underdog's own price, not an\n"
        "independent edge over it. Combined probability also multiplies individual\n"
        "probabilities and assumes independence; legs from the same game are\n"
        "correlated even when --max-per-game caps them. Treat this as a ranking\n"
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
