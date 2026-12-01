# Live checks before a change is called complete

Applies to every change of squad homeassistant: firmware here (`esphome/**`, `platformio.ini`,
`sdkconfig.defaults*`) and the `home` repo (Argo deploys a merge live). A change is complete when its
live items have been read and match, not when it merges.

Loading this file at the seat's start (as a context pack for the squad's seats in both repos) and refusing
"complete" without the quoted reads belong to the fleet model. That work is requested from the fleet squad
as task 1303 (subtask `live-checks-pack`; done_when includes a test that a seat is refused "complete"
when the live-read quotes are missing); this file merges after it. This file is the single source: the
`home` repo links to it and keeps no copy.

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
   no read-only read for it, ask for one (step 2) instead of merging.

## Completion record (required before "complete")

Miss 118 (task 101, live check 10): a change was called complete after the merge without its live reads.
So the seat's final report and the PR body must carry this block; without it the change is not complete:

```
Live items: <each live item from the acceptance criteria, or "none">
Expected: <per live item, the entity and the value, written before the review>
Read 1: <connector path> at <read time> -> <quoted output> (matches: yes/no)
Post-deploy check: <entity and value that must be seen> -> <read time and quoted output, or "pending">
Synced and healthy (GitOps) / previous build ready to reflash (firmware): <quote or name>
Undos: <per step 6>
Status: <ready for merge, not complete | complete>
```

- Status line: "ready for merge, not complete" until every post-deploy check is read and matches; only then "complete".
- "Pending" is allowed in the PR; it is not allowed in the word "complete". Read it after the deploy, quote it, then say complete.
- If a live item has no read-only read, say so and ask for one; do not skip it.

Check a report before saying "complete": `python3 script/check_completion_record.py <file with the PR body or report>`.
It exits 1 when a record line (including `Status:`) is missing, or when the status is anything but
"not complete" while a read failed, did not match, or the post-deploy check is pending, empty, `?`, unknown,
unavailable or has no read time. It exits 2 on bad usage. Wiring it into the seat's refusal of "complete" is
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
Read 1: connector:homeassistant GET /api/config at 2026-11-27T10:00:00Z -> {"state": "RUNNING"} (matches: yes)
Post-deploy check: no new live_failed miss for squad homeassistant -> pending
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```

Notes on the example:

- "Read 1" is whatever pre-deploy read your task really has; the one shown is only a stand-in. If no read can
  run before the deploy, say so. The misses item itself is only the pending post-deploy line.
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

## Items that read the device registry ("device_registry/list")

Miss 763 (task 2850): `GET /api/config/device_registry/list` on the `homeassistant` connector matched no allow
rule. That refusal comes from the connector, before any request reaches HA, so it does not show whether HA has
the path. HA's device registry list is a websocket command (`config/device_registry/list`), the same kind as
`config/entity_registry/list` above; HA documents no REST path for it. Not checked live: the REST path is not
callable until a rule allows it.

Where the request is held: need 1231 (gap 529), filed in task 2850's run for the single rule `WS /config/device_registry/list`
and routed to the fleet squad, which owns the fleetd connector config (see
`docs/live-reads/device-registry-read-miss-755.md`). Task 2875 is the capability request routed to squad
homeassistant for the same rule. This seat's own `gap_propose` (`set_connector`) was refused by the keeper
(it needs the whole connector definition), so no second proposal exists: need 1231 / gap 529 is the one to follow.
The right asked for is `connector.read` on `connector:homeassistant:WS /config/device_registry/list`
(read-only, nothing wider). The squad homeassistant owns the catalog entry `homeassistant-home-assistant`, but the
allow rules are applied by the fleet squad's config change with the steward's or a founder's approval.
Current state: pending. Until the rule is applied the device registry read is a failed read, and the REST path
stays refused.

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

## Rounds exhausted on a missing live read (miss 759)

Miss 759 (task 2852, `esphome-components` PR 59): the review ran out of rounds because the change was called
complete before its live items were read ("?"). Before the first `merge_ready`, the PR body must already hold
the completion record with a quoted `Read 1` (or the reason none can run) and an `Expected:` line. If the record
is missing, do not ask for the review: run the reads first. A record that the checker rejects (exit 1) is not
"ready for review" either. Example record: `docs/live-reads/live-checks-miss-759.md`. The checker rejects a `Read N: ... -> ?` line even when the status is "not complete"; a read that cannot run is written without `->`, with its reason and the `need`.
