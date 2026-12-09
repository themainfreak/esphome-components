"""Tests for script/check_review_verdict.py, one rule per test."""

import json
from pathlib import Path
from typing import Any

import pytest

from script import check_review_verdict as crv
from script.check_review_verdict import check

ITEM = {"check": "sensor.x on", "how": "GET /api/states/sensor.x", "pass": "on"}
OTHER = {"check": "b", "how": "r", "pass": "e"}


def verdict(**kw: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "verdict": "approve",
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


def test_item_without_how_refused() -> None:
    assert check(verdict(live_acceptance=[{"check": "a", "pass": "on"}]))


@pytest.mark.parametrize("value", [None, "", "maybe", "approved"])
def test_unknown_verdict_refused(value: Any) -> None:
    assert check(verdict(verdict=value))


def test_missing_verdict_refused_even_when_dropping() -> None:
    v = verdict()
    del v["verdict"]
    assert check(v, [verdict(live_acceptance=[ITEM, OTHER])])


@pytest.mark.parametrize("value", [None, "true", 1])
def test_malformed_live_surface_refused(value: Any) -> None:
    assert check(verdict(live_surface=value))


def test_missing_live_surface_refused() -> None:
    v = verdict()
    del v["live_surface"]
    assert check(v)


def test_no_live_surface_with_reason_ok() -> None:
    v = verdict(live_surface=False, live_acceptance=[], none_reason="docs only")
    assert check(v) == []


def test_no_live_surface_without_reason_refused() -> None:
    assert check(verdict(live_surface=False, live_acceptance=[]))


def test_earlier_item_dropped_silently_refused() -> None:
    assert check(verdict(), [verdict(live_acceptance=[ITEM, OTHER])])


def test_earlier_item_dropped_with_reason_ok() -> None:
    v = verdict(dropped=[{"check": "b", "why": "device removed"}])
    assert check(v, [verdict(live_acceptance=[ITEM, OTHER])]) == []


def test_drop_with_empty_reason_refused() -> None:
    v = verdict(dropped=[{"check": "b", "why": " "}])
    assert check(v, [verdict(live_acceptance=[ITEM, OTHER])])


def test_reject_may_omit_earlier_items() -> None:
    v = verdict(verdict="reject")
    assert check(v, [verdict(live_acceptance=[ITEM, OTHER])]) == []


def test_malformed_earlier_verdict_refused() -> None:
    assert check(verdict(), [{"verdict": "reject", "live_acceptance": "x"}])
    assert check(verdict(), [{"verdict": "reject", "live_acceptance": ["x"]}])


def test_cli_exit_codes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    good = tmp_path / "g.json"
    bad = tmp_path / "b.json"
    earlier = tmp_path / "e.json"
    good.write_text(json.dumps(verdict()), encoding="utf-8")
    bad.write_text(json.dumps(verdict(live_acceptance=[])), encoding="utf-8")
    earlier_verdict = verdict(live_acceptance=[ITEM, OTHER])
    earlier.write_text(json.dumps(earlier_verdict), encoding="utf-8")
    for argv, code in (
        (["x", str(good)], 0),
        (["x", str(bad)], 1),
        (["x", str(good), str(earlier)], 1),
        (["x"], 2),
        (["x", str(tmp_path / "missing.json")], 2),
    ):
        monkeypatch.setattr("sys.argv", argv)
        assert crv.main() == code


def test_cli_checks_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    good, rec = tmp_path / "g.json", tmp_path / "r.txt"
    good.write_text(json.dumps(verdict()), encoding="utf-8")
    rec.write_text("no record here", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["x", str(good), "--record", str(rec)])
    assert crv.main() == 1
