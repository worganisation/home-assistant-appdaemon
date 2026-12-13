"""Match Zigbee2MQTT plant probes and describe their Home Assistant companions."""

from __future__ import annotations

import re
from dataclasses import dataclass

from statistics_manager.model import Record, numeric, records, text

SOURCE = re.compile(r"(0x[0-9a-f]{16})_soil_moisture_zigbee2mqtt")
POINTS = ("dry", "wet")
SCALE = "scaled"
HEARTBEAT = 300
MAX_PERCENT = 100


def percentage(value: object) -> float | None:
    """Read a raw percentage without treating unavailable values as dry.

    Args:
        value: Home Assistant state or configured point.

    Returns:
        A finite percentage in the sensor range, or None.
    """
    if numeric(value) and 0 <= (number := float(str(value))) <= MAX_PERCENT:
        return number

    return None


def scaled(raw: float | None, dry: float | None, wet: float | None) -> int | None:
    """Map a valid reading onto the pot's own watering range.

    Args:
        raw: Probe reading in percent.
        dry: Raw value at the preferred dry point.
        wet: Raw value after drainage.

    Returns:
        A whole percentage, or None until the reading and both points are usable.
    """
    if raw is None or dry is None or wet is None or dry >= wet:
        return None

    return min(MAX_PERCENT, max(0, round(MAX_PERCENT * (raw - dry) / (wet - dry))))


@dataclass(frozen=True)
class Probe:
    """A physical probe and the registry rows on its existing MQTT device."""

    address: str
    source: Record
    entities: dict[str, Record]

    def unique_id(self, key: str) -> str:
        """Build the stable MQTT identity for one companion.

        Args:
            key: Dry point, wet point or scaled reading.

        Returns:
            An identifier independent of the plant name and entity ID.
        """
        return f"plant_scale_{self.address}_{key}"

    def topic(self, key: str) -> str:
        """Locate an app-owned topic outside the Zigbee2MQTT command tree.

        Args:
            key: Dry point, wet point or scaled reading.

        Returns:
            The state topic, also used for edits to the calibration points.
        """
        return f"appdaemon/plant_scale/{self.address}/{key}"

    def discovery(self, key: str) -> tuple[str, Record]:
        """Link a companion to the probe without changing device metadata.

        Args:
            key: Dry point, wet point or scaled reading.

        Returns:
            MQTT discovery topic and configuration payload.
        """
        uid = self.unique_id(key)
        topic = self.topic(key)
        config: Record = {
            "unique_id": uid,
            "device": {"identifiers": [f"zigbee2mqtt_{self.address}"]},
            "unit_of_measurement": "%",
            "state_topic": topic,
        }

        if key == SCALE:
            config.update(
                name="Scaled moisture",
                device_class="moisture",
                state_class="measurement",
                value_template="{{ value_json.moisture }}",
                json_attributes_topic=topic,
                expire_after=3 * HEARTBEAT,
            )
            return f"homeassistant/sensor/{uid}/config", config

        config.update(
            name=f"Moisture {key} point",
            entity_category="config",
            command_topic=topic,
            retain=True,
            mode="box",
            min=0,
            max=MAX_PERCENT,
            step=1,
        )
        return f"homeassistant/number/{uid}/config", config


def discover(devices: object, entities: object) -> list[Probe]:
    """Find enabled AY-303Z moisture sources by registry identity.

    Args:
        devices: Home Assistant device registry response.
        entities: Home Assistant entity registry response.

    Returns:
        Matched sources with their same-device MQTT entities indexed by unique ID.

    Raises:
        TypeError: A registry response has an unexpected shape.
        ValueError: A registry identity is missing or duplicated.
    """
    targets = {
        text(row, "id"): row
        for row in records(devices, "id")
        if row.get("manufacturer") == "AOYAN"
        and row.get("model_id") == "AY-303Z"
        and not row.get("disabled_by")
    }
    members: dict[str, dict[str, Record]] = {}
    for row in records(entities, "id"):
        device = str(row.get("device_id"))
        if device in targets and row.get("platform") == "mqtt":
            members.setdefault(device, {})[text(row, "unique_id")] = row

    probes: list[Probe] = []
    for device, rows in members.items():
        identifiers = targets[device].get("identifiers")
        for uid, row in rows.items():
            if (
                (match := SOURCE.fullmatch(uid))
                and text(row, "entity_id").startswith("sensor.")
                and not row.get("disabled_by")
                and isinstance(identifiers, list)
                and ["mqtt", f"zigbee2mqtt_{match[1]}"] in identifiers
            ):
                probes.append(Probe(match[1], row, rows))

    return probes
