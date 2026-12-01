# LG TV (192.168.0.85, home#197): read-only device read

Read through the `homeassistant` connector (GET only), 2026-12-01 about 08:20 +04. No command was sent to the TV.

- Model: LG OLED65C1PVB (entity `media_player.lg_webos_tv_oled65c1pvb`, friendly name "LG webOS TV OLED65C1PVB"). State `unavailable` since 2026-11-30T18:41:51Z.
- `media_player.living_room_tv` ("Living room TV"): state `off` since 2026-11-27T15:27:42Z. Its IP was not read.
- `sensor.lg_tv_server_version`: `0.73.2` (a server or integration version, not the webOS version).
- `sensor.lg_tv_tcon_firmware`: `N/A`.

Not available: the webOS version and firmware version. The connector allows no device registry read.
To get them, ask for a read-only `config/device_registry/list` on the homeassistant connector, or ask the media squad to read them while the TV is on.
