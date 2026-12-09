# Frigate read-only network path (task 1865, for task 511)

Task 511 needs `network` on Frigate (namespace `frigate`, repo `home`): GET `/api/stats` and GET `/api/review`, GET only, no other method or path.

## Reads (2026-12-09, about 03:00 UTC, exact second not recorded; connector `kubernetes`, this seat)

- `GET /api/v1/namespaces/frigate/services` -> 200. One service, `frigate`, ports `http` 8971, `internal` 5000, `rtsp` 8554. So the Frigate API is `frigate:5000`.
- `GET /api/v1/namespaces/frigate/services/frigate:5000/proxy/api/stats` -> refused, HTTP 403: "is not allowed on connector kubernetes: only GET /version, GET /api/v1/namespaces, ... GET /api/v1/namespaces/monitoring-system/services/alertmanager-operated:9093/proxy/api/v2/alerts, ... GET /api/v1/namespaces/voice-router/services/voice-router:8080/proxy/state, ... GET /api/v1/namespaces/zot/services/zot:5000/proxy/v2/stream-curator/tags/list". No Frigate rule is in the list.
- `GET /api/v1/namespaces/frigate/services/frigate:5000/proxy/api/review` -> refused, HTTP 403, same list.
- The squad's held claim `network on frigate (read-only GET /api/stats and GET /api/review)` is a claim, not a connector rule. The other connectors this seat can call (`homeassistant`, `github-api-respeaker`, `github-raw-respeaker`, `huggingface-public`) do not reach Frigate.

An earlier version of this record said no tool was available to file requests. That was wrong: the seat has `need`, `subtask_request` and `gap_propose`.

## Requests filed (2026-12-09)

- `subtask_request` to squad fleet: refused, "task 1865 has no parent task: its main chooses a lead squad first".
- `gap_propose` `set_connector` for `kubernetes`: refused, "missing field `base_url`"; the stored connector object cannot be read from the seat, so a full copy cannot be built.
- `need` `connector.admin` on `connector:kubernetes`: accepted. Need 2090, gap 725, task 3729, held by squad portkey-cluster, state "routed". It joined need 2055 on the same object. Asked for exactly two rules: `GET /api/v1/namespaces/frigate/services/frigate:5000/proxy/api/stats` and `GET .../proxy/api/review`, nothing else.
- The `/api/review` query parameters must come from task 511; none are assumed.

## What happens next

When need 2090 is done, re-run the two reads above, quote their output with read times, hand them to task 511, and set Status to complete. Until then the live item is pending on need 2090.

## Completion record

```
Live items: kubernetes connector answers GET .../frigate:5000/proxy/api/stats and GET .../frigate:5000/proxy/api/review for task 511
Expected: both return HTTP 200 with JSON; any other Frigate path or method is refused
Read 1: connector_call kubernetes GET /api/v1/namespaces/frigate/services/frigate:5000/proxy/api/stats at 2026-12-09 about 03:00 UTC -> refused, HTTP 403 not allowed on connector kubernetes (matches: no); the same for /proxy/api/review (matches: no)
Post-deploy check: pending on need 2090 (gap 725, task 3729, squad portkey-cluster, routed): re-read both paths, expect 200 JSON
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit; it worked when docs/live-reads/frigate-network-read-task-1865.md is absent from the reverted tree
Status: ready for merge, not complete
```
