# Device registry read (miss 755, task 2850)

Task 2845 asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

- Home Assistant has no REST endpoint at that path. Its device registry list is a websocket command (`config/device_registry/list`), like the entity registry list the connector already allows as `WS /config/entity_registry/list`.
- The connector's allow rules are fleet config (fleetd connector config), not part of this repo.
- Step needed: add one read-only rule, `WS /config/device_registry/list`. Nothing wider.
- Filed: `need` 1231 (gap 529), capability `connector.admin` on `connector:homeassistant`. Nobody held it at filing, so it goes to the fleet squad to name a holder. Follow it there.
- After the rule exists, the read is `connector_call` with `WS /config/device_registry/list`.

## Completion record

```
Live items: none (docs only)
Expected: none
Read 1: none
Post-deploy check: none
Synced and healthy / previous build: not applicable (no deploy, no firmware change)
Undos: git revert of the merge commit
```
