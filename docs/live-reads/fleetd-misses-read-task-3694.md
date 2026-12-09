# fleetd misses read (task 3694, for task 2500)

Task 2500 needs `connector.read` on `connector:fleetd:GET /misses?class=live_failed&squad=homeassistant`. It has none.

## The one change asked for

One allow-rule change of connector `fleetd`, proposed with `gap_propose` as a `set_connector` change:

- Unverified: no fleetd rule text or refusal was read, so whether `GET /misses/*` also matches `GET /misses?class=...&squad=...` is a guess. The `homeassistant` connector lists query keys per rule, so a rule for `GET /misses` with query `class`, `squad` is the safe companion.
- Add the rule `GET /misses/*` (the read-only `/misses` resource class). Later paths of the class join this one request; none gets its own change.
- The call task 2500 needs is `GET /misses` with the query `class` and `squad`. The rule list must also allow `GET /misses` with those two query keys, or the `/misses/*` rule alone will not match it.
- Nothing wider: no write method, no other fleetd path.

## What this run did and did not do

- Run history. Run 1 had file tools only (no `gap_propose`, `need` or `connector_call`). Run 2 had both tools and called them; the keeper's answer to each, verbatim: `the keeper refused tool-call gap_propose {...} (HTTP 503): too many run connections from this address` and `the keeper refused tool-call need {"capability": "connector.admin", "target": "connector:fleetd", ...} (HTTP 503): too many run connections from this address`. Run 3 (this one) found neither tool in its tool list, so it filed nothing. No request id exists from any run.
- Nothing was granted. The allow rules are fleet config (fleetd connector config), not part of this repo. The change needs the fleet's approval.
- Payload filed in run 2 (refused, so not applied): `set_connector`, id `fleetd`, allow `GET /misses` with query `class`, `squad`, and `GET /misses/*`. A run that holds `gap_propose` or `need` must file it again (the 503 is a connection limit, not a policy answer) and quote the id here.
- Next step for a holder of `gap_propose`: file one `set_connector` change for `fleetd` with the rule(s) above, then tell task 2500's run.
- Earlier record 755 shows a payload with `description` or query lists was refused with "only connector ... allow rules change, nothing else of it"; so build the payload from the stored connector with only `allow` changed (query keys may need to be refused-tested). Also earlier records show `set_connector` is refused unless it carries `id` and `base_url` and changes only `allow` (see `device-registry-read-miss-755.md`). The stored `fleetd` object is not readable from this seat.

## Completion record

```
Live items: connector_call fleetd GET /misses?class=live_failed&squad=homeassistant answers instead of being refused
Expected: the call returns the misses list (a successful result)
Read 1: not run, no connector_call tool and no routed request id: run 2 gap_propose and need refused by the keeper HTTP 503 "too many run connections from this address", run 3 had neither tool (matches: no)
Post-deploy check: pending, the rule is not applied; read connector_call fleetd GET /misses?class=live_failed&squad=homeassistant and expect a 200 with a list
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
