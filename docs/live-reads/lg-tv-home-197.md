# LG TV (home#197): dated read-only snapshot

Dated snapshot, no operational authority: not checked, may be stale. Decided device facts live in the private
`home` repo; this file holds no IP address. No command was sent to the TV.

## Binding to home#197 (decided facts, read with `github_read` on repo `home`)

- `home` issue #197 names the living-room LG TV (the one at the IP in the task title) and asks for its model,
  webOS and firmware.
- `home:apps/homeassistant/files/entity-registry/entities.yaml` (blob sha `e9cf92a59a62`) has the only `webostv`
  entry: comment "LG OLED65C1 (webOS)", `unique_id: 284d366b-a3d0-f707-8f5f-10f3780ac502`,
  `entity_id: media_player.lg_webos_tv_oled65c1pvb`.
- The HA entity registry (`WS /config/entity_registry/list`) holds the same `unique_id` for that entity.
  So the model `OLED65C1` (entity name `OLED65C1PVB`) is attributed to the `webostv` TV decided in `home`.
  The decided files give no IP; the IP-to-entity link is by this identity only, not by a read of the IP.

## Reads (connector `homeassistant`, GET, read-only; read 2026-12-01T05:11Z, UTC)

1. `GET /api/states/media_player.lg_webos_tv_oled65c1pvb` at 2026-12-01T05:11Z -> status 200,
   `"state": "unavailable"`, `"last_changed": "2026-11-30T18:41:51.660040+00:00"`,
   `"friendly_name": "LG webOS TV OLED65C1PVB"` (matches: no, failed read: `unavailable`).
2. `GET /api/states/binary_sensor.lg_tv_power` at 2026-12-01T05:11Z -> status 200, `"state": "off"`,
   `"last_changed": "2026-11-27T15:27:41.321987+00:00"` (read ok).

Earlier reads (`media_player.living_room_tv` `off`, `sensor.lg_tv_server_version` `0.73.2`,
`sensor.lg_tv_tcon_firmware` `N/A`) were made without a recorded exact time and are not used here as evidence.
The server version is not the webOS version; `N/A` is a failed read.
Correlation only: the MQTT "LG TV" sensors and `living_room_tv` changed within about one second on 2026-11-27.

## Not delivered

- **webOS version and firmware version:** failed reads, pending. Filed as `connector.read` need 1222, target
  `connector:homeassistant WS config/device_registry/list (entry for device_id d2bf25dceff2f63a6ea4f3e1daf70773, the LG webOS TV)`
  (that single device's `sw_version`, model, manufacturer). Nobody holds it yet.
- **Model read from the TV itself:** not delivered; the model is from the entity name and the decided file.

## Completion record

- Live items: model, webOS version, firmware version of the TV of home#197
- Expected: `media_player.lg_webos_tv_oled65c1pvb` device `sw_version` is a webOS/firmware string
- Read 1: `GET /api/states/media_player.lg_webos_tv_oled65c1pvb` at 2026-12-01T05:11Z -> `"state": "unavailable"` (matches: no)
- Model from the TV itself: failed / not delivered. webOS and firmware: failed / pending need 1222.
- Post-deploy check: none (docs only, no deploy)
- Synced and healthy: n/a (no deploy)
- Undos: `git revert` of this commit (no Argo sync: docs only)
- Status: ready for merge, not complete
