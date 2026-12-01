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

- Asked: `connector_call` `homeassistant`, `WS /config/device_registry/list` (method `WS`; the `GET` form in the brief is refused by the keeper before it reaches the connector, because a path may not contain spaces).
- Read again at the end of this task: refused, HTTP 403, "not allowed on connector homeassistant". The connector's allow rules are the REST reads (`/api/config`, `/api/services`, `/api/states`, `/api/history/period`, `/api/logbook`) plus `WS /backup/info`, `WS /config/entity_registry/list` and `WS /homeassistant/expose_entity/list`.
- Why it stays refused: the one fix is a single read-only allow rule, `WS /config/device_registry/list`, in the fleetd connector config (not in this repo). This seat cannot read or edit that config. `gap_propose` `set_connector` was refused (it needs the full connector object, and only the allow rules may change). The `connector.admin` need (1238, joined to 1231, task 2872) ended failed and task 2872 was abandoned, so no one applied the rule.
- Step done: the exact rule was named and the request filed; nothing wider was asked for.
- Open step: the connector's owner applies that one rule. Then the read is method `WS`, path `/config/device_registry/list`.
- Undo: `git revert` of this documentation commit.

## Task 2875 (need 1231 / gap 529): rework note

- Read again: `WS /config/device_registry/list` on `homeassistant` is still refused (HTTP 403, same allow list as above). The rule is not applied.
- Tried `gap_propose` `set_connector` for id `homeassistant` with only that one rule added. It was refused in turn: without `id` and `base_url` ("missing field"), then with them but with `description` or the query lists ("only connector homeassistant's allow rules change, nothing else of it"). The seat cannot read the stored connector object, so it cannot send a copy that differs only in `allow`; the registry shows 11 rules, the connector needs a 12th: `WS /config/device_registry/list`.
- Open step: the connector's owner applies that one rule (or tells the seat the exact stored object so the proposal can match it). Nothing wider.
- Undo: `git revert` of this documentation commit.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: refused, HTTP 403 "not allowed on connector homeassistant" (this run, 2026-12-01)
Post-deploy check: pending, the rule is not applied
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of this commit
Status: ready for merge, not complete
```

## Task 2850 rework after the live acceptance failed

- Read again: `WS /config/device_registry/list` on `homeassistant` is refused (HTTP 403, 11 rules, none for it). The rule is still not applied.
- `gap_propose` `set_connector` with id, base_url and the 11 rules plus the new one was refused again: "only connector homeassistant's allow rules change, nothing else of it". The seat cannot match the stored object (query lists, description), so it cannot file the change.
- Open step, for the connector's owner: add `WS /config/device_registry/list` (read-only, nothing wider). The old `GET /api/config/device_registry/list` stays refused; HA has no such REST path.
- Undo: `git revert` of this documentation commit.

```
Live items: WS /config/device_registry/list on the homeassistant connector answers instead of being refused
Expected: the call returns the device registry list (a successful result)
Read 1: refused, HTTP 403 "not allowed on connector homeassistant" (this run, 2026-12-01)
Post-deploy check: pending, the rule is not applied
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of this commit
Status: ready for merge, not complete
```

## Task 2850, third rework: routes tried

- `need` `connector.admin`: refused, a capability ask is never nested deeper than 2 (2850 <- 2845 <- 1920 <- 1183 <- 1148; first asker task 824).
- `subtask_request` to squad fleet: refused, task 2850 has no parent task.
- `gap_propose` `set_connector` (id, base_url, description, 11 rules plus the new one, with query lists): refused, "only connector homeassistant's allow rules change, nothing else of it". The stored object can't be read from the seat, so a matching copy can't be sent.
- Open step, for the steward: apply the single rule `WS /config/device_registry/list` to connector `homeassistant`. Nothing wider.
- Undo: `git revert` of this documentation commit.
