#!/usr/bin/env python3
"""Check the completion record block that LIVE_CHECKS.md requires.

Usage: check_completion_record.py FILE   (FILE holds the PR body or final report)

Exit 0 when the record is fine, 1 when it is not, 2 on bad usage.

The record needs exactly one "Status:" line. Always checked: every required line,
no unfilled <...> placeholder, a real Undos entry (on the line or as bullets below it;
not "n/a"), and a non-empty Expected line. Only a single status line that says
"not complete" skips the match and post-deploy checks. A failed read ("?", unknown, ...)
after "->" is refused at every status. A Read line without "->" needs a reason and
"need filed: <kind>:<id>:<path>" (the kind may have a dot, e.g. connector.read; the reason may come before or after the marker) (or "n/a" when every Live items line says none); a deferred read never passes a complete claim. The checker validates the lines given; it does not check that every live item has its own Read N or post-deploy line, nor that a post-deploy output matches. Anything else (a missing status, "complete", "completed",
"done") is a claim of completion and fails closed. More than one Status line fails.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

REQUIRED = (
    "Live items:",
    "Expected:",
    "Read 1:",
    "Post-deploy check:",
    "Synced and healthy",
    "Undos:",
    "Status:",
)
TIME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}[T ])?\d{1,2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?\s*")
DEFERRED_RE = re.compile(r"\bneed(?: filed)?:\s*[\w.-]+:[\w.-]+:(?:(?:GET|WS|POST|HEAD)\s+)?\S+", re.I)
NA_RE = re.compile(r"n/a(,? no live items?)?\.?", re.I)
LABEL_ONLY_RE = re.compile(
    r"(synced and healthy( \(gitops\))?( / previous build ready to reflash( \(firmware\))?)?"
    r"|previous build ready to reflash( \(firmware\))?)\.?",
    re.I,
)
# the same label with only trailing prose and no value ("Synced and healthy (GitOps), to confirm after deploy")
LABEL_PROSE_RE = re.compile(r"(synced and healthy|previous build ready to reflash)[^:]*", re.I)
MATCHES_NOTE_RE = re.compile(r"\(matches:\s*yes\b[^)]*\)", re.I)
PLACEHOLDER_RE = re.compile(r"<[^<>]+>")
FAILED_READS = ("?", "unknown", "unavailable", "none", "null", "", "not run", "n/a", "na", "pending")


def _lines(text: str) -> list[str]:
    """Lines without leading spaces, bullets or quote marks."""
    return [re.sub(r"^[\s>*\-+]+", "", line).strip() for line in text.splitlines()]


def _value(line: str) -> str:
    """The quoted output after '->' of a read line, without the matches note."""
    if "->" not in line:
        return ""
    value = line.split("->", 1)[1]
    value = re.split(r"\(matches", value, flags=re.I)[0]
    return value.strip().strip("\"'`").strip()


def _after_colon(line: str) -> str:
    return line.split(":", 1)[1].strip().strip("\"'`").strip()


def _undos_problems(text: str) -> list[str]:
    """The Undos entry: text on the line, or bullets right below it; never n/a."""
    raw = text.splitlines()
    for i, line in enumerate(raw):
        stripped = re.sub(r"^[\s>*\-+]+", "", line).strip()
        if not stripped.lower().startswith("undos:"):
            continue
        entry = _after_colon(stripped)
        if not entry:
            below = []
            for nxt in raw[i + 1 :]:
                if not nxt.strip():
                    break
                if not re.match(r"^\s*[>]?\s*[-*+]\s+\S", nxt):
                    break
                below.append(re.sub(r"^[\s>*\-+]+", "", nxt).strip())
            entry = " ".join(below)
        if not entry:
            return ["empty 'Undos:' line"]
        if PLACEHOLDER_RE.search(entry):
            return [f"unfilled placeholder: Undos: {entry}"]
        if entry.lower().rstrip(".") in ("n/a", "na", "none", "?", "pending"):
            return [f"'Undos:' names no undo: {entry}"]
    return []


def _read_kind(line: str, lines: list[str]) -> str:
    """One class per Read N line: read (has '->'), na (no live items) or deferred."""
    if "->" in line and not DEFERRED_RE.search(line.split("->", 1)[1]):
        return "read"
    body = MATCHES_NOTE_RE.sub("", line.split(":", 1)[1]).strip()
    declared = [x.split(":", 1)[1].strip().rstrip(".").lower() for x in lines if x.lower().startswith("live items:")]
    if declared and all(d == "none" for d in declared) and NA_RE.fullmatch(body):
        return "na"
    return "deferred"


def _deferred_problem(body: str) -> str:
    """Why a deferred read is not valid, or an empty string."""
    found = DEFERRED_RE.search(body)
    if not found:
        return "read without '->' needs a reason and 'need filed: <kind>:<id>:<path>' (no placeholder, no short target)"
    reason = (body[: found.start()] + " " + body[found.end() :]).strip(" ;,.:-")
    target = found.group(0).split(":", 2)[2].strip().strip("\"'`")
    if len(re.findall(r"[a-z]{3,}", reason, re.I)) == 0 or reason.lower() in FAILED_READS:
        return "deferred read has no real reason"
    if PLACEHOLDER_RE.search(body) or any(
        seg.strip().lower() in FAILED_READS for seg in re.split(r"[:\s]+", target)
    ) or target.startswith("<"):
        return "deferred read has a placeholder reason or target"
    return ""


# A squad repo's raw GitHub URL is read with github_read, never through a web.read need
# (task 2913 sat 7 days on such a need, gap 548). Only the pinned respeaker connectors are raw reads.
RAW_SQUAD_URL_RE = re.compile(r"raw\.githubusercontent\.com/(?!formatBCE/)[\w.-]+/[\w.-]+", re.I)


def _is_failed(value: str) -> bool:
    return value.lower() in FAILED_READS


def check(text: str) -> list[str]:
    """Return the problems found in a report; empty means fine."""
    lines = _lines(text)
    problems = [
        f"missing '{key}' line"
        for key in REQUIRED
        if not any(line.lower().startswith(key.lower()) for line in lines)
    ]
    statuses = [line for line in lines if line.lower().startswith("status:")]
    if len(statuses) > 1:
        problems.append("more than one 'Status:' line: keep a single record")
    for line in lines:
        if (
            line.lower().startswith(tuple(k.lower() for k in REQUIRED)) or re.match(r"read \d+:", line.lower())
        ) and PLACEHOLDER_RE.search(line):
            problems.append(f"unfilled placeholder: {line}")
    problems.extend(_undos_problems(text))
    for line in lines:
        if RAW_SQUAD_URL_RE.search(line) and "web.read" in line.lower():
            problems.append(f"web.read need on a squad repo's raw URL: read it with github_read instead: {line}")
    for line in lines:
        if line.lower().startswith("expected:") and not _after_colon(line):
            problems.append("empty 'Expected:' line")
    kinds: dict[str, str] = {}
    for line in lines:
        if not re.match(r"read \d+:", line.lower()):
            continue
        kinds[line] = _read_kind(line, lines)
        if kinds[line] == "read":
            if _is_failed(_value(line)):
                problems.append(f"failed read: {line}")
        elif kinds[line] == "deferred":
            problem = _deferred_problem(line.split(":", 1)[1].strip())
            if problem:
                problems.append(f"{problem}: {line}")
    for line in lines:
        if LABEL_ONLY_RE.fullmatch(line) or (LABEL_PROSE_RE.fullmatch(line) and ":" not in line):
            problems.append(f"no value after the label: {line}")
    if len(statuses) == 1 and re.fullmatch(
        r"status:\s*ready for merge, not complete\.?", statuses[-1], re.I
    ):
        return problems
    for line in lines:
        low = line.lower()
        if low.startswith(("expected:", "synced and healthy", "previous build")):
            if re.sub(r"^[^:]*:", "", line).strip().strip("\"'`").lower() in FAILED_READS + ("pending",):
                problems.append(f"complete claimed with an empty or pending line: {line}")
        elif re.match(r"read \d+:", low):
            kind = kinds.get(line, "read")
            if kind == "deferred":
                problems.append(f"complete claimed with a read that did not run: {line}")
            elif kind == "na":
                continue
            elif re.search(r"\(matches:\s*no", low):
                problems.append(f"read does not match: {line}")
            elif not re.search(r"\(matches:\s*yes\b(?!\s*/)", low):
                problems.append(f"read has no 'matches: yes': {line}")
        elif low.startswith("post-deploy check:"):
            if re.search(r"(?<![\w-])pending(?![\w-])", line.split("->", 1)[1].lower() if "->" in line else low):
                problems.append("complete claimed while the post-deploy check is pending")
            elif "->" not in line:
                problems.append(f"post-deploy check has no read: {line}")
            else:
                time_match = TIME_RE.match(_value(line))
                if not time_match:
                    problems.append(f"post-deploy read has no read time: {line}")
                    continue
                output = _value(line)[time_match.end() :].strip().strip("\"'`").strip()
                if not output:
                    problems.append(f"post-deploy read has no output: {line}")
                elif _is_failed(output):
                    problems.append(f"failed post-deploy read: {line}")
    return problems


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_completion_record.py FILE", file=sys.stderr)
        return 2
    problems = check(Path(sys.argv[1]).read_text())
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
