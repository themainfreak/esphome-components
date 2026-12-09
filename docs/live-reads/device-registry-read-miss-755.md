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

## Task 2886 (rework)

This task cannot be closed from esphome-components. The allow rules are fleetd connector config; this repo does not hold them, so no change here can apply the rule. The task's main must route the connector change to whoever owns fleetd connector config. Until then the asking run (task 2882) should stay parked: resuming now gives the same refusal.

The one rule needed: `WS /config/device_registry/list` (method `WS`, path `/config/device_registry/list`), read-only, same kind as the allowed `WS /config/entity_registry/list`. Nothing else: other rules, auth and redact settings stay as they are.

Routes tried from task 2886's seat (none filed a request; no request id exists):

- Exact call `connector_call {"connector":"homeassistant","method":"WS","path":"/config/device_registry/list"}`: refused, HTTP 403, "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list". So the only blocker is the missing allow rule. (The form `path` = `WS /config/...` with a space is rejected earlier by the keeper: "the path is one line with no spaces or fragment"; the task's evidence call 3313 used that string.)
- `find_holder` `connector.admin` on `connector:homeassistant`: holder is squad homeassistant itself (row gap-connector.admin-6c57e987381958dd).
- `need` `connector.admin`: refused, "a capability ask is never nested deeper than 2" (chain 2886 <- 2882 <- 2845 <- 1920 <- 1183 <- 1148); it points to `gap_propose` instead.
- `gap_propose` `set_connector` (keys `op`, `id`, `connector` with `id`, `base_url`, `allow`; once with the history and logbook `query` lists, once without): refused both times, "only connector homeassistant's allow rules change, nothing else of it". A payload that differs only in `allow` is refused, so this looks like a defect in the fleetd check; the stored connector object is not readable from the seat to copy it exactly. The fleetd owner should look at it.
- `subtask_request` to squad fleet: refused, "task 2886 has no parent task".
- Escalation: session reply 954 (member homeassistant, unix time 1796782594) asks the steward to apply the rule or route it.

## Completion record

This is the only completion block in this file.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-01T23:52:55Z (task 3036) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied; task 2886 has no filed request (every route refused, see the Task 2886 section); older needs 1231 / 1232 not observed
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
