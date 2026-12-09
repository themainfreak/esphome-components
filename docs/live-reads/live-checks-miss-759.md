# Live-checks record for task 2858 (miss 759)

Documentation only: no firmware, no `home` change, no device touched.

```
Live items: no new live_failed miss for squad homeassistant
Expected: no new live_failed miss for squad homeassistant after this closes
Read 1: no read can run from the seat: the item is the fleetd misses count (`misses --class live_failed`), which no connector reaches; need filed: connector:fleetd GET /misses?class=live_failed&squad=homeassistant
Post-deploy check: no new live_failed miss for squad homeassistant -> pending (owner: whoever holds the fleetd misses read, after the merge)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
