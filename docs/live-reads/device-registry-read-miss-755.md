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

- The asked read is `connector_call` `homeassistant`, `WS /config/device_registry/list` (the form the connector uses, as for `WS /config/entity_registry/list`). It is refused today: no allow rule matches.
- Step done: a `set_connector` proposal for connector `homeassistant` was tried with `gap_propose`. It was refused because that op takes the whole connector object (`allow` list), not one added rule, and this seat cannot read the current rules. The single rule needed is `WS /config/device_registry/list` (read only, nothing wider); the connector's owner applies it by adding it to the `allow` list.
- Until that rule exists the read stays refused. Nothing in this repo changes the connector.
- Undo: `git revert` of this documentation commit.
