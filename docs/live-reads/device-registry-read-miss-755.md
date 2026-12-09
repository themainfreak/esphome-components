# Device registry read (miss 755, tasks 2850, 2875, 2882, 3023)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## Why

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The `GET /api/config/device_registry/list` form stays refused for good. The `WS` form is the one to read: method `WS`, path `/config/device_registry/list`.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo. At the read of 2026-12-01T23:24:10Z the refusal named `WS /config/entity_registry/list` and `WS /homeassistant/expose_entity/list` among the allowed rules. The rule list may have changed since.
- The one fix is one more read-only rule, `WS /config/device_registry/list`. Nothing wider.

## Requests and routes (one record)

- Two different requests, not one chain:
  - Need 1231 (gap 529, blocker 8628), opened by task 2850. Last recorded state, read from task 2850's seat blockers view on 2026-12-01 (exact time not recorded then): open, "held (fleet task None)", no holder. Task 2875 worked on it as "need 1231 / gap 529".
  - Need 1238 (task 2872, a `connector.admin` need joined to 1231): ended failed; task 2872 was abandoned; task 2955's `connector.admin` need (ref 2872) also failed. This failure does not close 1231.
  - Fresh read, 2026-12-01T23:57:12Z (task 3036): the seat's blockers view (`blockers` scope `mine` and scope `squad`, source `real`, states `all`) returned no rows, so it shows neither 8628 nor any other request for this rule. 1231 / gap 529 therefore has no readable state from this seat now; treat it as unconfirmed, not as closed.
- Exact `gap_propose` evidence (`set_connector`, id `homeassistant`, only the rule `WS /config/device_registry/list` added; payload keys as recorded by tasks 2850 and 2875): without `id` and `base_url` -> refused "missing field"; with `id`, `base_url` and the 11 existing rules plus the new one, with `description` or the query lists (`query` on the history, logbook rules) -> refused verbatim: "only connector homeassistant's allow rules change, nothing else of it". The stored connector object cannot be read from the seat, so a copy that differs only in `allow` cannot be built. The full original payload was not kept in the repo or the seat's records, so it cannot be quoted beyond these keys.
- Other routes refused: `need` `connector.admin` ("a capability ask is never nested deeper than 2", chain 2850 <- 2845 <- 1920 <- 1183 <- 1148) and `subtask_request` to the fleet squad (task 2850 has no parent task).
- Escalation: session reply 817 (task 2850's seat) asks the steward to apply the one rule; it is the route if blocker 8628 still has no holder. This task's own session reply goes to the steward too.
- Need 1232 (gap 530) is the LG TV task's request for the same read (see `docs/live-reads/lg-tv-home-197.md`). This seat has no need-read tool and the blockers view shows no row for it (read 2026-12-01T23:57:12Z), so its state is not observed. Rule: one request for one rule. Whoever holds a need-read tool reads 1231 and 1232 first; if both are open, close one as a duplicate of the other; if both are closed or failed, file one `need` for `connector.read` on `connector:homeassistant` and quote its id here.
- Scope: the GET path in the task title is not a real Home Assistant endpoint. `WS /config/device_registry/list` is the same read-only registry data, in the same form as the allowed `WS /config/entity_registry/list`. It is not a wider right. The `GET /api/config/device_registry/list` form stays refused for good.

## Completion record

This is the only completion block in this file.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-01T23:52:55Z (task 3036) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied (requests for the rule, state not observed at 2026-12-01T23:57:12Z: need 1231 / gap 529 / blocker 8628, and need 1232 / gap 530)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```

## Task 3826 (LG TV, need 1232 / task 2852)

- Read 2026-12-09 (task 3826): `connector_call homeassistant WS /config/device_registry/list` -> refused, HTTP 403, same allow list as above. The rule is still not applied, so device d2bf25dceff2f63a6ea4f3e1daf70773 cannot be read from a seat.
- Filed gap_propose change 2166 (a holder row for `connector.read` on `connector:homeassistant*`), pending for the steward. The connector's own allow rule (`WS /config/device_registry/list`, read-only) still needs the steward or the fleet squad to apply it.
- No device value was read; none is quoted.

### Task 3826 update (2026-12-09, second run)

- Tasks covered by this file now also include 3826 (need 1232, asker task 2852, device d2bf25dceff2f63a6ea4f3e1daf70773).
- Read: `connector_call homeassistant WS /config/device_registry/list` (task 3826, second run, time not stamped by the tool) -> refused, HTTP 403: "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list".
- Change 2166 (holder row, target `connector:homeassistant*`) was rejected: too wide. It is withdrawn; no wider scope is asked.
- Retry: `gap_propose` `set_connector` for `homeassistant` with only the one rule added was refused: "connector homeassistant is not the one this task's gap names" (the gap target is the long free-text string). `subtask_request` to the fleet squad was refused: "task 3826 has no parent task". So this seat cannot get the rule applied.
- Needed from the steward or the fleet squad: add the single rule `WS /config/device_registry/list` to connector `homeassistant`, nothing else. Then any seat can read device d2bf25dceff2f63a6ea4f3e1daf70773 and quote sw_version, model, manufacturer with read time.
- Task 3826 completion record: Live items: WS /config/device_registry/list answers; Expected: registry list returned; Read: refused as quoted above (matches: no); Post-deploy check: pending; Undos: git revert of this docs commit; Status: ready for merge, not complete.
