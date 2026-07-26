# Underdog parlay agent

Ranks 4-6 leg Underdog Fantasy pick'em parlays by combined win probability,
built from player-prop data you copy over by hand.

## Why manual entry instead of auto-scanning Linemate

Linemate is a mobile-only app with no public API or scrapeable web
version, and Underdog doesn't expose a public API either. Automating
either would mean intercepting the app's private network traffic from
your phone and calling an undocumented API, which risks violating their
Terms of Service and getting your account flagged -- not something this
tool does. Instead, you paste in the numbers Linemate already shows you
(the probability / hit-rate for each pick), and this tool handles the
combinatorics of building the best parlay.

## Usage

1. Copy your props into a CSV like `props.example.csv`:

   | column | meaning |
   |---|---|
   | `player` | player name |
   | `team` / `opponent` | for your own reference |
   | `game_id` | any string shared by picks in the same game (used to cap correlated legs) |
   | `sport` | for your own reference |
   | `stat` | e.g. `Points`, `Rebounds+Assists` |
   | `line` | the prop line |
   | `side` | `higher` or `lower` |
   | `probability` | Linemate's probability/hit-rate for that side, as a decimal (`0.68`, not `68`) |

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

## Caveat: this is a ranking tool, not a probability guarantee

Combined probability is the product of the individual probabilities,
which assumes each leg is independent. Legs from the same game usually
aren't (e.g. two players' point totals in a blowout move together), so
`--max-per-game` limits how many legs can come from one game, but it
doesn't correct for correlation. Treat the output as "which of these
combinations looks strongest," not a guaranteed hit rate.

## If you ever want to automate data entry

This session's environment has no general internet access, so it
couldn't build or test a live scraper even for a source that did have
one. If you want to reduce the manual-paste step later, the realistic
options, roughly in order of how much ToS/account risk they carry:

- Capture Linemate's app traffic yourself (e.g. with Proxyman/Charles on
  your phone) to find its private API, then share the endpoint/response
  shape so a small authenticated client can be added here -- still
  against most apps' ToS, at your own risk.
- Use a legitimate public odds API (e.g. the-odds-api.com) as a
  probability source instead of Linemate, if its player-prop coverage is
  good enough for your sports.
