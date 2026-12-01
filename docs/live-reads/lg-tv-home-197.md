# LG TV read attempt for task 1920 (home#197): partial, device.read not yet available

Read through the `homeassistant` connector (GET and read-only WS list only). No command was sent to the TV.
Device identifiers (IP, MAC) are not repeated here; home#197 names the TV and its address.

## Candidate entity for home#197 (tie by name only)

- The only webostv media player read from HA is the one home#197's decided fact names (its entity id is not printed
  here; it carries the room and model). Its model is not read from the device, so none is claimed.
- The `home` device inventory (reserved IP, MAC) was not read. Whether it names this TV is unknown, so the
  tie to the home#197 address is unproven. Task 2888's PR asks for `repo.read` on `repo:home` so a later run can quote
  entities.yaml at a named commit with its read time.
- Read 1: GET /api/states/<webostv media player> at 2026-12-01 (connector call by this run, response carries no
  time; last_changed 2026-11-30T18:41:51Z): state `unavailable`. The device is not answering, so there is no version.
  `unavailable` is a failed read (LIVE_CHECKS.md step 9), not a pass.

## Read but not tied to home#197 (do not use as that TV's values)

Read through GET /api/states on 2026-12-01 (the connector answer has no time of its own). No decided fact or read links these to home#197.

| Entity | State | Last changed (UTC) |
|---|---|---|
| `media_player.living_room_tv` (universal) | `off` | 2026-11-27T15:27:42Z |
| `sensor.lg_tv_server_version` (MQTT) | `0.73.2` (bridge version, not webOS) | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_tcon_firmware` (MQTT) | `N/A` | 2026-11-27T15:27:41Z |

## device.read is not yet available

The webOS version, firmware version and the entity-to-device tie need a read-only device registry list:
connector.read on `connector:homeassistant`, `WS /config/device_registry/list`. That is **need 1232** (gap 530); nobody
holds it yet. Until it is granted, device.read on home#197 is **not** available to task 1920's run.

Once granted, the run reads that list and finds the webostv device's `model` and `sw_version`. Tie plan:

1. Read the `home` inventory at a named commit (needs `repo.read` on `repo:home`). Only if it names this TV's reserved
   IP and MAC, compare that MAC with the webostv device's MAC connection. A match ties the device to home#197.
2. If the inventory does not name the TV, or the registry device has no MAC connection (only serial or uuid), the tie
   stays unproven: the run says so and quotes the other connection values it did read.

## Completion record

```
Live items: model, webOS version and firmware version of the LG TV in home#197
Expected: webostv device (media_player named in home#197): model = a non-empty string (the exact value is read from the registry, none is assumed), sw_version = a non-empty webOS firmware string; MAC connection equal to the home inventory MAC for the tie
Read 1: GET /api/states/<webostv media player> on 2026-12-01 (last_changed 2026-11-30T18:41:51Z) -> state "unavailable" (matches: no, failed read); no version was readable
Post-deploy check: (device of the webostv media player, model non-empty), (same device, sw_version non-empty), (same device, MAC connection = inventory MAC), read by WS /config/device_registry/list -> pending (need 1232, connector.read, not granted)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
