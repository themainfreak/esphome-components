"""Tests for script/check_review_verdict.py, one rule per test."""

from typing import Any

from script.check_review_verdict import check

ITEM = {"item": "sensor.x on", "read": "GET /api/states/sensor.x", "expected": "on"}


def verdict(**kw: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "decision": "approve",
        "live_surface": True,
        "live_acceptance": [ITEM],
    }
    base.update(kw)
    return base


def test_live_change_with_items_ok() -> None:
    assert check(verdict()) == []


def test_live_change_without_items_refused() -> None:
    assert check(verdict(live_acceptance=[]))


def test_missing_list_refused() -> None:
    v = verdict()
    del v["live_acceptance"]
    assert check(v)


def test_item_without_read_refused() -> None:
    assert check(verdict(live_acceptance=[{"item": "a", "expected": "on"}]))


def test_no_live_surface_with_reason_ok() -> None:
    assert check(verdict(live_surface=False, live_acceptance=[], none_reason="docs only")) == []


def test_earlier_item_dropped_silently_refused() -> None:
    other = {"item": "b", "read": "r", "expected": "e"}
    assert check(verdict(), [verdict(live_acceptance=[ITEM, other])])


def test_earlier_item_dropped_with_reason_ok() -> None:
    other = {"item": "b", "read": "r", "expected": "e"}
    v = verdict(dropped=[{"item": "b", "why": "device removed"}])
    assert check(v, [verdict(live_acceptance=[ITEM, other])]) == []


def test_reject_may_omit_earlier_items() -> None:
    other = {"item": "b", "read": "r", "expected": "e"}
    assert check(verdict(decision="reject"), [verdict(live_acceptance=[ITEM, other])]) == []
