# Frigate read-only network path (task 1865, for task 511)

Task 511 needs `network` on Frigate (namespace `frigate`, repo `home`): GET `/api/stats` and GET `/api/review`, GET only, no other method or path.

## What this seat found

- This repo (esphome-components) holds firmware only. Frigate is deployed by the `home` repo through Argo. Nothing here can open a network path to it.
- The connectors listed for this seat are `homeassistant`, `github-api-respeaker`, `github-raw-respeaker` and `huggingface-public`. None reaches Frigate. The `homeassistant` connector allows only the Home Assistant API, so it cannot carry `/api/stats` or `/api/review`.
- The seat has no network of its own and no tool to add a connector rule. A connector rule is fleet config (fleetd), owned by the fleet squad.
- No live read was run, so there is no quoted output.

## What is needed (nothing wider)

One read-only connector, for example `frigate`, with base URL the Frigate service in namespace `frigate`, and exactly two allow rules: `GET /api/stats` and `GET /api/review` (the review query parameters the asking task needs may be listed). No other method or path.

## Completion record

```
Live items: connector_call on a Frigate connector answers GET /api/stats and GET /api/review
Expected: both calls return HTTP 200 with JSON; any other path or method is refused
Read 1: not run, no Frigate connector exists on this seat (connectors: homeassistant, github-api-respeaker, github-raw-respeaker, huggingface-public)
Post-deploy check: pending, connector_call frigate GET /api/stats and GET /api/review must return 200
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
