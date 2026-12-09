# Device registry read (miss 755, tasks 2850, 2875, 2882, 3023)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## Why

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The `GET /api/config/device_registry/list` form stays refused for good. The `WS` form is the one to read: method `WS`, path `/config/device_registry/list`.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo. The current refusal is quoted in full in the completion block (Read 1); it is the evidence for the rule set, not any older partial read.
- The one fix is one more read-only rule, `WS /config/device_registry/list`. Nothing wider.

## Requests and routes (one record)

- Two different requests, not one chain:
  - Need 1231 (gap 529, blocker 8628), opened by task 2850. Last recorded state, read from task 2850's seat blockers view on 2026-12-01 (exact time not recorded then): open, "held (fleet task None)", no holder. Task 2875 worked on it as "need 1231 / gap 529".
  - Need 1238 (task 2872, a `connector.admin` need joined to 1231): ended failed; task 2872 was abandoned; task 2955's `connector.admin` need (ref 2872) also failed. This failure does not close 1231.
  - Fresh read, 2026-12-01T23:57:12Z (task 3036): the seat's blockers view (`blockers` scope `mine` and scope `squad`, source `real`, states `all`) returned no rows, so it shows neither 8628 nor any other request for this rule. 1231 / gap 529 therefore has no readable state from this seat now; treat it as unconfirmed, not as closed.
- `gap_propose` attempts (`set_connector`, id `homeassistant`, only the rule `WS /config/device_registry/list` added), as recorded by tasks 2850 and 2875. Only the key sets and refusal texts below were kept; no connector values are quoted:
  - Attempt 1, top-level keys: `allow` only (no `id`, no `base_url`). Refusal, verbatim: "missing field".
  - Attempt 2, top-level keys: `id`, `base_url`, `allow` (the 11 existing rules plus the new one). Whether it also carried `description` or the `query` lists (nested in the history and logbook rules of `allow`) is not recorded; the earlier record says "with description or the query lists" and no more. Refusal, verbatim: "only connector homeassistant's allow rules change, nothing else of it".
  - Only these two attempts are supported by the records, so no third attempt is stated. Which of the variants of attempt 2 produced the refusal cannot be recovered from them; the original run logs are not available to this seat.
  - The stored connector object cannot be read from the seat, so a copy that differs only in `allow` cannot be built. The exact original payloads were not kept; the key sets above are the most that survive. If the original run logs are found, replace attempts 1 and 2 with them.
- Other routes refused: `need` `connector.admin` ("a capability ask is never nested deeper than 2", chain 2850 <- 2845 <- 1920 <- 1183 <- 1148) and `subtask_request` to the fleet squad (task 2850 has no parent task).
- Escalation: session reply 817 (task 2850's seat) asked the steward to apply the one rule. If blocker 8628 still has no holder, follow reply 817. A separate ask to task 2850's main is not recorded with its own reference, so it is not claimed here.
- Need 1231 and need 1232 (gap 530, the LG TV task's request for the same read, see `docs/live-reads/lg-tv-home-197.md`): state NOT observed. Reads from this seat: blockers view, scopes `mine` and `squad`, states `all`, source `real`, at 2026-12-01T23:57:12Z (task 3036): no rows. On task 3697's runs the blockers view (scopes `squad` and `waiting_on_me`) was refused by the keeper with HTTP 503 "too many run connections from this address", and the tools `need` and `subtask_request` were not available to the run, so the read could not even be requested from here. The original UTC time of the blocker 8628 read was not recorded and cannot be recovered. Because the state could not be read from this seat, task 3697 filed need 2098 (gap 738, `connector.read` on `connector:homeassistant`, state `unheld`: no capability holder matches) for the timestamped read of needs 1231 and 1232, the duplicate reconciliation, and the rule itself. Need 2098 is the one live request for this rule; the session resumes when it is done and this record is then updated with the observed states and UTC read times.
- Scope: the GET path in the task title is not a real Home Assistant endpoint. `WS /config/device_registry/list` is the same read-only registry data, in the same form as the allowed `WS /config/entity_registry/list`. It is not a wider right. The `GET /api/config/device_registry/list` form stays refused for good.

## Completion record

This is the only completion block in this file.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-01T23:52:55Z (task 3036) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied (requests for the rule: need 1231 / gap 529 / blocker 8628, and need 1232 / gap 530; state not observed, request need 2098 / gap 738 filed, last empty read 2026-12-01T23:57:12Z, later read refused by the keeper with HTTP 503)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
