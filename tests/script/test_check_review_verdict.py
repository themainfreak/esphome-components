"""Tests for script/check_review_verdict.py, one rule per test."""

import json
from pathlib import Path
import subprocess
import sys
from typing import Any

import pytest

from script import check_review_verdict as crv
from script.check_review_verdict import check

ITEM = {"check": "sensor.x on", "how": "GET /api/states/sensor.x", "pass": "on"}
OTHER = {"check": "b", "how": "r", "pass": "e"}

SCRIPT = Path(__file__).resolve().parents[2] / "script" / "check_review_verdict.py"
GOOD_RECORD = """Live items: sensor.x on
Expected: sensor.x = on
Read 1: GET /api/states/sensor.x at 10:00 -> on (matches: yes)
Post-deploy check: sensor.x on -> pending
Synced and healthy / previous build ready to reflash: build 1
Undos: git revert
Status: ready for merge, not complete
"""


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
    rec = tmp_path / "r.txt"
    rec.write_text(GOOD_RECORD, encoding="utf-8")
    for argv, code in (
        (["x", str(good), "--record", str(rec)], 0),
        (["x", str(bad), "--record", str(rec)], 1),
        (["x", str(good), str(earlier), "--record", str(rec)], 1),
        (["x", str(good), "--record"], 2),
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


@pytest.mark.parametrize("key", ["check", "how", "pass"])
@pytest.mark.parametrize("value", [None, 0, 1, [], ["x"], {}, {"a": "b"}, " "])
def test_item_field_not_a_string_refused(key: str, value: Any) -> None:
    item = dict(ITEM, **{key: value})
    assert check(verdict(live_acceptance=[item]))


@pytest.mark.parametrize("value", [None, 0, ["docs"], {}, " "])
def test_none_reason_not_a_string_refused(value: Any) -> None:
    v = verdict(live_surface=False, live_acceptance=[], none_reason=value)
    assert check(v)


@pytest.mark.parametrize("value", [None, 0, ["gone"], {}])
def test_drop_reason_not_a_string_refused(value: Any) -> None:
    v = verdict(dropped=[{"check": "b", "why": value}])
    assert check(v, [verdict(live_acceptance=[ITEM, OTHER])])


@pytest.mark.parametrize("value", ["", {}, 0, "b", None])
def test_malformed_dropped_refused(value: Any) -> None:
    assert check(verdict(dropped=value))


def test_drop_entry_without_check_refused() -> None:
    assert check(verdict(dropped=[{"why": "gone"}]))


@pytest.mark.parametrize(
    "old",
    [
        {"live_surface": True, "live_acceptance": [ITEM]},
        {"verdict": "maybe", "live_surface": True, "live_acceptance": [ITEM]},
        {"verdict": "reject", "live_acceptance": [ITEM]},
        {"verdict": "reject", "live_surface": "yes", "live_acceptance": [ITEM]},
    ],
)
def test_malformed_earlier_header_refused(old: dict[str, Any]) -> None:
    assert check(verdict(), [old])


@pytest.mark.parametrize("key", ["how", "pass"])
def test_earlier_item_weakened_without_drop_refused(key: str) -> None:
    weaker = dict(ITEM, **{key: "something weaker"})
    assert check(verdict(live_acceptance=[weaker]), [verdict()])


def test_earlier_item_changed_with_drop_reason_ok() -> None:
    changed = dict(ITEM, how="GET /api/history/period?filter_entity_id=sensor.x")
    v = verdict(
        live_acceptance=[changed],
        dropped=[{"check": ITEM["check"], "why": "history read replaces state read"}],
    )
    assert check(v, [verdict()]) == []


def _run(*args: str) -> int:
    """Run the checker as documented: python3 script/check_review_verdict.py."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=SCRIPT.parents[1],
        capture_output=True,
        text=True,
        check=False,
    ).returncode


def test_cli_subprocess_record(tmp_path: Path) -> None:
    good = tmp_path / "g.json"
    rec_ok = tmp_path / "ok.txt"
    rec_bad = tmp_path / "b.txt"
    good.write_text(json.dumps(verdict()), encoding="utf-8")
    rec_ok.write_text(GOOD_RECORD, encoding="utf-8")
    rec_bad.write_text("no record here", encoding="utf-8")
    assert _run(str(good), "--record", str(rec_ok)) == 0
    assert _run(str(good), "--record", str(rec_bad)) == 1


def test_live_surface_approval_without_record_refused(tmp_path: Path) -> None:
    good = tmp_path / "g.json"
    good.write_text(json.dumps(verdict()), encoding="utf-8")
    assert _run(str(good)) == 1


def test_no_live_surface_without_record_ok(tmp_path: Path) -> None:
    docs = tmp_path / "d.json"
    v = verdict(live_surface=False, live_acceptance=[], none_reason="docs only")
    docs.write_text(json.dumps(v), encoding="utf-8")
    assert _run(str(docs)) == 0
