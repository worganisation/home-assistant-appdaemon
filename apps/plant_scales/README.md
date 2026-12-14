# Plant moisture scales

AppDaemon discovers enabled AOYAN AY-303Z probes in Home Assistant using the device model ID and the Zigbee2MQTT soil moisture identity. Each probe gets **Moisture dry point**, **Moisture wet point** and **Scaled moisture** on the same device. New probes start with dry at 0% and wet at 100%, so the scaled reading matches the raw percentage until you adjust the points. No label or YAML entry is required.

## Calibrate a pot

1. Hold the plant card on the Plants dashboard to open its calibration controls. Check the raw **Moisture** value when the pot is as dry as you want it to get. Enter that value in **Moisture dry point**.
2. After normal watering, wait for the reading to settle. Use that reading for **Moisture wet point**. Ignore the brief peak as water passes the probe.
3. Check **Scaled moisture**. For example, a raw reading of 33% with dry at 13% and wet at 44% gives 65%. The reading shows the position between your two reference points. Keep the same probe position and check both points again after moving it or changing the soil.

The scale is linear and limited to 0–100%. A missing reading, missing point or wet point at or below the dry point gives `unknown`. The raw entity stays visible until Home Assistant reports a matching scaled value. The app then hides the raw entity and keeps it enabled for Recorder, existing cards and automations. Open the scaled entity's attributes to see the source entity ID, raw reading and both points. Existing cards that explicitly reference the raw entity continue to display it.

## Operation

The app uses the HASS plugin and Home Assistant's `mqtt.publish` action. MQTT discovery uses the `homeassistant` prefix. The broker retains discovery messages and point values on app-owned topics. Device identity follows the Zigbee address across name changes. The optional `initial_points` mapping in `apps.yaml` is keyed by source entity ID and only seeds missing controls at creation. These per-probe values override the defaults for that probe. Edit the points in Home Assistant.

Registry events trigger discovery on the next five-second refresh, with an hourly rescan. The app reads AppDaemon's local state cache. For newly discovered entities missing from the cache, it requests just those states from Home Assistant in one template call. It publishes changes and refreshes the non-retained reading every five minutes. If publishing stops, the scaled reading expires after 15 minutes. This timeout measures the publisher's health. A probe that stops reporting without going unavailable can still have an old raw value.
