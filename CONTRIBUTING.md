# Contributing

Thanks for helping keep free AI credits from expiring unused.

## Add a newly found offer

Open a pull request that appends one entry to `data/offers.json`:

- `name` — provider and what the grant is
- `value` + `currency` — amount and unit (`USD`, `tokens`, `videos`, ...)
- `deadline` — `YYYY-MM-DD`, the last day it can be claimed or used
- `url` — the provider's official page (no affiliate or referral links)
- `note` — eligibility and traps in one line (card required, app-only, ...)

Please link the official announcement in your PR description so the
deadline can be verified.

## Code changes

- Keep the tool dependency-free (Python standard library only).
- Add or update tests in `tests/` for any behavior change.
- Run `python3 -m pytest tests/ -q` before opening the PR.
