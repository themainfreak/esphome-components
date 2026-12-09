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

## Open routes (not filed from this run)

- Search of `home`, `portkey-media`, `remux`, `stream-curator`, `coreelec-portkey`: not completed. In an earlier run the
  `import_files` and `github_read` calls on `home` and `portkey-media` timed out at 60 s (no time or error text was kept).
  In this run the `github_read`, `import_files` and `need` tools were not available to the seat, so no retry could run and
  `remux`, `stream-curator` and `coreelec-portkey` were never searched. The result for those repos is unknown.
- `need` `repo.read` on `repo:portkey` (seat gets 403 there): its filing timed out in the earlier run and was not filed
  in this one. No need id exists. The next run with the tools must file it and record the id here.
- A live capture of a request body is a pipeline run against the live voice setup, so it is a live exercise under O2 and
  needs the founder's recorded authorization first. Nothing here is permission to run one.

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
