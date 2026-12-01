# Device registry read (miss 755, task 2850)

A live acceptance item asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo.
- Step needed: add one read-only rule, `WS /config/device_registry/list`. Nothing wider: the holder should apply only that rule.
- Filed: a `need` for the `homeassistant` connector, routed to the fleet squad (owner of the fleetd connector config), which names a holder. Look it up by its target (`connector:homeassistant`, rule `WS /config/device_registry/list`); no id is quoted here because it was not read back. The need was filed as `connector.admin` because no narrower kind covers adding a rule; it asks for that single rule only.
- After the rule exists, the read is `connector_call` with `WS /config/device_registry/list`.

## Completion record

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (2xx)
Read 1: no read time: it cannot run from the seat, the connector has no allow rule for it and the call is refused; replace this line with the real read and its time once the rule exists; need filed to the fleet squad
Post-deploy check: WS /config/device_registry/list still refused -> pending (the need above, owner: holder named by the fleet squad)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```

## Task 2882 (miss 764): close note

- Working call form: `connector_call` `homeassistant`, method `WS`, path `/config/device_registry/list`. The brief's form (method `GET`, path `WS /config/device_registry/list`) is refused by the keeper before the connector. Read 2026-12-01 22:15 UTC (task 3005), refused (HTTP 403): "the path is one line with no spaces or fragment".
- Read 2026-12-01 22:15 UTC (task 3005), method `WS`, path `/config/device_registry/list`: refused, HTTP 403: "WS /config/device_registry/list is not allowed on connector homeassistant: only GET /api/config, GET /api/services, GET /api/states, GET /api/states/*, GET /api/history/period, GET /api/history/period/*, GET /api/logbook, GET /api/logbook/*, WS /backup/info, WS /config/entity_registry/list, WS /homeassistant/expose_entity/list".
- Why it stays refused: the one fix is a single read-only allow rule, `WS /config/device_registry/list`, in the fleetd connector config (not in this repo). The earlier `connector.admin` need (1238, joined to 1231, task 2872) ended failed and task 2872 was abandoned.
- Fresh request: subtask 3006, filed to the fleet squad (repo fleet-next) by task 3005, for that single rule. Its holder is the fleet squad.
- Open step: once subtask 3006 merges, read with the working call form above; it must return 2xx.
- Undo: `git revert` of this documentation commit.
