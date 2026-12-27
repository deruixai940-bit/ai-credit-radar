# AI Credit Radar

Free AI credits are everywhere — and they all expire. A $200 cloud credit
here, 100M free tokens there, 25 free video generations somewhere else.
Miss the deadline and the value is gone.

**AI Credit Radar** is a tiny, dependency-free Python CLI that keeps every
free-credit offer you find in one JSON file and tells you, at a glance,
what is still claimable, what expires this week, and what you already
missed.

## Quick start

No dependencies. Python 3.10+.

```bash
git clone https://github.com/deruixai940-bit/ai-credit-radar.git
cd ai-credit-radar

# See the sample offers
python3 radar.py list

# What expires in the next 7 days?
python3 radar.py soon 7

# Add an offer you just found
python3 radar.py add --name "Devin Cloud credit" --value 200 \
    --currency USD --deadline 2027-01-26 \
    --url https://app.devin.ai/chatgpt \
    --note "30 days, no card required"

# Mark it claimed once you have it
python3 radar.py claim 1

# How much have you claimed / left open / missed?
python3 radar.py stats
```

## How it works

- Offers live in `data/offers.json` — plain JSON you can edit by hand,
  commit to git, or sync anywhere.
- Each offer has a name, a value, a currency (USD, tokens, videos —
  anything countable), a deadline, a link, and a note.
- `soon` is the command you run every morning: anything unclaimed that
  expires within N days, soonest first.
- Point `--file` (or the `AI_CREDIT_RADAR_FILE` environment variable) at
  your own list to keep personal offers separate from the samples.

## Sample data

`data/offers.json` ships with real offers found in December 2026
(Devin Cloud credit, Google Vids free generations, ZCode token grant)
so the commands above show meaningful output immediately. Replace them
with your own.

## Tests

```bash
python3 -m pytest tests/ -q
```

## Why

AI providers hand out serious free compute to win developers over, but
every grant has a fuse: 30 days, a weekend, the end of the month. This
tool exists so none of it burns unnoticed.

## License

MIT — see [LICENSE](LICENSE).
