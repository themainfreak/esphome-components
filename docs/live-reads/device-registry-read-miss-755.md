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

## Task 2886 follow-up

The homeassistant squad holds this capability itself, so no other holder gets a `need`. The step is a connector change: one new read-only allow rule, `WS /config/device_registry/list`, on connector `homeassistant` (beside `WS /config/entity_registry/list`). `gap_propose` with `set_connector` replaces the whole `allow` list, and the current list is not readable from the seat, so the rule is not proposed blind. The connector owner (squad homeassistant, catalog entry `homeassistant-home-assistant`) must apply this one rule through its config change. Nothing wider is asked for.
