#!/usr/bin/env python3
"""Check a review verdict against the live-acceptance rules in LIVE_CHECKS.md.

Usage: check_review_verdict.py VERDICT.json [EARLIER.json ...] [--record FILE]

Exit 0 when the verdict is fine, 1 when it is not, 2 on bad usage.

A verdict is the reviewer's JSON object:
  verdict           "approve" or "reject" (anything else, or missing, fails)
  live_surface      true or false (anything else, or missing, fails)
  live_acceptance   list of {"check", "how", "pass"} objects: the live item, its
                    read-only read, and the value that passes
  none_reason       why a change with no live surface has no live items
  dropped           list of {"check", "why"}: earlier items an approval no
                    longer carries
  findings          the reviewer's findings (not read here)

Each EARLIER file is an earlier verdict of the same change. With --record, the
completion record in FILE is also checked by script/check_completion_record.py.
Fails closed: a missing or malformed field, in the verdict or an earlier one,
is a problem.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

ITEM_KEYS = ("check", "how", "pass")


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
            if not str(item.get(key, "")).strip():
                name = item.get("check", "?")
                problems.append(f"{label}: live item {name!r} has no '{key}'")
        items.append(item)
    return items


def check(
    verdict: dict[str, Any], earlier: list[dict[str, Any]] | None = None
) -> list[str]:
    """Return the problems found in a verdict; empty means fine."""
    problems: list[str] = []
    decision = verdict.get("verdict")
    if decision not in ("approve", "reject"):
        problems.append("'verdict' must be exactly 'approve' or 'reject'")
    surface = verdict.get("live_surface")
    if not isinstance(surface, bool):
        problems.append("'live_surface' must be true or false")
    items = _items(verdict, "verdict", problems)
    if surface is True and not items:
        problems.append("a change with a live surface needs live_acceptance items")
    reason = str(verdict.get("none_reason", "")).strip()
    if surface is False and not items and not reason:
        problems.append("no live items and no 'none_reason'")
    carried = {str(i.get("check")) for i in items}
    raw_dropped = verdict.get("dropped") or []
    dropped: dict[str, str] = {}
    if not isinstance(raw_dropped, list):
        problems.append("'dropped' must be a list")
        raw_dropped = []
    for d in raw_dropped:
        if isinstance(d, dict):
            dropped[str(d.get("check"))] = str(d.get("why", "")).strip()
        else:
            problems.append("'dropped' entry is not an object")
    # Earlier verdicts are always read (so a malformed one fails);
    # carry-forward binds approvals.
    for n, old in enumerate(earlier or [], 1):
        for item in _items(old, f"earlier verdict {n}", problems):
            name = str(item.get("check"))
            if decision == "approve" and name not in carried and not dropped.get(name):
                problems.append(f"earlier live item {name!r} dropped silently")
    return problems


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
