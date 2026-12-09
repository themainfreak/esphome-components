# Device registry read (miss 755, tasks 2850, 2875, 2882, 3023)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## Why

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The `GET /api/config/device_registry/list` form stays refused for good. The `WS` form is the one expected to match once the rule is deployed: method `WS`, path `/config/device_registry/list`. No form has succeeded yet, so this is not a verified recipe.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo. The current refusal, with the full rule list, is quoted under "Observed refusals" (task 3005, 2026-12-05T06:33:34Z); it is the evidence for the rule set.
- The one fix is one more read-only rule, `WS /config/device_registry/list`. Nothing wider.

## Requests and routes (one record)

- Task 2850: a `need` (kind `connector.admin`) was filed to the fleet squad. Its request ID was not recorded at the time. Task 2850 opened need 1231; need 1238 was task 2872's need, joined to 1231 (see "Earlier requests").
- Task 2882: need 1238 (task 2872, joined to 1231) ended failed and task 2872 was abandoned. No one applied the rule.
- Tasks 2850 and 2875: `gap_propose` `set_connector` was refused each time ("only connector homeassistant's allow rules change, nothing else of it"). The seat cannot read the stored connector object, so it cannot send a copy that differs only in `allow`.

## Pending request

Subtask 3006 (fleet squad, repo fleet-next, filed by task 3005) is the request for the single rule `WS /config/device_registry/list`. No commit, PR reference or read time for a merge of 3006 is recorded in this repo, and this seat read no source for one, so this record does not claim it merged (earlier tasks' wording that it was merged had no source and is dropped). A lagging connector deploy cannot be told from a missing merge; whoever reads fleet-next adds the reference here. The rule was still refused at the read of 2026-12-05T06:33:34Z, so the connector config may not be deployed yet. The next step is a read-only recheck of the call forms below; do not file another need unless 3006 is shown reverted. Needs 1238/1231 (task 2872, failed) and 1232 (gap 530, see `docs/live-reads/lg-tv-home-197.md`) are superseded by 3006.

## Observed refusals (each is one attempt, not a verdict on the form)

- Miss 764, call 3309 (recorded in the task evidence, quoted from the review of PR #75): method `GET`, path `WS /config/device_registry/list`. The recorded text of call 3309 is "matches none of its allow rules". The asker's resume check uses this form, so it is the fallback: try method `WS`, path `/config/device_registry/list` first, then this form.
- Task 3005, 2026-12-01T22:15Z and again 2026-12-05T06:37:11Z (keeper only, no connector reached): the same method `GET`, path `WS /config/device_registry/list`, refused HTTP 403: "the path is one line with no spaces or fragment". This differs from call 3309; the keeper's path check may have changed since, so do not rely on either result alone.
- Task 3005, 2026-12-05T06:33:34Z: method `WS`, path `/config/device_registry/list`. Reached the connector, refused HTTP 403: "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list". The existing `WS /config/entity_registry/list` rule is keyed the same way, so this form is the one expected to match once the rule is deployed. No form has succeeded yet.

## Earlier requests (from main, historical: superseded by subtask 3006, file no new need)

- Two different requests, not one chain:
  - Need 1231 (gap 529, blocker 8628), opened by task 2850. Last recorded state, read from task 2850's seat blockers view on 2026-12-01 (exact time not recorded then): open, "held (fleet task None)", no holder. Task 2875 worked on it as "need 1231 / gap 529".
  - Need 1238 (task 2872, a `connector.admin` need joined to 1231): ended failed; task 2872 was abandoned; task 2955's `connector.admin` need (ref 2872) also failed. This failure does not close 1231.
  - Fresh read, 2026-12-01T23:57:12Z (task 3036): the seat's blockers view (`blockers` scope `mine` and scope `squad`, source `real`, states `all`) returned no rows, so it shows neither 8628 nor any other request for this rule. 1231 / gap 529 therefore has no readable state from this seat now; treat it as unconfirmed, not as closed.
- `gap_propose` attempts (`set_connector`, id `homeassistant`, only the rule `WS /config/device_registry/list` added), as recorded by tasks 2850 and 2875. Only the key sets and refusal texts below were kept; no connector values are quoted:
  - Attempt 1, top-level keys: `allow` only (no `id`, no `base_url`). Refusal, verbatim: "missing field".
  - Attempt 2, top-level keys: `id`, `base_url`, `allow` (the 11 existing rules plus the new one). Whether it also carried `description` or the `query` lists (nested in the history and logbook rules of `allow`) is not recorded; the earlier record says "with description or the query lists" and no more. Refusal, verbatim: "only connector homeassistant's allow rules change, nothing else of it".
  - Task 2886's seat also made `gap_propose` attempts, once with the history and logbook `query` lists and once without (see "Task 2886 (rework)"); the two attempts above are those of tasks 2850 and 2875, and the records of 2850/2875 do not say which variant they sent. Only these attempts are supported by the records, so no third attempt is stated. Which of the variants of attempt 2 produced the refusal cannot be recovered from them; the original run logs are not available to this seat.
  - The stored connector object cannot be read from the seat, so a copy that differs only in `allow` cannot be built. The exact original payloads were not kept; the key sets above are the most that survive. If the original run logs are found, replace attempts 1 and 2 with them.
- Other routes refused: `need` `connector.admin` ("a capability ask is never nested deeper than 2", chain 2850 <- 2845 <- 1920 <- 1183 <- 1148) and `subtask_request` to the fleet squad (task 2850 has no parent task).
- Escalation: no escalation to task 2850's main is recorded. The escalations on record are session reply 817 (task 2850's seat, to the steward) and, newer, session reply 954 (task 2886's seat, to the steward; see "Task 2886 (rework)").
- Which request is live: subtask 3006 (see Pending request) is the one live route for the rule; needs 1231 / gap 529 / blocker 8628 and 1232 / gap 530 are superseded by it. State of 1231: observed date-only by task 2850's seat on 2026-12-01 (open, held (fleet task None), no holder; UTC time not recorded). State of 1232: no observed state. This seat's blockers view returned no rows at 2026-12-01T23:57:12Z (task 3036) and was later refused by the keeper with HTTP 503 "too many run connections from this address" (task 3697 runs). Fleet-state read of needs 1231 and 1232: task 3697 tried to file it as `need` kinds `fleet.read` and `fleet_read` (target `need:1231`). Refused, HTTP 403: `fleet.read` "is not a capability kind"; `fleet_read` "the session already waits for a capability (need 2098)". `find_holder` for `fleet.read` on `need:1231` returned no holder. So no read of 1231/1232 with a UTC time exists; the actual refusals are recorded here. No join or close of 1232 into 1231 was done, because no state read of either exists; 1232 / gap 530 has its own record in `docs/live-reads/lg-tv-home-197.md`. Need 2098 is unheld and nobody closes it; while subtask 3006 stands no `fleet_read` re-file is needed.
- Need 2098 (gap 738, `connector.read` on `connector:homeassistant`), filed by task 3697 to ask for that read: its state is `unheld` (no capability holder matches), so nobody will pick it up. It is withdrawn as a route: do not wait for it, and do not file another request for the rule while 3006 stands.
- Scope: the GET path in the task title is not a real Home Assistant endpoint. `WS /config/device_registry/list` is the same read-only registry data, in the same form as the allowed `WS /config/entity_registry/list`. It is not a wider right. The `GET /api/config/device_registry/list` form stays refused for good.

## Task 2886 (rework)

This task cannot be closed from esphome-components. The allow rules are fleetd connector config, which this repo does not hold. The rule is the one requested by subtask 3006 (fleet squad, repo fleet-next, filed by task 3005); do not route a duplicate. Until the 3006 rule is deployed the asking run (task 2882) stays parked: resuming gives the same refusal.

The one rule needed: `WS /config/device_registry/list` (method `WS`, path `/config/device_registry/list`), read-only, same kind as the allowed `WS /config/entity_registry/list`. Nothing else.

Routes tried from task 2886's seat (no request was filed by task 2886; the request for this rule is 3006):

- Exact call `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}`: refused, HTTP 403, "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list". Re-read by task 4013 at 2026-12-09T17:36:44Z with the same call: refused, HTTP 403, same text as quoted here. The refusal names the allow rules, so the only blocker is the missing rule, not path syntax. Pass condition for the post-deploy read: the call returns a body containing the device registry list (not just a 2xx). Accepted forms: first `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}`; fallback, the form the asking run's check uses, `connector_call {"connector":"homeassistant","method":"GET","path":"WS /config/device_registry/list"}` (evidence calls 3309 and 3313 used it and were refused on the allow rules). Task 4013 also read the fallback at 2026-12-09T17:36:44Z: refused, HTTP 403, "the path is one line with no spaces or fragment" (keeper, no connector reached), so it cannot pass while the keeper keeps that check; only the first form can.
- `find_holder` `connector.admin` on `connector:homeassistant`: answered "squad homeassistant itself", row `gap-connector.admin-6c57e987381958dd`. That row is a gap record, not a credential this seat holds. The seat's one self-serve route, `gap_propose` `set_connector`, was refused (next bullet), and the gap row names no credential, so the route was tried, not skipped. Whether the squad can apply the rule directly is for the task's main to confirm; the rule is already requested as 3006.
- `need` `connector.admin`: refused, "a capability ask is never nested deeper than 2" (chain 2886 <- 2882 <- 2845 <- 1920 <- 1183 <- 1148); it points to `gap_propose`.
- `gap_propose` `set_connector` (keys `op`, `id`, `connector` with `id`, `base_url`, `allow`; once with the history and logbook `query` lists, once without): refused both times, "only connector homeassistant's allow rules change, nothing else of it". Open observation for the fleetd owner, not a diagnosis: the stored connector object cannot be read from the seat, so the payload may lack fields the seat cannot see. No gap or defect id was filed for it: task 4013's seat has no `gap_propose` or defect tool, so it cannot file one. Filing is pending: no defect id exists yet. It must go to the fleetd owner (fleet squad) with these payload keys (`op`, `id`, `connector` with `id`, `base_url`, `allow`) and the refusal text; whoever files it records its id here.
- `subtask_request` to squad fleet: refused, "task 2886 has no parent task".
- Escalation: session reply 954 (member homeassistant, task 2886, unix time 1796782594) asked the steward to apply the rule or route it. Holder reference: subtask 3006.
- Subtask 3006 state: no read time, PR or commit of a merge is recorded and this record does not claim it merged. The rule was still refused on 2026-12-05T06:33:34Z (task 3005) and at 2026-12-09T17:36:44Z (task 4013); whoever reads fleet-next should add the merge reference here.

## Completion record

This is the only completion block in this file.

```
Live items: `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}` answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}` at 2026-12-01T23:52:55Z (task 3036) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Read 2: `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}` at 2026-12-05T06:33:34Z (task 3005) -> refused, HTTP 403 "not allowed on connector homeassistant: only GET /api/config, ... WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Read 3: `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}` at 2026-12-09T17:36:44Z (task 4013) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending; the call `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}` must return a body with the device registry list. The GET form `connector_call {"connector":"homeassistant","method":"GET","path":"WS /config/device_registry/list"}` is diagnostic only, not accepted as the post-deploy check. Route: subtask 3006 (rule deployment not observed); task 2886 filed no request (every self-serve route refused; escalation session reply 954). Older needs 1231 / 1232 not observed. Merging this file does not close capability 2886: it completes only when the connector owner deploys the 3006 rule
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit; it worked when `git show HEAD:docs/live-reads/device-registry-read-miss-755.md` on the reverted main fails (file absent from the tree) or shows the pre-change text
Status: ready for merge, not complete
```

## Task 3827 (rule class `WS /config/device_registry/*`)

Task 3827 asked for one allow rule covering the class, for example `WS /config/device_registry/*`, so that later paths of the class need no new request. Routes tried from its seat:

- `gap_propose` `set_connector` (id `homeassistant`, base_url, the 11 existing rules plus `WS /config/device_registry/*`): refused, HTTP 403, "connector homeassistant is not the one this task's gap names (`connector:homeassistant WS /config/device_registry/list`)". The ids `homeassistant`, `connector:homeassistant`, the full gap target and `homeassistant WS /config/device_registry/list` were all refused the same way.
- `connector_call` `homeassistant` `WS` `/config/device_registry/list`: refused, HTTP 403, same allow-rule list as above (11 rules, no device registry rule).

What is needed from someone who can edit the connector config: add the single rule `WS /config/device_registry/*` (read-only, covers `list`) to connector `homeassistant` and keep the 11 existing rules. Nothing wider. Until then the capability is not available to task 2845 and its checks (rule allowed, webostv `sw_version` and `model` quoted with a read time) cannot run.

### Task 3827, rework round 1 (routes tried again)

Read time of every refusal below: 2026-12-09T18:24Z (UTC).

- Class rule versus single path: `WS /config/device_registry/*` is the same kind of right as the earlier `/list` request, read only (a websocket `config/device_registry/*` read, same as the allowed `WS /config/entity_registry/list`). The task asks for the class rule so later paths join one request. If the owner prefers the narrow form, `WS /config/device_registry/list` alone meets task 2845's need. The class rule supersedes the single-path rule; it is not applied either way.
- `subtask_request` to squad fleet: refused, "task 3827 has no parent task".
- `need` `connector.admin` on `connector:homeassistant`: refused, "a capability request 5 deep (3827 <- 2845 <- 1920 <- 1183 <- 1148): never nested deeper than 2"; it points to `gap_propose`, saying it serves task 824.
- `gap_propose` `set_connector` (id `homeassistant`, base_url, the 11 existing rules plus `WS /config/device_registry/*`, reason naming task 824): refused again, HTTP 403, "connector homeassistant is not the one this task's gap names (`connector:homeassistant WS /config/device_registry/list`)". The keeper compares the connector id with the whole gap target string, so no connector id can match. This is a keeper defect (set_connector cannot be filed for a gap whose target is `connector:<id> <resource>`); it is reported here and in the session reply, with the payload above. No request id exists: nothing could be filed ("none filed").
- Post-deploy read-only check: `connector_call homeassistant WS /config/device_registry/list` must return the registry body, then the webostv device `sw_version` and `model` are quoted with the read time.
- Undo: `git revert` of this docs commit; the connector rule, once applied, is removed by restoring the previous 11-rule allow list.

### Task 3827, filed request (rework round 2)

- Rejected: change 2231 (holder row for `WS /config/device_registry/*`). The reviewer found the wildcard also matches mutating commands (`config/device_registry/update`, `remove_config_entry`).
- Filed: change 2313, a holder row `connector.read` on `connector:homeassistant WS /config/device_registry/list` (exact path, no wildcard), holder connector `homeassistant`, pending for the steward. It serves task 3827 (asked by 2845). The older subtask 3006 (fleet squad) for the same narrow rule is also standing.
- The `set_connector` refusal (HTTP 403, the connector id is compared with the whole gap target) is an observation from the refusal text only, with the payload given above; it is not a confirmed defect and no defect id is filed.
- Post-deploy check (read-only): `connector_call homeassistant WS /config/device_registry/list` must return the registry; then the webostv device `sw_version` and `model` are quoted with the read time. A read at 2026-12-09 this run was still refused (HTTP 403, 11 rules).
- Undo: `git revert` of this docs commit; an applied rule is removed by restoring the 11-rule allow list.

Status for task 3827: ready for merge, not complete (this status is scoped to task 3827 and is not the file's completion record). The capability is not available until change 2313 or subtask 3006 is applied.
