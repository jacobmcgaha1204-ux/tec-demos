# Underdog parlay agent

Ranks 4-6 leg Underdog Fantasy pick'em parlays by combined win probability,
built from Underdog's own Higher/Lower prop odds, copied over by hand.

## Why manual entry instead of auto-scanning the app

Underdog doesn't expose a public API, and this environment has no general
internet access anyway, so nothing here could auto-fetch even if Underdog
did have one. Instead, you paste in the numbers Underdog already shows you
on each player's pick screen (the Higher/Lower payout multipliers), and
this tool de-vigs them into a probability and handles the combinatorics of
building the best parlay.

## Usage

1. Copy your props into a CSV like `props.example.csv`:

   | column | meaning |
   |---|---|
   | `player` | player name |
   | `team` / `opponent` | for your own reference |
   | `game_id` | any string shared by picks in the same game (used to cap correlated legs) |
   | `sport` | for your own reference |
   | `stat` | e.g. `Points`, `Total Bases`, `Hits+Runs+RBIs` |
   | `line` | the prop line |
   | `higher_multiplier` / `lower_multiplier` | Underdog's own payout multipliers for each side, straight off the app (e.g. `1.43` and `0.65`). The favored side's implied probability is de-vigged from the pair automatically -- you don't pick a side yourself. |
   | `probability` / `side` | only needed when Underdog only quotes one side (e.g. a home run prop with no Lower option) -- there's nothing to de-vig against, so type in your own estimate as a decimal (`0.14`, not `14`) and the side (`higher`/`lower`) it applies to. Leave both multiplier columns blank on that row. |

   Each row needs *either* both multiplier columns *or* both
   `probability`/`side` filled in -- not all four.

2. (Optional) Fill in `payouts.example.json` with Underdog's *current*
   payout multipliers for 4/5/6-pick entries -- copy them from the app,
   the placeholder values here are illustrative only and will drift out
   of date.

3. Run it:

   ```
   python3 underdog_parlay_agent.py --props props.example.csv --payouts payouts.example.json
   ```

   Useful flags:
   - `--sizes 4,5,6` which leg counts to evaluate
   - `--top 10` how many parlays to print per leg count
   - `--min-prob 0.5` drop weak individual legs before combining
   - `--max-per-game 1` cap legs from the same game (raise or set to `0`
     to disable -- see caveat below)
   - `--pool-size 30` cap how many props are considered, to keep the
     combinatorics fast (a large prop list has a huge number of 6-leg
     combinations)

## Caveat: this ranks Underdog's own price, it doesn't find an edge

The probability for each leg is de-vigged straight from Underdog's own
Higher/Lower multipliers, so this tells you which combination of picks is
statistically likeliest to hit *according to Underdog's own pricing* --
it can't surface value Underdog itself hasn't already priced in, since
it's using their number, not an independent model. It also multiplies
individual probabilities together, which assumes each leg is independent.
Legs from the same game usually aren't (two players' stats in a blowout
move together), so `--max-per-game` limits how many legs can come from
one game, but doesn't correct for the correlation. Treat the output as
"which of these combinations looks strongest by Underdog's own numbers,"
not a guaranteed hit rate or a source of edge.

## If you ever want to automate data entry

This session's environment has no general internet access, so it
couldn't build or test a live scraper even for a source that did have
one. If you want to reduce the manual-paste step later, the realistic
options, roughly in order of how much ToS/account risk they carry:

- Capture Underdog's app traffic yourself (e.g. with Proxyman/Charles on
  your phone) to find its private API, then share the endpoint/response
  shape so a small authenticated client can be added here -- against
  Underdog's ToS, at your own risk (including the account itself).
- Use a legitimate public odds API (e.g. the-odds-api.com) as an
  independent probability source to compare against Underdog's price --
  player-prop coverage typically requires a paid tier (~$99+/month).
