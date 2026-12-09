# Assist and Hermes replay inputs for task 1657 (task 3795)

Documentation only: no firmware, no `home` change, no device touched.

## What was asked

The asking run (task 1657) needs `device.read` on the HA Assist request body (`ha_req.json`), the Hermes request body
and `CASES.tsv`, to run a replay.

## What this seat found

- None of the three files is in `esphome-components` (searched at a184cd3). A search of `home` and `portkey-media` was attempted in a later run (`import_files`, `github_read`); every call timed out after 60 s, so the result for those repos is unknown, not negative.
- They are replay inputs, not Home Assistant state. The `homeassistant` connector allows only `GET /api/config`,
  `/api/services`, `/api/states*`, `/api/history/period*`, `/api/logbook*` and `WS /backup/info`,
  `/config/entity_registry/list`, `/homeassistant/expose_entity/list`. No allowed read returns a request body or a case table.
- Capturing a body means sending a request to the live voice pipeline. Assist can control devices, so this is
  refused as a test (home device rules). Writing the files by hand would invent content.

## How the asking run can go on

1. Read the files where the replay owner keeps them (`CASES.tsv` and the request templates are not located; no source repo or commit is known; this seat gets 403 on `portkey`).
2. For HA state during the replay, name the exact read-only reads needed (state, history, logbook, entity or
   expose list); this seat can run them through the connector.
3. A live capture is not the founder's call for read-only questions; the blocker is that the connector's allow list has no call that returns a request body. Device-control utterances stay forbidden.

## Record

```
Live items: ha_req.json, Hermes request body, CASES.tsv
Expected: the three files available to task 1657
Read 1: no read in the connector's allow list returns a request body or a case table (read from the allow list in the task brief; no refusal was fetched, so none is quoted)
Post-deploy check: n/a, documentation only
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
