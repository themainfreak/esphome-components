#!/usr/bin/env python3
"""Check a review verdict against the live-acceptance rules in LIVE_CHECKS.md.

Usage: python3 script/check_review_verdict.py VERDICT.json [EARLIER.json ...]
                                              [--record FILE]

Exit 0 when the verdict is fine, 1 when it is not, 2 on bad usage.

A verdict is the reviewer's JSON object:
  verdict           "approve" or "reject" (anything else, or missing, fails)
  live_surface      true or false (anything else, or missing, fails)
  live_acceptance   list of {"check", "how", "pass"} objects (non-empty
                    strings): the live item, its read-only read, and the
                    value that passes
  none_reason       why a change with no live surface has no live items
  dropped           list of {"check", "why"}: earlier items an approval no
                    longer carries
  findings          the reviewer's findings (not read here)

Each EARLIER file is an earlier verdict of the same change. An approval keeps
each earlier live item with the same "how" and "pass", or names it in
"dropped" with a reason. With --record, the completion record in FILE is also
checked by script/check_completion_record.py; a live-surface approval without
--record fails (rule 3 needs the record).
Fails closed: a missing or malformed field, in the verdict or an earlier one,
is a problem.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

# Run as `python3 script/check_review_verdict.py`, Python puts script/ on
# sys.path, not the repo root; add the root so `script.*` imports work.
_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

ITEM_KEYS = ("check", "how", "pass")


def _text(value: Any) -> str:
    """A field's text: a non-empty string, else "" (null, numbers, lists fail)."""
    return value.strip() if isinstance(value, str) else ""


def _items(
    verdict: dict[str, Any], label: str, problems: list[str]
) -> list[dict[str, Any]]:
    """The live_acceptance items of a verdict; malformed ones are problems."""
    raw = verdict.get("live_acceptance")
    if not isinstance(raw, list):
        problems.append(f"{label}: missing or malformed 'live_acceptance' list")
        return []
    items: list[dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            problems.append(f"{label}: live_acceptance entry is not an object")
            continue
        for key in ITEM_KEYS:
            if not _text(item.get(key)):
                name = item.get("check", "?")
                problems.append(
                    f"{label}: live item {name!r} has no '{key}' (non-empty string)"
                )
        items.append(item)
    return items


def _header(verdict: dict[str, Any], label: str, problems: list[str]) -> Any:
    """Check 'verdict' and 'live_surface'; return the decision."""
    decision = verdict.get("verdict")
    if decision not in ("approve", "reject"):
        problems.append(f"{label}: 'verdict' must be exactly 'approve' or 'reject'")
    if not isinstance(verdict.get("live_surface"), bool):
        problems.append(f"{label}: 'live_surface' must be true or false")
    return decision


def _dropped(verdict: dict[str, Any], problems: list[str]) -> dict[str, str]:
    """The 'dropped' entries by check name; absent means none, malformed fails."""
    if "dropped" not in verdict:
        return {}
    raw = verdict["dropped"]
    if not isinstance(raw, list):
        problems.append("'dropped' must be a list")
        return {}
    dropped: dict[str, str] = {}
    for entry in raw:
        if not isinstance(entry, dict) or not _text(entry.get("check")):
            problems.append("'dropped' entry is not an object with a 'check'")
            continue
        why = _text(entry.get("why"))
        if not why:
            problems.append(f"dropped item {entry['check']!r} has no 'why'")
        dropped[_text(entry["check"])] = why
    return dropped


def check(
    verdict: dict[str, Any], earlier: list[dict[str, Any]] | None = None
) -> list[str]:
    """Return the problems found in a verdict; empty means fine."""
    problems: list[str] = []
    decision = _header(verdict, "verdict", problems)
    surface = verdict.get("live_surface")
    items = _items(verdict, "verdict", problems)
    if surface is True and not items:
        problems.append("a change with a live surface needs live_acceptance items")
    if surface is False and not items and not _text(verdict.get("none_reason")):
        problems.append("no live items and no 'none_reason' (non-empty string)")
    carried = {_text(i.get("check")): i for i in items}
    dropped = _dropped(verdict, problems)
    # Earlier verdicts are always read whole (so a malformed one fails);
    # carry-forward binds approvals: each earlier item is kept with the same
    # read and expected value, or named in 'dropped' with a reason.
    for n, old in enumerate(earlier or [], 1):
        label = f"earlier verdict {n}"
        _header(old, label, problems)
        for item in _items(old, label, problems):
            name = _text(item.get("check"))
            if decision != "approve" or dropped.get(name):
                continue
            kept = carried.get(name)
            if kept is None:
                problems.append(f"earlier live item {name!r} dropped silently")
                continue
            for key in ("how", "pass"):
                if _text(kept.get(key)) != _text(item.get(key)):
                    problems.append(
                        f"earlier live item {name!r} changed its '{key}' without"
                        " a 'dropped' entry saying why"
                    )
    return problems


def needs_record(verdict: dict[str, Any]) -> bool:
    """A live-surface approval is checked only together with its PR's record."""
    return verdict.get("verdict") == "approve" and verdict.get("live_surface") is True


def _load(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: not a JSON object")
    return data


def main() -> int:
    args = sys.argv[1:]
    record = None
    if "--record" in args:
        i = args.index("--record")
        if i + 1 >= len(args):
            print(__doc__)
            return 2
        record = args[i + 1]
        del args[i : i + 2]
    if not args:
        print(__doc__)
        return 2
    try:
        verdict = _load(args[0])
        earlier = [_load(p) for p in args[1:]]
        problems = check(verdict, earlier)
        if record is None and needs_record(verdict):
            problems.append(
                "a live-surface approval needs --record with the PR body"
                " (rule 3: the completion record)"
            )
        if record is not None:
            from script.check_completion_record import check as check_record

            problems += check_record(Path(record).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"cannot read input: {err}")
        return 2
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
