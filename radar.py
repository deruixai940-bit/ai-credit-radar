#!/usr/bin/env python3
"""AI Credit Radar — track free AI credits and offers before they expire.

A tiny, dependency-free CLI. You keep a JSON list of offers (free credits,
trial quotas, token grants) with deadlines; the radar tells you what is
still claimable, what expires soon, and what you already missed.

Usage:
    python3 radar.py list            # all offers, soonest deadline first
    python3 radar.py soon [days]     # offers expiring within N days (default 7)
    python3 radar.py add --name "Devin Cloud credit" --value 200 \
        --currency USD --deadline 2027-01-26 --url https://app.devin.ai \
        --note "30 days, no card required"
    python3 radar.py claim <id>      # mark an offer as claimed
    python3 radar.py stats           # totals: claimed / open / expired value

Data lives in data/offers.json next to this script (override with
--file PATH or the AI_CREDIT_RADAR_FILE environment variable).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path

DEFAULT_FILE = Path(__file__).resolve().parent / "data" / "offers.json"


@dataclass
class Offer:
    name: str
    value: float
    deadline: str  # ISO date, YYYY-MM-DD
    currency: str = "USD"
    url: str = ""
    note: str = ""
    claimed: bool = False
    claimed_on: str = ""
    id: int = 0

    def days_left(self, today: date | None = None) -> int:
        today = today or date.today()
        return (date.fromisoformat(self.deadline) - today).days

    def status(self, today: date | None = None) -> str:
        if self.claimed:
            return "claimed"
        return "expired" if self.days_left(today) < 0 else "open"


def load(path: Path) -> list[Offer]:
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Offer(**item) for item in raw]


def save(path: Path, offers: list[Offer]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(o) for o in sorted(offers, key=lambda o: o.id)]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def add_offer(offers: list[Offer], **kwargs) -> Offer:
    offer = Offer(id=max((o.id for o in offers), default=0) + 1, **kwargs)
    date.fromisoformat(offer.deadline)  # validate early, raise on bad input
    offers.append(offer)
    return offer


def format_offer(offer: Offer, today: date | None = None) -> str:
    left = offer.days_left(today)
    when = (f"claimed {offer.claimed_on}" if offer.claimed
            else f"{left} day(s) left" if left >= 0
            else f"expired {-left} day(s) ago")
    line = (f"#{offer.id:<3} [{offer.status(today):>7}] "
            f"{offer.currency} {offer.value:>8.2f}  {offer.name}  "
            f"(deadline {offer.deadline}, {when})")
    if offer.url:
        line += f"\n      {offer.url}"
    if offer.note:
        line += f"\n      {offer.note}"
    return line


def cmd_list(args, offers):
    for offer in sorted(offers, key=lambda o: o.deadline):
        print(format_offer(offer))
    if not offers:
        print("No offers yet. Add one with: radar.py add --help")
    return 0


def cmd_soon(args, offers):
    today = date.today()
    hits = [o for o in offers
            if not o.claimed and 0 <= o.days_left(today) <= args.days]
    for offer in sorted(hits, key=lambda o: o.deadline):
        print(format_offer(offer, today))
    if not hits:
        print(f"Nothing expiring within {args.days} day(s).")
    return 0


def cmd_add(args, offers):
    offer = add_offer(offers, name=args.name, value=args.value,
                      currency=args.currency, deadline=args.deadline,
                      url=args.url, note=args.note)
    print("Added:")
    print(format_offer(offer))
    return 0


def cmd_claim(args, offers):
    for offer in offers:
        if offer.id == args.id:
            offer.claimed = True
            offer.claimed_on = date.today().isoformat()
            print("Claimed:")
            print(format_offer(offer))
            return 0
    print(f"No offer with id {args.id}.", file=sys.stderr)
    return 1


def cmd_stats(args, offers):
    today = date.today()
    buckets: dict[str, dict[str, float]] = {}
    for offer in offers:
        bucket = buckets.setdefault(offer.currency,
                                    {"claimed": 0.0, "open": 0.0,
                                     "expired": 0.0})
        bucket[offer.status(today)] += offer.value
    if not buckets:
        print("No offers yet.")
        return 0
    for currency, totals in sorted(buckets.items()):
        print(f"{currency}: claimed {totals['claimed']:.2f} | "
              f"still open {totals['open']:.2f} | "
              f"missed {totals['expired']:.2f}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="radar.py",
        description="Track free AI credits and offers before they expire.")
    parser.add_argument("--file", type=Path,
                        default=Path(os.environ.get(
                            "AI_CREDIT_RADAR_FILE", DEFAULT_FILE)),
                        help="path to offers JSON file")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list all offers by deadline")

    soon = sub.add_parser("soon", help="offers expiring within N days")
    soon.add_argument("days", type=int, nargs="?", default=7)

    add = sub.add_parser("add", help="add an offer")
    add.add_argument("--name", required=True)
    add.add_argument("--value", type=float, required=True)
    add.add_argument("--currency", default="USD")
    add.add_argument("--deadline", required=True, help="YYYY-MM-DD")
    add.add_argument("--url", default="")
    add.add_argument("--note", default="")

    claim = sub.add_parser("claim", help="mark an offer as claimed")
    claim.add_argument("id", type=int)

    sub.add_parser("stats", help="claimed / open / missed totals")

    args = parser.parse_args(argv)
    offers = load(args.file)
    handler = {"list": cmd_list, "soon": cmd_soon, "add": cmd_add,
               "claim": cmd_claim, "stats": cmd_stats}[args.command]
    code = handler(args, offers)
    if args.command in ("add", "claim") and code == 0:
        save(args.file, offers)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
