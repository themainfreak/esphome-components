#!/usr/bin/env python3
"""Check a review verdict against the live-acceptance rules in LIVE_CHECKS.md.

Usage: check_review_verdict.py VERDICT.json [EARLIER.json ...]

Exit 0 when the verdict is fine, 1 when it is not, 2 on bad usage.

A verdict is a JSON object with:
  decision          "approve" or "reject"
  live_surface      true when the change has a live surface
  live_acceptance   list of {"item", "read", "expected"} objects
  none_reason       why a change has no live items (needed when the list is empty)
  dropped           list of {"item", "why"}: earlier items the verdict no longer carries

Each EARLIER file is an earlier verdict of the same change. Fails closed: a missing
or malformed field is a problem.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any


def _items(verdict: dict[str, Any]) -> list[dict[str, Any]]:
    items = verdict.get("live_acceptance")
    return [i for i in items if isinstance(i, dict)] if isinstance(items, list) else []


def check(verdict: dict[str, Any], earlier: list[dict[str, Any]] | None = None) -> list[str]:
    """Return the problems found in a verdict; empty means fine."""
    problems: list[str] = []
    items = _items(verdict)
    if not isinstance(verdict.get("live_acceptance"), list):
        problems.append("missing 'live_acceptance' list")
    for item in items:
        for key in ("item", "read", "expected"):
            if not str(item.get(key, "")).strip():
                problems.append(f"live item {item.get('item', '?')!r} has no '{key}'")
    if not items and not str(verdict.get("none_reason", "")).strip():
        if verdict.get("live_surface") is not False:
            problems.append("no live items and no 'none_reason' (or live_surface is not false)")
    if verdict.get("live_surface") is True and not items:
        problems.append("a change with a live surface needs live_acceptance items")
    if verdict.get("decision") == "approve":
        carried = {str(i.get("item")) for i in items}
        dropped = {
            str(d.get("item")): str(d.get("why", "")).strip()
            for d in verdict.get("dropped") or []
            if isinstance(d, dict)
        }
        for old in earlier or []:
            for item in _items(old):
                name = str(item.get("item"))
                if name in carried:
                    continue
                if not dropped.get(name):
                    problems.append(f"earlier live item {name!r} dropped silently")
    return problems


def _load(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text())
    if not isinstance(data, dict):
        raise ValueError(f"{path}: not a JSON object")
    return data


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    try:
        verdict = _load(sys.argv[1])
        earlier = [_load(p) for p in sys.argv[2:]]
    except (OSError, ValueError) as err:
        print(f"cannot read verdict: {err}")
        return 2
    problems = check(verdict, earlier)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
