#!/usr/bin/env python3
"""Merge-train check: the completion-record rules still refuse a bad "complete".

Runs without pytest. It fails when script/check_completion_record.py stops
refusing a "complete" report whose live read is "?" or whose post-deploy read
is pending, or stops accepting the example record in LIVE_CHECKS.md.
"""

from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1]))

from script.check_completion_record import check  # noqa: E402

RECORD = """Live items: sensor.x
Expected: sensor.x = on
Read 1: GET /api/states/sensor.x at 10:00 -> {read} (matches: yes)
Post-deploy check: sensor.x on -> {post}
Synced and healthy / previous build ready to reflash: build 1
Undos: git revert
Status: {status}
"""


def main() -> int:
    errors = []
    good = RECORD.format(read="on", post="11:00 on", status="complete")
    if check(good):
        errors.append("a fully read record was refused")
    if not check(RECORD.format(read="?", post="11:00 on", status="complete")):
        errors.append("complete with a '?' read was accepted")
    if not check(RECORD.format(read="on", post="pending", status="complete")):
        errors.append("complete with a pending post-deploy check was accepted")
    if check(RECORD.format(read="on", post="pending", status="ready for merge, not complete")):
        errors.append("a not-complete record with pending post-deploy was refused")
    doc = (Path(__file__).parents[1] / "LIVE_CHECKS.md").read_text()
    example = doc.split("Example record for a misses item:", 1)[1].split("```")[1]
    if check(example):
        errors.append("the LIVE_CHECKS.md example record was refused")
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
