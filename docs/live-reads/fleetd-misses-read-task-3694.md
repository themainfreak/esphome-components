# fleetd misses read (task 3694, for task 2500)

Task 2500 needs a read of `GET /misses?class=live_failed&squad=homeassistant` through connector `fleetd`.
The seat has no `connector_call` on `fleetd`, so the read cannot run. Documentation only: no firmware, no
`home` change, no device touched.

## The one change asked for

One allow-rule change of connector `fleetd` (a `set_connector` change that changes only `allow`; the connector
config is fleet-owned and is not in this repo):

- `GET /misses` with the query keys `class` and `squad` (the call task 2500 needs).
- `GET /misses/*` (the read-only `/misses` resource).
- Nothing wider: no write method, no other fleetd path.

Not verified: no fleetd rule text was read, so whether `GET /misses/*` alone would match the query form is
unknown. That is why `GET /misses` with its query keys is listed as its own rule.

## Status

Nothing is filed and nothing is granted: this seat could not file the change (an earlier attempt was refused
by the keeper with HTTP 503, "too many run connections"). The holder of the fleet connector config must file
it, then tell task 2500's run. No request id exists yet.

## Completion record

```
Live items: connector_call fleetd GET /misses?class=live_failed&squad=homeassistant answers instead of being refused
Expected: the call returns the misses list (a successful result)
Read 1: not run, no connector_call on fleetd from this seat and no request id yet (read time: none) (matches: no)
Post-deploy check: pending, the rule is not applied; read connector_call fleetd GET /misses?class=live_failed&squad=homeassistant and expect a 200 with a list
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
