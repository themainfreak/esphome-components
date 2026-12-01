# LG TV (192.168.0.85, home#197): read-only device read

Read through the `homeassistant` connector (GET and read-only WS list only), 2026-12-01 about 07:00 UTC (11:00 +04). No command was sent to the TV.

| Entity | State read | Last changed (UTC) |
|---|---|---|
| `media_player.lg_webos_tv_oled65c1pvb` (platform webostv) | `unavailable` | 2026-11-30T18:41:51Z |
| `media_player.living_room_tv` (platform universal) | `off` | 2026-11-27T15:27:42Z |
| `binary_sensor.lg_tv_power` (MQTT) | `off` | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_server_version` (MQTT) | `0.73.2` | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_tcon_firmware` (MQTT) | `N/A` | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_soc_architecture` (MQTT) | `O20N` | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_mac_address` (MQTT) | `4c:bc:e9:56:09:12` | 2026-11-27T15:27:41Z |

- Model: LG OLED65C1PVB (from the webostv entity name). `O20N` is the C1 SoC family code.
- `0.73.2` is the version of the MQTT bridge ("server"), not webOS.

## Not established

- **webOS version and firmware version:** not readable. The TV is off and its webostv entity is `unavailable`, so it exposes no software version. The connector allows no device registry read (`config/device_registry/list`, `POST /api/template` and `GET /api/config/device_registry/list` were refused). The read needed: `connector:homeassistant` WS `/config/device_registry/list`, with the TV powered on.
- **That the device is the one at 192.168.0.85:** no entity quotes that IP. No router device tracker has that IP or the TV's MAC. It is not confirmed.

These two items stay open for a person: read Settings > General > About on the TV, or widen the connector with the read above and power the TV on.
