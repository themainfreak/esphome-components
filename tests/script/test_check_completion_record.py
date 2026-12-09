"""Tests for script/check_completion_record.py, one rule per test."""

import pytest

from script.check_completion_record import check

TEMPLATE = """Live items: sensor.x
Expected: sensor.x = on
Read 1: GET /api/states/sensor.x at 10:00 -> {read} (matches: {m})
Post-deploy check: sensor.x on -> {post}
Synced and healthy / previous build ready to reflash: build 1
Undos: git revert
Status: {status}
"""
GOOD_POST = "11:00 on"


def rec(read="on", m="yes", post=GOOD_POST, status="complete") -> str:
    return TEMPLATE.format(read=read, m=m, post=post, status=status)


def test_good_complete_ok() -> None:
    assert check(rec()) == []


def test_not_complete_with_pending_ok() -> None:
    assert check(rec(post="pending", status="ready for merge, not complete")) == []


def test_pending_refused() -> None:
    assert check(rec(post="pending"))


@pytest.mark.parametrize("read", ["?", "unknown", "unavailable", ""])
def test_failed_read_refused_even_when_matches_yes(read: str) -> None:
    assert any("failed read" in p for p in check(rec(read=read)))


def test_non_matching_read_with_good_value_refused() -> None:
    assert any("does not match" in p for p in check(rec(m="no")))


@pytest.mark.parametrize("post", ["?", "unknown", "unavailable", ""])
def test_untimed_post_deploy_refused(post: str) -> None:
    assert check(rec(post=post))


@pytest.mark.parametrize(
    "post", ["11:00 ?", "11:00 unknown", "11:00 unavailable", '2026-11-20 10:00 "unknown"', "11:00 'None'"]
)
def test_timed_failed_post_deploy_refused(post: str) -> None:
    assert any("failed post-deploy read" in p for p in check(rec(post=post)))


@pytest.mark.parametrize("post", ["11:00", "2026-11-20 10:00 ", '11:00 ""'])
def test_post_deploy_time_without_output_refused(post: str) -> None:
    assert any("no output" in p for p in check(rec(post=post)))


def test_dated_post_deploy_ok() -> None:
    assert check(rec(post='2026-11-20 10:00 "on"')) == []


def test_status_with_not_complete_inside_claim_checked() -> None:
    assert check(rec(read="?", status="complete (earlier: not complete)"))


def test_post_deploy_without_read_time_refused() -> None:
    assert any("read time" in p for p in check(rec(post="on")))


@pytest.mark.parametrize("line", ["Live items:", "Expected:", "Read 1:", "Post-deploy check:",
                                  "Synced and healthy", "Undos:", "Status:"])
def test_missing_line_refused(line: str) -> None:
    text = "\n".join(x for x in rec().splitlines() if not x.startswith(line))
    assert any("missing" in p for p in check(text))


def test_later_not_complete_phrase_does_not_hide_claim() -> None:
    text = rec(read="?") + "\nnote: earlier said ready for merge, not complete\n"
    assert check(text)


@pytest.mark.parametrize("status", ["completed", "done", "Complete."])
def test_other_claims_checked(status: str) -> None:
    assert check(rec(read="?", status=status))


def test_bulleted_lines_checked() -> None:
    text = "\n".join("- " + x for x in rec(read="?").splitlines())
    assert any("failed read" in p for p in check(text))


@pytest.mark.parametrize("old", ["Expected: sensor.x = on", "Synced and healthy / previous build ready to reflash: build 1"])
@pytest.mark.parametrize("empty", ["", " ?", " pending"])
def test_empty_expected_or_synced_refused_when_complete(old: str, empty: str) -> None:
    text = rec().replace(old, old.split(":")[0] + ":" + empty)
    assert check(text)
    relaxed = check(text.replace("Status: complete", "Status: ready for merge, not complete"))
    assert bool(relaxed) == (old.startswith("Expected") and empty == "")


def _misses_example() -> str:
    from pathlib import Path

    doc = (Path(__file__).parents[2] / "LIVE_CHECKS.md").read_text()
    section = doc.split("Example record for a misses item:", 1)[1]
    return section.split("```")[1].removeprefix("\n")


def test_doc_misses_example_is_accepted() -> None:
    assert check(_misses_example()) == []


def test_doc_misses_example_refused_when_complete() -> None:
    block = _misses_example().replace(
        "Status: ready for merge, not complete", "Status: complete"
    )
    assert check(block)


def _doc_block() -> str:
    from pathlib import Path

    doc = (Path(__file__).parents[2] / "LIVE_CHECKS.md").read_text()
    section = doc.split("Live items: <each", 1)[1]
    return "Live items: <each" + section.split("```")[0]


def _template_block() -> str:
    from pathlib import Path

    text = (Path(__file__).parents[2] / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text()
    block = text.split("Live items: <each", 1)[1].split("```")[0]
    block = "Live items: <each" + block
    return block


def test_template_block_matches_live_checks_block() -> None:
    assert _template_block() == _doc_block()


def test_unfilled_template_block_refused_with_reasons() -> None:
    problems = check(_template_block())
    assert any("unfilled placeholder: Expected" in p for p in problems)
    assert any("unfilled placeholder: Undos" in p for p in problems)
    assert any("unfilled placeholder: Read 1" in p for p in problems)


def test_partially_filled_template_refused() -> None:
    text = _template_block()
    text = text.replace('<each live item from the acceptance criteria, or "none">', "sensor.x")
    text = text.replace("<quoted output> (matches: yes)", "on (matches: yes)")
    text = text.replace("<connector path> at <read time>", "GET /api/states/sensor.x at 10:00")
    text = text.replace('<read time and quoted output, or "pending">', "pending")
    text = text.replace("Status: <ready for merge, not complete | complete>", "Status: ready for merge, not complete")
    problems = check(text)
    assert any("Expected" in p for p in problems)
    assert any("Undos" in p for p in problems)
    assert any("Synced" in p for p in problems)


def test_not_complete_with_placeholder_undos_refused() -> None:
    text = rec(status="ready for merge, not complete").replace("Undos: git revert", "Undos: <per step 6>")
    assert any("Undos" in p for p in check(text))


def test_yes_no_placeholder_not_a_match() -> None:
    assert any("matches" in p for p in check(rec(m="yes/no")))


def test_complete_record_above_template_block_refused() -> None:
    assert any("more than one" in p for p in check(rec() + "\n" + _template_block()))


def test_complete_record_above_old_not_complete_status_refused() -> None:
    text = rec(read="?") + "\nStatus: ready for merge, not complete\n"
    assert any("more than one" in p for p in check(text))


def test_empty_undos_refused() -> None:
    assert any("Undos" in p for p in check(rec().replace("Undos: git revert", "Undos:")))


def test_na_undos_refused() -> None:
    assert any("Undos" in p for p in check(rec().replace("Undos: git revert", "Undos: n/a")))


def test_undos_as_bullets_accepted() -> None:
    text = rec().replace("Undos: git revert", "Undos:\n- git revert\n- restore the backup")
    assert check(text) == []


def test_placeholder_bullet_undos_refused() -> None:
    text = rec().replace("Undos: git revert", "Undos:\n- <per step 6>")
    assert any("placeholder" in p for p in check(text))


def test_matches_yes_with_note_accepted() -> None:
    assert check(rec(m="yes, quoted above")) == []


def test_failed_read_refused_even_when_not_complete() -> None:
    assert check(rec(read="?", post="pending", status="ready for merge, not complete"))


def _miss_759_record() -> str:
    from pathlib import Path

    doc = (Path(__file__).parents[2] / "docs/live-reads/live-checks-miss-759.md").read_text()
    return doc.split("```")[1].removeprefix("\n")


def test_miss_759_record_accepted() -> None:
    assert check(_miss_759_record()) == []


def test_miss_759_record_refused_when_complete() -> None:
    assert check(
        _miss_759_record().replace("Status: ready for merge, not complete", "Status: complete")
    )


def _miss_755_record() -> str:
    from pathlib import Path

    doc = (Path(__file__).parents[2] / "docs/live-reads/device-registry-read-miss-755.md").read_text()
    return doc.split("```")[1].removeprefix("\n")


def test_miss_755_record_accepted() -> None:
    assert check(_miss_755_record()) == []


def test_miss_755_record_refused_when_complete() -> None:
    assert check(
        _miss_755_record().replace("Status: ready for merge, not complete", "Status: complete")
    )


def _miss_990_record() -> str:
    from pathlib import Path

    doc = (Path(__file__).parents[2] / "docs/live-reads/live-checks-miss-990.md").read_text()
    return doc.split("```")[1].removeprefix("\n")


def test_miss_990_record_accepted() -> None:
    assert check(_miss_990_record()) == []


def test_miss_990_record_refused_when_complete() -> None:
    assert check(
        _miss_990_record().replace("Status: ready for merge, not complete", "Status: complete")
    )


def _task_3694_record() -> str:
    from pathlib import Path

    doc = (Path(__file__).parents[2] / "docs/live-reads/fleetd-misses-read-task-3694.md").read_text()
    return doc.split("```")[1].removeprefix("\n")


def test_task_3694_record_accepted() -> None:
    assert check(_task_3694_record()) == []


def test_task_3694_record_refused_when_complete() -> None:
    assert check(_task_3694_record().replace("Status: ready for merge, not complete", "Status: complete"))


def test_miss_739_complete_with_unrun_read_refused() -> None:
    """Miss 739: called complete, then the live read was "?"; the reviewer found no read run."""
    assert check(rec(read="not run", m="yes"))
    assert check(rec(read="?", m="yes", post="?"))


def test_miss_739_not_run_read_with_reason_ok_when_not_complete() -> None:
    record = rec(status="ready for merge, not complete").replace(
        "Read 1: GET /api/states/sensor.x at 10:00 -> on (matches: yes)",
        "Read 1: miss count not reachable from the seat, need filed",
    )
    assert check(record) == []
