# Device registry read (miss 755, tasks 2850, 2875, 2882, 3023)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## Why

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The `GET /api/config/device_registry/list` form stays refused for good. The `WS` form is the one to read: method `WS`, path `/config/device_registry/list`.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo. At the read of 2026-12-01T23:24:10Z the refusal named `WS /config/entity_registry/list` and `WS /homeassistant/expose_entity/list` among the allowed rules. The rule list may have changed since.
- The one fix is one more read-only rule, `WS /config/device_registry/list`. Nothing wider.

## Requests and routes (one record)

- Task 2850 filed a `need` (kind `connector.admin`) to the fleet squad. Task 2872's need 1238 (joined to 1231) ended failed and task 2872 was abandoned. The ids 1231 and 1238 belong to that failed chain: treat them as closed, not as an open request.
- Tasks 2850 and 2875: `gap_propose` `set_connector` was refused each time with "only connector homeassistant's allow rules change, nothing else of it". The seat cannot read the stored connector object, so it cannot send a copy that differs only in `allow`.
- Need 1232 (gap 530) is the LG TV task's request for the same read (see `docs/live-reads/lg-tv-home-197.md`). Its state cannot be read from this seat (no need-read tool). Rule: one request for one rule. Whoever next holds a need-read tool reads 1232 first; if it is open, join it; if closed or failed, file one `need` for `connector.read` on `connector:homeassistant` and quote its id here.
- Scope: the GET path in the task title is not a real Home Assistant endpoint. `WS /config/device_registry/list` is the same read-only registry data, in the same form as the allowed `WS /config/entity_registry/list`. It is not a wider right. The `GET /api/config/device_registry/list` form stays refused for good.

## Completion record

This is the only completion block in this file.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-01T23:52:55Z (task 3036) -> refused, HTTP 403 "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied (open request: need 1232 / gap 530, state not read)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
