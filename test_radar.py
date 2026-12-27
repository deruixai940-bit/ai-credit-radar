import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from radar import Offer, add_offer, load, save  # noqa: E402

TODAY = date(2026, 12, 27)


def test_days_left_and_status():
    offer = Offer(name="Devin credit", value=200, deadline="2027-01-26")
    assert offer.days_left(TODAY) == 30
    assert offer.status(TODAY) == "open"


def test_expired_and_claimed():
    old = Offer(name="Old grant", value=50, deadline="2026-12-01")
    assert old.status(TODAY) == "expired"
    old.claimed = True
    assert old.status(TODAY) == "claimed"


def test_add_assigns_incrementing_ids():
    offers = []
    first = add_offer(offers, name="A", value=10, deadline="2027-01-01")
    second = add_offer(offers, name="B", value=20, deadline="2027-02-01")
    assert (first.id, second.id) == (1, 2)


def test_add_rejects_bad_deadline():
    try:
        add_offer([], name="X", value=1, deadline="next Friday")
    except ValueError:
        pass
    else:
        raise AssertionError("bad deadline should raise ValueError")


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "offers.json"
    offers = []
    add_offer(offers, name="Google Vids", value=25, currency="videos",
              deadline="2027-01-31", url="https://vids.new")
    save(path, offers)
    loaded = load(path)
    assert len(loaded) == 1
    assert loaded[0].name == "Google Vids"
    assert loaded[0].value == 25
