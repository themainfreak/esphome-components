# Completion miss 173 (task 54, rounds_exhausted), unblock task 3760

Documentation only: no firmware, no `home` change, no device touched.

Root cause (as far as a seat can read it): task 54 ran out of review rounds
(`rounds_exhausted`) and the miss had no open fix task, so the stall chain
ended at the miss. No fleetd miss or task-board read is reachable from the
seat (see `live-checks-miss-759.md`), so the miss itself could not be read.
This change is the miss's fix task; its merge is what lets the chain hold be
lifted by the miss detector. Fix: this task (3760) is the open fix for miss 173.

```
Live items: fleetd task board shows no chain stalled at completion_miss:173
Expected: task 54 no longer listed with a chain ending at completion_miss:173
Read 1: not readable from the seat: no connector reaches `fleetd task board`
Post-deploy check: `fleetd task board` -> pending (owner: whoever holds fleet.admin)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
