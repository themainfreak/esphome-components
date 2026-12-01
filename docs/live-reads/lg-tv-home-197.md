# LG TV (home#197): read-only device read

Read through the `homeassistant` connector (GET and read-only WS list only), 2026-12-01 about 07:00 UTC. No command was sent to the TV. Device identifiers (IP, MAC) are kept in the `home` repo and are not repeated here.

| Entity | State read | Last changed (UTC) |
|---|---|---|
| `media_player.lg_webos_tv_oled65c1pvb` (platform webostv) | `unavailable` | 2026-11-30T18:41:51Z |
| `media_player.living_room_tv` (platform universal) | `off` | 2026-11-27T15:27:42Z |
| `binary_sensor.lg_tv_power` (MQTT) | `off` | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_server_version` (MQTT) | `0.73.2` | 2026-11-27T15:27:41Z |
| `sensor.lg_tv_tcon_firmware` (MQTT) | `N/A` | 2026-11-27T15:27:41Z |

Inference, not read from the device: the model is an LG OLED65C1PVB (taken from the webostv entity name). `0.73.2` is the MQTT bridge version, not webOS.

## Not established

- **webOS version and firmware version:** not read. HA's device registry probably holds the webostv device's `sw_version` even while the entity is unavailable, but the connector has no `WS /config/device_registry/list` rule. That is a connector change with its own approval. A need for that read is filed with this change.
- **That these entities are the device in home#197:** not confirmed here. No entity or router tracker read quotes the home#197 reserved IP. Confirm against the decided facts in the `home` repo, or with the device registry read above.

## Completion record

```
Live items: webOS version and firmware version of the LG TV (home#197); quoted states still match
Expected: webostv device sw_version and model quoted from WS /config/device_registry/list; entity states as in the table above
Read 1: GET /api/states at 2026-12-01 ~07:00 UTC -> table above (matches: yes for states; versions not readable)
Post-deploy check: WS /config/device_registry/list for the webostv device -> pending (needs the connector read)
Synced and healthy (GitOps) / previous build ready to reflash (firmware): n/a, documentation only
Undos: git revert of the merge commit
Status: ready for merge, not complete
```
