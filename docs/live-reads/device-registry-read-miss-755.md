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
  - Attempt A, top-level keys: `allow` (the new rule only, or the rule list). Refusal: "missing field" (the record does not say which field; `id` and `base_url` were absent).
  - Attempt B, top-level keys: `id`, `base_url`, `allow` (the 11 existing rules plus the new one), plus `description` and, nested in the history and logbook rules of `allow`, `query` lists. Refusal, verbatim: "only connector homeassistant's allow rules change, nothing else of it".
  - Attempt C, top-level keys: `id`, `base_url`, `allow` only (no `description`, no `query` lists), was recorded by task 2875 with the same refusal as B. The original records do not give a separate refusal text for it, so none is quoted.
  - The stored connector object cannot be read from the seat, so a copy that differs only in `allow` cannot be built. The exact original payloads were not kept; the key sets above are the most that survive. If the original run logs are found, replace A to C with them.
- Other routes refused: `need` `connector.admin` ("a capability ask is never nested deeper than 2", chain 2850 <- 2845 <- 1920 <- 1183 <- 1148) and `subtask_request` to the fleet squad (task 2850 has no parent task).
- Escalation: task 2850's seat sent session reply 817 to the steward (rung 1 of the question ladder), asking it to apply the one rule, and asked task 2850's main through the same route. If blocker 8628 still has no holder, follow reply 817 and ask the steward again, citing 817. This task's own session reply goes to the steward too.
- Need 1231 and need 1232 (gap 530, the LG TV task's request for the same read, see `docs/live-reads/lg-tv-home-197.md`): the state of both is NOT observed. Read attempts from this seat: blockers view (scopes `mine`, `squad`, `waiting_on_me`) returned no row at 2026-12-01T23:57:12Z (task 3036); on task 3697's run the same view was refused by the keeper (HTTP 503 "too many run connections from this address"), so no read was possible. The original UTC time of the blocker 8628 read was not recorded and cannot be recovered. This seat has no need-read tool. Duplicates rule: one request for one rule. The steward, who can see needs, is asked (reply 817) to read 1231 and 1232 with timestamps and, if both are open, close one as a duplicate; if both are closed or failed, file one `need` for `connector.read` on `connector:homeassistant`.
- Scope: the GET path in the task title is not a real Home Assistant endpoint. `WS /config/device_registry/list` is the same read-only registry data, in the same form as the allowed `WS /config/entity_registry/list`. It is not a wider right. The `GET /api/config/device_registry/list` form stays refused for good.

## Completion record

This is the only completion block in this file.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-01T23:52:55Z (task 3036) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied (requests for the rule: need 1231 / gap 529 / blocker 8628, and need 1232 / gap 530; state not observed, last empty read 2026-12-01T23:57:12Z, later read refused by the keeper with HTTP 503)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
