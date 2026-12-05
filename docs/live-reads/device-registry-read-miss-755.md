# Device registry read (miss 755, tasks 2850, 2875, 2882, 3023)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## Why

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The `GET /api/config/device_registry/list` form stays refused for good. The `WS` form is the one to read: method `WS`, path `/config/device_registry/list`.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo. At the read of 2026-12-01T23:24:10Z the refusal named `WS /config/entity_registry/list` and `WS /homeassistant/expose_entity/list` among the allowed rules. The rule list may have changed since.
- The one fix is one more read-only rule, `WS /config/device_registry/list`. Nothing wider.

## History of requests

- Task 2850: a `need` (kind `connector.admin`) was filed to the fleet squad. Its request ID was not known at the time of task 2850; it was later identified as need 1238 (see next bullet).
- Task 2882: that need (1238, joined to 1231, task 2872) ended failed and task 2872 was abandoned. No one applied the rule.
- Tasks 2850 and 2875: `gap_propose` `set_connector` was refused each time ("only connector homeassistant's allow rules change, nothing else of it"). The seat cannot read the stored connector object, so it cannot send a copy that differs only in `allow`.

## Pending request

This PR filed no request. Need 1238/1231 (task 2872) failed and task 2872 is abandoned. `docs/live-reads/lg-tv-home-197.md` records need 1232 (gap 530) for the same `WS /config/device_registry/list` read; its status was not read from this seat and may still be open. The next run that needs the read must check need 1232 first and file a new `need` for `connector.read` on `connector:homeassistant` (fleet squad as holder) only if 1232 is closed or failed, quoting the new id here.

## Quoted refusals (task 3005)

- Method `GET`, path `WS /config/device_registry/list` (the brief's form): refused by the keeper before the connector, HTTP 403: "the path is one line with no spaces or fragment". Read 2026-12-01T22:15Z.
- Method `WS`, path `/config/device_registry/list` (the working call form): reaches the connector, refused HTTP 403 at 2026-12-05T06:33:34Z: "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list".
- Request filed by task 3005: subtask 3006 (fleet squad, repo fleet-next) for the single rule. It is merged, but the rule was still not live at the read above; the connector config may not be deployed yet. Re-read before filing anything new.

## Completion record

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: connector_call homeassistant WS /config/device_registry/list at 2026-12-05T06:33:34Z (task 3005) -> refused, HTTP 403 "not allowed on connector homeassistant: only GET /api/config, ... WS /config/entity_registry/list, WS /homeassistant/expose_entity/list" (matches: no)
Post-deploy check: pending, the rule is not applied
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
