# LG TV (home#197): dated read-only snapshot

Dated snapshot, no operational authority: it is not checked and may be stale. Decided device facts (room,
IP, model) live in the private `home` repo; this file holds no IP address. The point-in-time record is in the
PR body; this file keeps only what a reader needs to understand it. No command was sent to the TV.

## Reads (connector `homeassistant`, GET, read-only; read at 2026-12-01 (UTC), see the PR body for the raw bodies)

| Path | state | last_changed | Result |
|---|---|---|---|
| `/api/states/media_player.lg_webos_tv_oled65c1pvb` | `unavailable` | 2026-11-30T18:41:51.660040+00:00 | failed read |
| `/api/states/media_player.living_room_tv` | `off` | 2026-11-27T15:27:42.094028+00:00 | read ok |
| `/api/states/binary_sensor.lg_tv_power` | `off` | 2026-11-27T15:27:41.321987+00:00 | read ok |
| `/api/states/sensor.lg_tv_server_version` | `0.73.2` | 2026-11-27T15:27:41.321278+00:00 | not the webOS version |
| `/api/states/sensor.lg_tv_tcon_firmware` | `N/A` | 2026-11-27T15:27:41.321553+00:00 | failed read |

`WS /config/entity_registry/list` (read-only) shows two TV device groups: the `webostv` entity
`media_player.lg_webos_tv_oled65c1pvb` (device_id `d2bf25dc...`, its own device) and an MQTT "LG TV" device
(unique ids `lg_tv_living_*`, `sensor.lg_tv_*`, `binary_sensor.lg_tv_power`). The MQTT sensors, `lg_tv_power`
and `living_room_tv` changed within one second on 2026-11-27 (15:27:41 to 15:27:42), which shows they follow the
same power-off moment; it is a timing observation, not a proven cause. The Kodi-box reading in LIVE_CHECKS.md
has the same `last_changed` as `living_room_tv`; both raw bodies are in the PR body.

## Not delivered (stated plainly)

- **Model:** `OLED65C1PVB` is taken from the entity name only. No read binds that entity to the TV at the
  home#197 IP; no read of the `home` repo's decided record was possible here (no access to that repo).
- **webOS version and firmware version:** failed reads. They need the TV's own device-registry entry
  (`sw_version`); the connector allows no such read. Request filed as a `connector.read` need
  (single device `d2bf25dceff2f63a6ea4f3e1daf70773`, not the whole `config/device_registry/list`).

## Completion record

- Live items: model, webOS version, firmware version of the TV of home#197
- Expected: `media_player.lg_webos_tv_oled65c1pvb` device `sw_version` = a webOS/firmware string; model `OLED65C1PVB` bound to the home#197 IP
- Read 1: `GET /api/states/media_player.lg_webos_tv_oled65c1pvb` at 2026-12-01 UTC -> state `unavailable` (matches: no)
- Post-deploy check: none (docs only, no deploy)
- Synced and healthy: n/a (no deploy)
- Undos: `git revert` of this commit (no Argo sync: docs only)
- Status: ready for merge, not complete
