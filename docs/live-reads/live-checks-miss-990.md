# Live-checks record for task 3752 (miss 990)

Miss 990 (task 234, `home` PR 189): the review ran out of rounds and the change was called complete before
its live item was read ("?"). The rule in `LIVE_CHECKS.md` already covers this; this note records what a seat
does so it does not repeat:

1. Before the first review request, write `Expected:` (entity and value) and run every read that can run now.
2. A read the seat cannot reach is written without `->`, with its reason and the `need` filed in the first run.
3. Run `python3 script/check_completion_record.py <file>`; stop on a non-zero exit.
4. Status stays "ready for merge, not complete" until a post-deploy read is quoted with its read time.

Documentation only: no firmware, no `home` change, no device touched.

```
Live items: no new live_failed miss for squad homeassistant
Expected: no new live_failed miss for squad homeassistant after this closes
Read 1: no read can run from the seat: the item is the fleetd misses count (`misses --class live_failed`), which no connector reaches (the connector_call tool was not available in this run either); need: connector:fleetd GET /misses?class=live_failed&squad=homeassistant
Post-deploy check: no new live_failed miss for squad homeassistant -> pending (owner: whoever holds the fleetd misses read, after the merge)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
