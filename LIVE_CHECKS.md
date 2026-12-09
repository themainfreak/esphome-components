# Live checks before a change is called complete

Applies to every change of squad homeassistant: firmware here (`esphome/**`, `platformio.ini`,
`sdkconfig.defaults*`) and the `home` repo (Argo deploys a merge live). A change is complete when its
live items have been read and match, not when it merges.

Loading this file at the seat's start (as a context pack for the squad's seats in both repos) and refusing
"complete" without the quoted reads belong to the fleet model. That work is requested from the fleet squad
as task 1303 (subtask `live-checks-pack`; done_when includes a test that a seat is refused "complete"
when the live-read quotes are missing); this file merges after it. This file is the single source: the
`home` repo links to it and keeps no copy. The only copy here is the record block in
`.github/PULL_REQUEST_TEMPLATE.md`, kept verbatim by a test. Enforcement is requested from the fleet squad as
task 2801 (covering 1303; not confirmed as landed); until it has, and while no CI job runs the checker, the rule is not machine-enforced.

1. List every live item in the task's acceptance criteria.
2. For each, name the exact read-only read (HA state, history, logbook or backup info through the
   `homeassistant` connector).
3. Run each read that can run before the deploy; quote the output with its read time in the PR.
   A change that takes the operations home backup route (O2) must quote, as read-only readings with
   their read times: an HA backup (`WS /backup/info`) taken after HA's last deployed change or within
   24 h, and a restore drill that succeeded within 7 days. That route does not cover a change to a
   lock, a gas or water valve, or heating.
4. A read that needs the deploy is written in the PR as a post-deploy check: the entity and the value
   that must be seen. Do not say "done" before it has been read, then quote its output with its read
   time in the task's completion record (O6).
5. For a GitOps deploy also read "synced and healthy". For firmware name the previous build kept ready
   to reflash.
6. Name the undos in the PR by deploy path:
   - `home` (Argo): `git revert` plus the Argo sync, and the Home Assistant backup restore as the bigger
     fallback.
   - firmware: `git revert`, and reflash the previous build named in step 5; no Argo sync applies.
     Under the home backup route, also the Home Assistant backup restore.
7. Never send a command to a live device as a test; the kiosks, ReSpeaker satellites and BLE proxies are
   never exercised. A change that restarts HA must not land across an adhan or the iqamah reminders that
   follow it (adhan + learned gap, reminders at -5/-2 min before the iqamah). The merge is the merge
   queue's, never the seat's, so check the window before the queue lands the change: read
   `GET /api/states` through the `homeassistant` connector and pick the prayer-time entities (entity ids
   containing `adhan` or `iqamah`; the ids are not fixed in this repo, so quote the ids you read). Hold
   the change if any adhan or iqamah reminder falls within the window the restart covers.
8. If a read does not match, the change is not complete: rework it or revert.
9. A read that returns nothing, "?", `unknown` or `unavailable` is a failed read, not a pass. Miss 161
   (task 37): a change was called complete while its live check read "?". Name the read before the
   review (step 2), and do not call the change complete until it returns the expected value.
10. Miss 163 (task 30, `home` PR 95): a change was called complete after the merge and its live acceptance
    then failed, because the reads had not been run against the deployed state. The seat's report before the
    merge says "ready for merge, not complete". Only a later run that has read every post-deploy check, with
    each read matching its expected value, says "complete". A live item whose expected value is not written
    down before the review is itself a failure: write it (entity, value) in the PR, and if the criteria give
    no read-only read for it, ask for one (step 2) instead of merging. That later run is the seat resumed
    after the deploy; fleet task 1303's mechanism is meant to start it.
11. Miss 1021 (task 3795, `esphome-components` PR 100): the review rounds ran out and the live acceptance read
   "?" after the merge. Before `merge_ready`, run each live read the criteria name with `connector_call`
   (read only) and quote it with its read time. A read that is not possible before the deploy is written as a
   post-deploy check, and the report says "ready for merge, not complete". A criterion that no seat can read
   (for example `fleetd misses --class live_failed`, memory 215) is named in the PR as a post-deploy check for
   the fleet operator; do not claim it passed.
12. Miss 1024 (task 3826, PR 102): a change was called complete while its live read was only a record of
   refused attempts. A note that a read was refused (HTTP 403, no value) is not a read. Before review,
   either quote a successful read-only read with its read time and the entity's value, or quote the accepted
   grant that makes the read available to the run. With neither, the status is "ready for merge, not
   complete" and the report says which read is missing.

## Completion record (required before "complete")

Miss 118 (task 101, live check 10): a change was called complete after the merge without its live reads.
So the seat's final report and the PR body must carry this block; without it the change is not complete:

```
Live items: <each live item from the acceptance criteria, or "none">
Expected: <per live item, the entity and the value, written before the review>
Read 1: <connector path> at <read time> -> <quoted output> (matches: yes)
Post-deploy check: <entity and value that must be seen> -> <read time and quoted output, or "pending">
Synced and healthy (GitOps) / previous build ready to reflash (firmware): <quote or name>
Undos: <per step 6>
Status: <ready for merge, not complete | complete>
```

- Status line: "ready for merge, not complete" until every post-deploy check is read and matches; only then "complete".
- "Pending" is allowed on the `Post-deploy check:` line of a PR body only; a `Read N:` output of `pending` fails at every status, and no record that says "complete" may hold it. Read it after the deploy, quote it, then say complete.
- Write one `Read N:` line per live item (Read 1, Read 2, ...) and one `Post-deploy check:` line per read that needs the deploy; copy the line as often as needed.
- An empty, `?`, `unknown` or `unavailable` output is `(matches: no)` (step 9), never a pass.
- Optional lines, when they apply: `Backup read:` (`WS /backup/info` time and the restore drill time, step 3) and `Prayer window read:` (the adhan/iqamah entities read, step 7, for a change that restarts HA).
- Where `Expected:` really is `unknown` or `none` (a sensor that should read so), a bare `Expected: unknown` is refused when complete, while `Expected: sensor.x = unknown` passes the checker (it only tests the text after the first colon); a real `unknown` reading still fails step 9, so a task that expects that state needs a different read-only signal (for example a last_changed time), not a rephrased Expected.
- If a live item has no read-only read, say so and ask for one; do not skip it.

Check a report before saying "complete": `python3 script/check_completion_record.py <file with the PR body or report>`.
It always exits 1 when a record line (including `Status:`) is missing, a `<...>` placeholder is left,
`Expected:` is empty, `Undos:` is empty or `n/a` (one line, or bullets directly below it), or there is more
than one `Status:` line. Placeholders are refused on the Undos bullets too, and `n/a`, `none`, `?` and `pending` count as no undo. The checker validates the lines given: it does not check that every live item has its own `Read N` or post-deploy line, nor that a post-deploy output matches; the reviewer checks coverage. A `Read N:` line without `->` must give a reason (before or after the marker) and `need filed: <kind>:<id>:<path>` (the kind may have a dot, e.g. `connector.read`; a target with `?`, `unknown` or one segment is refused), or be `Read 1: n/a` when every `Live items:` line says none; a deferred read, or one with `need filed:` after `->`, never passes "complete". The checker does not verify that a timed post-deploy output matches (a `(matches: no)` note is not read); the reviewer does. A value-less `Synced and healthy ...` line with trailing prose is refused when complete. Wiring is tracked in 1303 / 2801; running the checker by hand is a stopgap with no owner yet. A failed read after `->` is refused at every status. A read note such as `(matches: yes, quoted above)` is fine; `yes/no` is not. When the status is anything but exactly "ready for merge, not complete", it also
exits 1 if a read failed, did not match (`matches: yes` is required), or the post-deploy check is pending,
empty, `?`, unknown, unavailable or has no read time. It exits 2 on bad usage. Wiring it into the seat's refusal of "complete" is
fleet task 1303 (`live-checks-pack`); that task should call this script.

## Items that read misses ("no new live_failed miss")

A seat cannot read fleetd's misses. For such an item, ask for the read with `need`: capability
`connector.read`, target `connector:fleetd:GET /misses?class=live_failed&squad=homeassistant`.
That target names the capability to request; it is not a connector the seat can call (the squad's
only listed connector is `homeassistant`). Do not try to call it, and do not count that as a failed read.
Keep Status "ready for merge, not complete" while the post-deploy check is "pending"; fill the
post-deploy line only once someone with that read has quoted it with its read time.
Never write "complete" on a record whose post-deploy line is still pending.

Example record for a misses item:

```
Live items: no new live_failed miss for squad homeassistant
Expected: no new live_failed miss for squad homeassistant after the deploy
Read 1: no read can run before the deploy, the item is the fleetd misses count; need filed: connector:fleetd:GET /misses?class=live_failed&squad=homeassistant
Post-deploy check: no new live_failed miss for squad homeassistant -> pending
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```

Notes on the example:

- "Read 1" is whatever pre-deploy read your task really has. The example shows a deferred read: no `->`, a reason, and `need filed: <kind>:<target>`. A deferred read is refused when the status says complete. When Live items is `none`, write `Read 1: n/a`. To complete, replace the deferred Read 1 with the real timed read (`Read 1: <path> at <time> -> <output> (matches: yes)`); the same observation may fill the post-deploy line, no second live read is needed. The misses item itself is only the pending post-deploy line.
- The Undos line fits a documentation-only change. A record for a firmware or home change still needs the
  step-6 undos: `git revert` plus the Argo sync (or reflashing the previous build), and the Home Assistant
  backup restore.

## Items that read the Kodi box state ("Kodi media_player idle")

HA has no `media_player.kodi` or `media_player.kodi_box` entity. Read 2026-11-29 03:46 UTC through the
`homeassistant` connector: `GET /api/states/media_player.kodi` and `GET /api/states/media_player.kodi_box` both
returned 404 `Entity not found.`
Read the box with `GET /api/states/sensor.kodi_box_now_playing` instead. Idle is state `off` with attribute
`speed` 0 (empty `title` and `media_type`). Any other state, or `speed` not 0, means playing. `unavailable`,
`unknown` or a failed read is a failed read, not idle.
Reading, 2026-11-29 03:46 UTC: state `off`, `speed` 0, `title` "", `media_type` "", last_changed
2026-11-27T15:27:42Z. So the Kodi box was idle then.
That connector belongs to squad homeassistant; a seat without it (such as media's) asks squad homeassistant for
the read (a subtask) and does not call it itself. Home Assistant cannot show a running Moonlight stream, and the
box's own reads need `host.read` on `host:coreelec-am6b` (a `need` filed by the asking run; no connector covers
it). Squad media owns the box.

## Items that read the entity registry ("entity_registry/list")

The entity registry list is a websocket command in Home Assistant, not a REST path. The `homeassistant`
connector allows it read-only as `WS /config/entity_registry/list` (and `WS /homeassistant/expose_entity/list`).
`GET /config/entity_registry/list` is refused (it matches no allow rule, and HA has no such REST path): do not
call it, and do not file a `connector.read` need for it. Use the `WS` read and quote it with its read time.

## Run the reads before the report (miss 739)

Miss 739 (task 511, `home` PR 201): the change was called complete, then its live acceptance read "?" after
the merge. The reviewer and the tie-break both refused it because no live read had been run. So, before the
review and before any report:

- Run every read of step 3 that can run now, through the `homeassistant` connector, and paste the quoted
  output with its read time into the record. "Not run" is not a read.
- Write the record's `Expected:` line (entity and value) before the review, not after it.
- If an item's read is not reachable from the seat (for example a miss count), file the `need` named in the
  misses section above in the first run, not after the review rounds are spent; the status stays
  "ready for merge, not complete" until someone quotes that read.
- Before you report, run `python3 script/check_completion_record.py <file>` on the record and stop on a
  non-zero exit.

## Rounds exhausted on a missing live read (miss 759, miss 990)

Miss 990 (task 234, `home` PR 189): review rounds ran out (recorded why: "the builder can't fix the blocking findings in its rounds: a capability fix"); its record is `docs/live-reads/live-checks-miss-990.md`.

Miss 759 (task 2852, `esphome-components` PR 59): the review ran out of rounds because the change was called
complete before its live items were read ("?"). Before the first `merge_ready`, the PR body must already hold
the completion record with a quoted `Read 1` (or the reason none can run) and an `Expected:` line. If the record
is missing, do not ask for the review: run the reads first. A record that the checker rejects (exit 1) is not
"ready for review" either. Example record: `docs/live-reads/live-checks-miss-759.md`. The checker rejects a `Read N: ... -> ?` line even when the status is "not complete"; a read that cannot run is written without `->`, with its reason and the `need`.

## Review: live acceptance items (miss 708, `approved_without_live_proof`)

Miss 708 (task 44, `home` at feaa12b15539): an earlier verdict (1684) listed live items and the approving
verdict (2389) dropped them. The squad's review loadout therefore applies these rules to every change with a
live surface (firmware here under `esphome/**`, `platformio.ini`, `sdkconfig.defaults*`; any `home` deploy path):

1. The review lists `live_acceptance` items: each live item of the task's criteria, with its read-only read
   and its expected value (entity and value; for an item with no entity, such as "no new live_failed miss",
   the read named by the need or post-deploy-check route above), or states "none" with the reason the change
   has no live surface.
2. An approval carries forward every live item an earlier verdict of the same change listed. It may drop one
   only by naming it and saying why it no longer applies; a silent drop is a refusal.
3. A change with a live surface and no `live_acceptance` list, or no completion record block above in the PR
   body, is refused (verdict "reject"), not approved. Once the items are listed and the record shows "ready
   for merge, not complete", the reviewer may approve; completion stays the member's to claim after the
   post-deploy read.
4. A live item with no read-only read is raised (a `need`, see the live-check steps above), not skipped.

`python3 script/check_review_verdict.py VERDICT.json [EARLIER.json ...] [--record PR_BODY.txt]` enforces rules
1-3 on a verdict in the reviewer's format (`verdict` approve or reject, `live_surface` true or false,
`live_acceptance` items with `check`, `how`, `pass`, `none_reason`, `dropped` items with `check`, `why`; every
text field must be a non-empty string, so `null`, numbers and lists fail). It fails closed on a missing or
unknown `verdict` or `live_surface`, in the verdict and in each earlier verdict, and on a malformed
`live_acceptance` or `dropped`. An approval must keep each earlier live item with the same `how` and `pass`;
changing either, like removing the item, needs a `dropped` entry with its reason. Rule 3 needs the PR body:
with `--record` the checker also runs `script/check_completion_record.py` on it, and a live-surface approval
checked without `--record` fails. Tests: `tests/script/test_check_review_verdict.py`.

Status of the loadout: the reviewer's instructions and the point where fleetd accepts an approval are
fleet-owned and are not in this repo, so this repo cannot wire the checker in. The subtask request to squad
fleet was refused (task 2769 has no parent task); the main must route it. Until it is wired, the reviewer or
the merge queue runs the checker by hand on a live-surface change.

## Reading this repo's own files: not a `web.read` (task 2913, gap 548)

Task 2913 stalled for days on a `web.read` need for
`raw.githubusercontent.com/themainfreak/esphome-components/main/LIVE_CHECKS.md`. Nobody holds `web.read` on that
host (gap 548), and none is needed. Read the file of a readable squad repo (`esphome-components`, `home`,
`coreelec-portkey`, `portkey-media`, `remux`, `stream-curator`) with `github_read`, for example
`github_read {repo: "esphome-components", what: "file", path: "LIVE_CHECKS.md", ref: "main"}`, and quote the ref and
read time. A repo the seat cannot read (a 403, such as `portkey`) needs a `repo.read` need or a subtask, never a
`web.read` need. The only raw-GitHub reads the squad has are the pinned `github-raw-respeaker` and
`github-api-respeaker` connectors (formatBCE/Respeaker-ESPHome-integration).

`script/check_completion_record.py` enforces this: a record line that names `web.read` together with a raw
GitHub URL of a squad repo is refused (exit 1) and says to use `github_read`.
