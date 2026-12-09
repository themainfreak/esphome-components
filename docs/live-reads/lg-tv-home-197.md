# LG TV read attempt for task 1920 (home#197): partial, registry read not yet granted

Read through the `homeassistant` connector (GET and read-only WS list only). No command was sent to the TV.
Device identifiers (IP, MAC) are not repeated here; home#197 names the TV and its address.

## Candidate entity for home#197 (tie by name only)

- The only webostv media player read from HA is the candidate for home#197 (its entity id is not printed here; it
  carries the room and model). That it is the TV home#197 names is **unproven**: it is matched by name only, and the
  `home` repo's entities.yaml has not been read. Its model is not read from the device, so none is claimed.
- The `home` device inventory (reserved IP, MAC) was not read. Whether it names this TV is unknown, so the
  tie to the home#197 address is unproven. Quoting entities.yaml at a named commit with its read time is pending: it needs `repo.read` on
  `repo:home`, which this seat does not have. Until then the provenance stays unproven.
- Read 1: GET /api/states/(the webostv media player) at 2026-12-01T08:13:46Z (wall clock of task 2888's run right after the
  connector call; the connector answer has no time; last_changed 2026-11-30T18:41:51Z): state `unavailable`. The device is not answering, so there is no version.
  `unavailable` is a failed read (LIVE_CHECKS.md step 9), not a pass.

## Read but not tied to home#197 (do not use as that TV's values)

Read through GET /api/states by an earlier run on 2026-12-01; no read time was recorded for this table and it was not
  re-read, so it is context only. No decided fact or read links these to home#197.

| Entity | State | Last changed (UTC) |
|---|---|---|
| `media_player.<room>_tv` (universal; name withheld, it carries the room) | `off` | 2026-11-27T15:27:42Z |
| `sensor.lg_tv_server_version` (MQTT) | `0.73.2` (bridge version, not webOS) | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_tcon_firmware` (MQTT) | `N/A` | 2026-11-27T15:27:41Z |

## Registry read is not yet granted

The webOS version, firmware version and the entity-to-device tie need a read-only device registry list:
connector.read on `connector:homeassistant`, `WS /config/device_registry/list`. That is **need 1232** (gap 530); nobody
holds it yet. The squad holds device.read on home#197, so the blockers are this connector rule and the TV not
answering (state `unavailable`).

Once granted, the run reads that list and finds the webostv device's `model` and `sw_version`. Tie plan:

1. Read the `home` inventory at a named commit (needs `repo.read` on `repo:home`). Only if it names this TV's reserved
   IP and MAC, compare that MAC with the webostv device's MAC connection. A match ties the device to home#197.
2. If the inventory does not name the TV, or the registry device has no MAC connection (only serial or uuid), the tie
   stays unproven: the run says so and quotes the other connection values it did read.

## Completion record

```
Live items: model, webOS version and firmware version of the LG TV in home#197
Expected: webostv device (media_player named in home#197): model = a non-empty string (the exact value is read from the registry, none is assumed), sw_version = a non-empty webOS firmware string; MAC connection equal to the home inventory MAC for the tie
Read 1: GET /api/states/(the webostv media player) at 2026-12-01T08:13:46Z (last_changed 2026-11-30T18:41:51Z) -> state "unavailable" (matches: no, failed read); no version was readable
Post-deploy check: (device of the webostv media player, model non-empty), (same device, sw_version non-empty), (same device, MAC connection = inventory MAC; only if the inventory names the TV and the device has a MAC connection, else the tie stays unproven), read by WS /config/device_registry/list -> pending (need 1232, connector.read, not granted)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
