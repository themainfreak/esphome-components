# LG TV (home#197): dated read-only snapshot

**Snapshot, no operational authority.** Observed state is read live and never stored here as a fact
(decided device facts, including the IP 192.168.0.85, live in the private `home` repo; this file only points
there). Nothing in this file is checked. No command was sent to the TV.

## Reads (`homeassistant` connector, GET only, read 2026-12-01 UTC, re-read for this revision)

1. `GET /api/states/media_player.lg_webos_tv_oled65c1pvb` -> 200, `state` `unavailable`, `last_changed`
   `2026-11-30T18:41:51.660040+00:00`, `friendly_name` "LG webOS TV OLED65C1PVB".
   **Failed read** (`unavailable`): no state, no firmware.
2. `GET /api/states/media_player.living_room_tv` -> 200, `state` `off`, `last_changed`
   `2026-11-27T15:27:42.094028+00:00`, `friendly_name` "Living room TV".
   The same `last_changed` as the Kodi box reading in LIVE_CHECKS.md: both come from the same HA event
   (a shared power state); the raw response above is quoted so this is checkable.

## What is and is not shown

- Model `OLED65C1PVB` is **taken from the entity name** only. Nothing read here binds that entity to
  192.168.0.85. Bind it with the `home` repo's decided record for home#197 before attributing the model.
- webOS version and firmware version: **not delivered** (failed read). The connector allows no device
  registry read. The need is to be filed as `connector.read` (the TV's single device-registry entry, not the
  full `config/device_registry/list`) or as a `media-kodi-box` subtask by the run that owns home#197.
- `sensor.lg_tv_server_version` (`0.73.2`) and `sensor.lg_tv_tcon_firmware` (`N/A`) are not the webOS or
  firmware version and are not used.

## Completion record

- Live items: model, webOS version, firmware version of the TV at 192.168.0.85 (home#197)
- Expected: entity bound to the IP; webOS and firmware values read from the device registry
- Read 1: items above, quoted; the webOS and firmware reads failed or are pending
- Post-deploy check: none (docs only, no deploy)
- Synced and healthy: n/a (no deploy)
- Undos: `git revert` of this commit
- Status: ready for merge, not complete
