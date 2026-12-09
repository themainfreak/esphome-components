# Frigate read-only network path (task 1865, for task 511)

Task 511 needs `network` on Frigate (namespace `frigate`, repo `home`): GET `/api/stats` and GET `/api/review`, GET only, no other method or path.

## What was and was not done

- This repo (esphome-components) holds firmware only. Frigate is deployed by the `home` repo through Argo, so no file here can open a path to it.
- The squad holds the claim `network on frigate (namespace frigate, read-only GET /api/stats and GET /api/review)`. That is a claim, not a connector: the connectors listed in this seat's brief are `homeassistant`, `github-api-respeaker`, `github-raw-respeaker` and `huggingface-public`, and none of them lists a Frigate rule.
- Not tested: the squad's memory 175 says the `kubernetes` (fleet-reader) connector can read a namespaced service through `/api/v1/namespaces/<ns>/services/<svc>:<port>/proxy/...`. The brief of this run does not list that connector, and this run's tool set has no `connector_call`, `need` or `subtask_request` tool (only file and shell tools). So no read was attempted and no request was filed from this run. An earlier version of this record said "none reaches Frigate"; that was an untested claim and is withdrawn.
- No connector rule, no read output and no request id exist yet.

## Route to follow (by a run that has the tools)

1. First read, and quote with its read time, either result:
   `connector_call kubernetes GET /api/v1/namespaces/frigate/services/frigate:5000/proxy/api/stats`
   and the same for `/api/review`. The exact service name is to be confirmed from `GET /api/v1/namespaces/frigate/services`. A 200 means the path exists: hand the two outputs to task 511.
2. If refused, file one `subtask_request` to squad fleet (owner of fleetd connector config) for a read-only connector `frigate`: base URL the Frigate service in namespace `frigate`, port 5000, exactly two rules `GET /api/stats` and `GET /api/review`, with the `/api/review` query parameters task 511 names (to be supplied by task 511; none are assumed here). Record the request id here.

## Completion record

```
Live items: Frigate GET /api/stats and GET /api/review are readable for task 511
Expected: both reads return HTTP 200 with JSON; any other path or method is refused
Read 1: not run from this seat, no connector_call tool in this run and no Frigate rule in the listed connectors; reason and route above
Post-deploy check: pending, belongs to the Frigate connector rule or kubernetes proxy path once granted; read connector_call GET /api/stats and GET /api/review, expect 200
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit; it worked when docs/live-reads/frigate-network-read-task-1865.md is absent from the reverted tree
Status: ready for merge, not complete
```
