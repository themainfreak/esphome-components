# Device registry read (miss 755, tasks 2850, 2875, 2882, 3023)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## Why

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The `GET /api/config/device_registry/list` form stays refused for good. The `WS` form is the one to read: method `WS`, path `/config/device_registry/list`.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo. Today it has 11 rules: the REST reads (`/api/config`, `/api/services`, `/api/states`, `/api/history/period`, `/api/logbook`) plus `WS /backup/info`, `WS /config/entity_registry/list` and `WS /homeassistant/expose_entity/list`.
- The one fix is a 12th read-only rule, `WS /config/device_registry/list`. Nothing wider.

## History of requests

- Task 2850: a `need` (kind `connector.admin`) was filed to the fleet squad. It was never read back, so no id is known.
- Task 2882: that need (1238, joined to 1231, task 2872) ended failed and task 2872 was abandoned. No one applied the rule.
- Tasks 2850 and 2875: `gap_propose` `set_connector` was refused each time ("only connector homeassistant's allow rules change, nothing else of it"). The seat cannot read the stored connector object, so it cannot send a copy that differs only in `allow`.

## Pending request

None is pending. No open need, subtask or gap covers this rule: need 1238/1231 failed and task 2872 is abandoned. This document change files none; the next run that needs the read must file a new `need` for `connector.read` on `connector:homeassistant`, rule `WS /config/device_registry/list`, naming the fleet squad as holder, and quote its id here.

## Completion record

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-01T23:24:10Z (task 3023) -> refused, HTTP 403 "not allowed on connector homeassistant: only GET /api/config, ... WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
