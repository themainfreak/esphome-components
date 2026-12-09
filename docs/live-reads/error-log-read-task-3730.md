# Error log read (task 3730, completion miss 130)

A live check asked for `GET /api/error_log` on the `homeassistant` connector. The connector refuses it: no allow rule matches.

## What is needed

- One read-only allow rule on connector `homeassistant`, covering the class `GET /api/error_log`: the rules `GET /api/error_log` and `GET /api/error_log/*`, in one `set_connector` change proposed with `gap_propose`. Not one change per path. Later paths of the class join the same request.
- Nothing wider: no other method, no other path, no write.
- The connector's allow rules are fleet config (fleetd), not part of this repo. A change here cannot apply them.

## What this run did

- This seat had no `connector_call` tool and no `gap_propose` tool in this run, so it neither read the path nor proposed the change. Nothing was changed on a live system.
- It recorded the request here. Whoever holds `gap_propose` should send one `set_connector` change for connector `homeassistant`, keeping the 11 existing rules and adding only the two above. The earlier record (`device-registry-read-miss-755.md`) shows that a payload with extra keys (`description`, query lists) was refused with "only connector homeassistant's allow rules change, nothing else of it".
- The log text can hold private household details. It is for read-only checks; do not copy it into public text.

## Completion record

```
Live items: GET /api/error_log on the homeassistant connector from squad fleet is answered, not refused
Expected: the call returns HTTP 200 with the log text (it is not refused with "matches none of its allow rules")
Read 1: not run, this run had no connector_call tool; need filed: connector:homeassistant:GET /api/error_log (matches: no)
Post-deploy check: pending, the rule is not applied; read connector_call homeassistant GET /api/error_log after the connector change lands
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Undos: removing the two rules from the connector with a set_connector change
Status: ready for merge, not complete
```
