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
Read 1: refused, connector_call 3313 (2026-12-01): `WS /config/device_registry/list` matches no allow rule of connector `homeassistant`; replace with the real read and its time once the rule exists
Post-deploy check: WS /config/device_registry/list still refused -> pending (need 1239, which joined need 1231 on `connector.admin` for `connector:homeassistant`; see the task 2886 record below)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```

# Device registry read (miss 766, task 2886)

Miss 766 is the same refused read, `WS /config/device_registry/list`, hit by task 2882.

- State: still refused. The connector `homeassistant` has no allow rule for it.
- Why the seat did not send the rule itself: `gap_propose` with `set_connector` takes the whole connector (`base_url`, `auth`, `redact`, `allow`, ...) and replaces it. A first attempt with only `allow` was refused with `change: missing field base_url`. The seat reads only the 11 allow rules listed in its connector data, not the auth or redact settings, so a full replacement would be sent blind.
- What was done: a `need` for `connector.admin` on `connector:homeassistant` (need 1239) was filed. It joined need 1231 on the same object (gap 529, task 2872). It asks for one read-only rule, `WS /config/device_registry/list`, with every other rule and setting unchanged. `subtask_request` to the fleet squad was refused because task 2886 has no parent task.
- Check after the rule exists: `connector_call {"connector": "homeassistant", "method": "GET", "path": "WS /config/device_registry/list"}` is answered, not refused.

## Completion record (task 2886)

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (2xx)
Read 1: refused, connector_call 3313 (2026-12-01), no allow rule matches
Post-deploy check: pending, until need 1239 / 1231 is applied
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
