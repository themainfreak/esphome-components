# Device registry read (miss 755, task 2850)

Task 2845 asked for `GET /api/config/device_registry/list` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

- Home Assistant has no REST endpoint at that path. The device registry is websocket-only (`config/device_registry/list`).
- The connector's allow rules are fleet config, not part of this repo.
- Needed step (owner of the connector config): add one read-only rule, `WS /config/device_registry/list`, next to the existing `WS /config/entity_registry/list`. Nothing wider.
- After that, the read is `connector_call` with `WS /config/device_registry/list`.

No firmware or device is changed by this note.
