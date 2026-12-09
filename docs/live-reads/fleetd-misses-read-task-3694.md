# fleetd misses read: the capability behind misses 1054 and 1056

Misses 1054 (`esphome-components:pr49:review`, task 2769) and 1056 (`esphome-components:pr93:review`,
task 3694) share one cause: the live acceptance item is a read of the fleetd misses list
(`GET /misses?class=live_failed&squad=homeassistant`), and no connector the seat holds reaches it. The review
cannot pass until that read can run. This is a capability gap, not a code defect.
This file is the single record for it; `live-checks-miss-1005.md` is the same gap seen from task 3790.
Documentation only: no firmware, no `home` change, no device touched.

## The capability needed

Capability `connector.call`, target `connector:fleetd`: one allow-rule change of the connector (fleet-owned, not in
this repo), changing only `allow`:

- `GET /misses` with the query keys `class` and `squad`.
- `GET /misses/*` (read-only).
- Nothing wider: no write method, no other path.

Filed with the `need` tool in this run (capability `connector.call`, target `connector:fleetd`); fleetd answers
with the request state in the session inbox. Until it is applied, the state is: requested, not granted.

## Completion record

```
Live items: connector_call fleetd GET /misses?class=live_failed&squad=homeassistant answers instead of being refused
Expected: the call returns the misses list (a successful result)
Read 1: not run, no connector_call on fleetd from this seat; need filed: connector.call:connector:fleetd, state requested (read time: none) (matches: no)
Post-deploy check: pending, the rule is not applied; read connector_call fleetd GET /misses?class=live_failed&squad=homeassistant and expect a 200 with a list
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
