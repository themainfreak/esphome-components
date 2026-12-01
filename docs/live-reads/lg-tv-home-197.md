# LG TV read attempt for task 1920 (home#197): partial, device.read not yet available

Read through the `homeassistant` connector (GET and read-only WS list only). No command was sent to the TV.
Device identifiers (IP, MAC) are not repeated here; home#197 names the TV and its address.

## Candidate entity for home#197 (tie by name only)

- `media_player.lg_webos_tv_oled65c1pvb` (platform webostv) is the only webostv media player read from HA. Its entity id
  suggests an LG OLED65C1 model; that is an inference from the name, not a read of the device.
- No claim is made here from the `home` repo. An earlier version of this note quoted the `home` repo's
  `entities.yaml` without a ref or read time; that quote is dropped because this seat cannot read the `home` repo to
  give a named commit. The `home` device inventory (reserved IP, MAC) was also not read, so whether it names this TV is
  unknown. The tie between this entity and the TV in home#197 is unproven.
- Read 2026-12-01 07:00 UTC (GET /api/states): state `unavailable`, last changed 2026-11-30T18:41:51Z. The device is
  not answering, so this entity gives no version. `unavailable` is a failed read (LIVE_CHECKS.md step 9), not a pass.

The tie between this entity and the TV at the home#197 address is by name only. It is not confirmed by a registry or
IP read.

## Read but not tied to home#197 (do not use as that TV's values)

Read 2026-12-01 07:00 UTC (GET /api/states). No decided fact or read links these to home#197.

| Entity | State | Last changed (UTC) |
|---|---|---|
| `media_player.living_room_tv` (universal) | `off` | 2026-11-27T15:27:42Z |
| `sensor.lg_tv_server_version` (MQTT) | `0.73.2` (bridge version, not webOS) | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_tcon_firmware` (MQTT) | `N/A` | 2026-11-27T15:27:41Z |

## device.read is not yet available

The webOS version, firmware version and the entity-to-device tie need a read-only device registry list:
connector.read on `connector:homeassistant`, `WS /config/device_registry/list`. That is **need 1232** (gap 530); nobody
holds it yet and widening the connector is its own approval. Until it is granted, device.read on home#197 is **not**
available to task 1920's run. Once granted, task 1920's run reads that list and finds the webostv device's
`model` and `sw_version`. The registry gives connections (MAC), not IP. So, if the `home` inventory (a read the run must make
and quote at a named `home` commit) names the TV's reserved IP and MAC, the run matches that MAC to the webostv
device's connections before trusting those values; if the inventory does not name the TV, the tie stays unproven and
the run says so. Until then squad homeassistant can read it for them on request.

## Completion record

```
Live items: model, webOS version and firmware version of the LG TV in home#197
Expected: webostv device (entity media_player.lg_webos_tv_oled65c1pvb): device model "OLED65C1" (inferred, to be confirmed by the registry), sw_version a non-empty webOS firmware string; tied to the home#197 address only if the MAC matches
Read 1: GET /api/states/media_player.lg_webos_tv_oled65c1pvb at 2026-12-01 07:00 UTC -> state "unavailable" (matches: no, failed read); no version was readable
Post-deploy check: device of media_player.lg_webos_tv_oled65c1pvb, model "OLED65C1" and sw_version non-empty (read by WS /config/device_registry/list) -> pending (need 1232, connector.read, not granted)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
