# Device registry read (miss 755, task 2850)

Task 2845 asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`. Source: Home Assistant developer docs, "WebSocket API" (https://developers.home-assistant.io/docs/api/websocket); the REST API docs (https://developers.home-assistant.io/docs/api/rest) list no registry endpoint.
- The connector's allow rules are fleet config (fleetd connector config), owned by the fleet squad, not part of this repo.
- Step needed: add one read-only rule, `WS /config/device_registry/list`. Nothing wider: the holder should apply only that rule.
- Filed: `need` 1231 (gap 529), for the `homeassistant` connector. Nobody held it at filing, so it goes to the fleet squad (owner of the fleetd connector config) to name a holder. Follow it there. The need was filed as `connector.admin` because no narrower kind covers adding a rule; it asks for that single rule only.
- After the rule exists, the read is `connector_call` with `WS /config/device_registry/list`.

## Completion record

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (2xx)
Read 1: not run from the seat: the connector has no allow rule for it, the call is refused; need 1231 filed to the fleet squad
Post-deploy check: WS /config/device_registry/list still refused -> pending (need 1231, owner: holder named by the fleet squad)
Synced and healthy / previous build: not applicable (no deploy, no firmware change)
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
