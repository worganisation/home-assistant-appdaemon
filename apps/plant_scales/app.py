"""Discover plant probes and publish two-point moisture scales through HA MQTT."""

from __future__ import annotations

import asyncio
import json
from time import monotonic
from typing import TYPE_CHECKING, cast

from appdaemon.plugins.hass.hassapi import Hass
from appdaemon.plugins.hass.hassplugin import HassPlugin
from statistics_manager.api import HomeAssistant
from statistics_manager.model import record, text

from .model import HEARTBEAT, POINTS, SCALE, Probe, discover, percentage, scaled

if TYPE_CHECKING:
    from collections.abc import Awaitable


class PlantScales(Hass):
    """Keep calibration on the physical probe across entity renames and restarts."""

    async def initialize(self) -> None:
        """Start registry discovery and sample AppDaemon's local HA cache.

        Raises:
            TypeError: The app has no Home Assistant plugin or invalid settings.
        """
        plugin = self.AD.plugins.get_plugin_object(self.get_namespace())
        if not isinstance(plugin, HassPlugin):
            raise TypeError("Plant scales require the HASS plugin")

        self.loop = asyncio.get_running_loop()
        self.ha = HomeAssistant(plugin)
        self.initial = record(self.args.get("initial_points", {}))
        self.probes: list[Probe] = []
        self.published: dict[str, tuple[str, float]] = {}
        self.next_scan = 0.0
        self.announced: set[str] = set()
        self.refresh_lock = asyncio.Lock()

        for event in (
            "device_registry_updated",
            "entity_registry_updated",
            "homeassistant_started",
            "plugin_started",
        ):
            await cast("Awaitable[str]", self.listen_event(self.changed, event))

        await cast("Awaitable[str]", self.run_every(self.refresh, "now", 5))

    def changed(self, event_type: str, data: dict[str, object], **kwargs: object) -> None:
        """Coalesce registry updates into the next scheduled scan.

        Args:
            event_type: Home Assistant registry or connection event.
            data: Event details.
            **kwargs: AppDaemon callback metadata.
        """
        del data, kwargs
        self.loop.call_soon_threadsafe(self.invalidate, event_type)

    def invalidate(self, event: str) -> None:
        """Request discovery on the app loop and replay MQTT after reconnection.

        Args:
            event: Registry or connection event name.
        """
        self.next_scan = 0.0
        if event in {"homeassistant_started", "plugin_started"}:
            self.published.clear()
            self.announced.clear()

    async def publish(self, topic: str, payload: str, *, retain: bool) -> None:
        """Publish via the authenticated Home Assistant connection.

        Args:
            topic: Discovery or state topic for a companion.
            payload: Encoded MQTT message.
            retain: Persist configuration and points on the broker.

        Raises:
            RuntimeError: Home Assistant rejects the publish action.
        """
        await self.ha.ws(
            "call_service",
            domain="mqtt",
            service="publish",
            service_data={"topic": topic, "payload": payload, "retain": retain, "qos": 1},
        )

    async def configure(self, probe: Probe) -> None:
        """Create missing MQTT entities and seed only brand new controls.

        Args:
            probe: Probe and its existing registry entries.

        Raises:
            RuntimeError: Home Assistant rejects a publish action.
        """
        points = self.initial.get(text(probe.source, "entity_id"), {"dry": 0, "wet": 100})
        for key in (*POINTS, SCALE):
            uid = probe.unique_id(key)
            missing = uid not in probe.entities
            if not missing and uid in self.announced:
                continue

            if (
                missing
                and uid not in self.announced
                and key in POINTS
                and isinstance(points, dict)
                and (seed := percentage(points.get(key))) is not None
            ):
                await self.publish(probe.topic(key), str(seed), retain=True)

            topic, config = probe.discovery(key)
            await self.publish(topic, json.dumps(config), retain=True)
            self.announced.add(uid)
            if missing:
                self.next_scan = min(self.next_scan, monotonic() + 30)

    async def readings(self) -> dict[str, float | None]:
        """Read cached values and batch new entities missing from AppDaemon's cache.

        Returns:
            Percentages indexed by MQTT unique ID for this refresh.

        Raises:
            ValueError: A registry row is missing an entity ID or unique ID.
        """
        values: dict[str, float | None] = {}
        missing: dict[str, str] = {}
        for probe in self.probes:
            companions = (
                probe.entities.get(probe.unique_id(key)) for key in (*POINTS, SCALE)
            )
            for row in (probe.source, *companions):
                if not row or row.get("disabled_by"):
                    continue

                entity = text(row, "entity_id")
                uid = text(row, "unique_id")
                state = await cast("Awaitable[object]", self.get_state(entity))
                if state is None:
                    missing[entity] = uid
                else:
                    values[uid] = percentage(state)

        if not missing:
            return values

        try:
            result = await cast(
                "Awaitable[object]",
                self.render_template(
                    "{{ dict(zip(ids, ids | map('states'))) | to_json }}",
                    variables={"ids": list(missing)},
                ),
            )
            fresh = record(result)
        except Exception as exc:
            self.log("Cannot read uncached plant states: %s", exc, level="WARNING")
            return values

        for entity, uid in missing.items():
            values[uid] = percentage(fresh.get(entity))

        return values

    async def update(self, probe: Probe, values: dict[str, float | None]) -> None:
        """Publish changes and hide the enabled source after HA confirms the scale.

        Args:
            probe: Current source and its MQTT companions.
            values: Raw and companion percentages from this refresh.

        Raises:
            RuntimeError: Home Assistant rejects a publish or visibility update.
            TypeError: An entity registry response is malformed.
            ValueError: A registry entry is missing a required field.
        """
        target = probe.entities.get(probe.unique_id(SCALE))
        if not target or target.get("disabled_by"):
            return

        raw = values.get(text(probe.source, "unique_id"))
        dry = values.get(probe.unique_id("dry"))
        wet = values.get(probe.unique_id("wet"))
        moisture = scaled(raw, dry, wet)
        source = text(probe.source, "entity_id")
        payload = json.dumps(
            {
                "moisture": moisture,
                "source_entity": source,
                "raw_moisture": raw,
                "dry_point": dry,
                "wet_point": wet,
            },
        )
        last, expires = self.published.get(probe.address, ("", 0.0))
        if payload != last or monotonic() >= expires:
            await self.publish(probe.topic(SCALE), payload, retain=False)
            self.published[probe.address] = (payload, monotonic() + HEARTBEAT)

        if (
            moisture is None
            or probe.source.get("hidden_by")
            or target.get("hidden_by")
            or values.get(probe.unique_id(SCALE)) != moisture
        ):
            return

        current = record(await self.ha.ws("config/entity_registry/get", entity_id=source))
        if current["id"] == probe.source["id"] and not current.get("hidden_by"):
            await self.ha.ws(
                "config/entity_registry/update",
                entity_id=source,
                hidden_by="user",
            )
            self.next_scan = 0.0

    async def refresh(self, **kwargs: object) -> None:
        """Serialise registry scans and isolate per-device publication failures.

        Args:
            **kwargs: AppDaemon scheduler metadata.

        Raises:
            RuntimeError: Home Assistant rejects a registry request.
            TypeError: Registry data is malformed.
            ValueError: Registry identities are missing or duplicated.
        """
        del kwargs
        if self.refresh_lock.locked():
            return

        async with self.refresh_lock:
            scan = monotonic() >= self.next_scan
            if scan:
                self.next_scan = monotonic() + 3600
                try:
                    self.probes = discover(
                        await self.ha.ws("config/device_registry/list"),
                        await self.ha.ws("config/entity_registry/list"),
                    )
                except Exception:
                    self.next_scan = monotonic() + 30
                    self.probes = []
                    raise

            values = await self.readings()
            for probe in self.probes:
                try:
                    if scan:
                        await self.configure(probe)

                    await self.update(probe, values)
                except Exception as exc:
                    self.log(
                        "Plant scale for %s failed: %s",
                        probe.source["entity_id"],
                        exc,
                        level="WARNING",
                    )
                    self.next_scan = 0.0
