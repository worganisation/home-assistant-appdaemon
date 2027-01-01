"""Publish inspection guidance from Home Assistant Recorder history."""

from __future__ import annotations

from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from math import isfinite
from typing import TYPE_CHECKING, cast

from appdaemon.plugins.hass.hassapi import Hass

from .model import PLANTS, forecast

if TYPE_CHECKING:
    from .model import History, Series

ENTITY = "sensor.plant_watering_forecast"
INPUTS = [entity for plant in PLANTS for entity in plant.entities]
REFRESH = timedelta(minutes=30)


def parse_history(groups: list[list[dict[str, object]]] | None, now: datetime) -> History:
    """Normalise AppDaemon's minimal history without filling observation gaps.

    Args:
        groups: One series per entity, with the ID on the initial state.
        now: UTC cutoff for this forecast.

    Returns:
        Ordered numeric states, preserving unavailable markers.

    Raises:
        ValueError: Recorder returned no history.
    """
    if not groups:
        raise ValueError("No Recorder history")

    history: History = {}
    for group in groups:
        if not group or (entity := group[0].get("entity_id")) not in INPUTS:
            continue

        series: Series = []
        history[str(entity)] = series
        for row in group:
            stamp = row.get("last_changed") or row.get("last_updated")
            if not isinstance(stamp, datetime) or stamp.tzinfo is None or stamp > now:
                continue

            try:
                value = float(str(row.get("state")))
            except ValueError:
                value = None

            series.append(
                (
                    stamp.astimezone(UTC),
                    value if value is not None and isfinite(value) else None,
                ),
            )

    return history


def summary(history: History, now: datetime) -> tuple[str, dict[str, object]]:
    """Summarise actionable pots and keep every individual result inspectable.

    Args:
        history: Numeric plant history through the cutoff.
        now: UTC decision time.

    Returns:
        The HA state and its complete set of forecast attributes.
    """
    plants: dict[str, object] = {}
    checks: list[str] = []
    probes: list[str] = []
    upcoming: list[str] = []
    for plant in PLANTS:
        result = forecast(plant, history, now)
        plants[plant.entities[0]] = {"name": plant.name, **asdict(result)}
        if result.status == "Check soil":
            checks.append(plant.name)
        elif result.status == "Check probe and soil":
            probes.append(plant.name)
        elif result.watch_72h:
            upcoming.append(plant.name)

    messages: list[str] = []
    if checks:
        unit = "pot" if len(checks) == 1 else "pots"
        messages.append(f"Check soil in {len(checks)} {unit}")
    if probes:
        unit = "probe" if len(probes) == 1 else "probes"
        messages.append(f"Check {len(probes)} {unit}")
    if upcoming:
        messages.append(f"Watch {', '.join(upcoming)} over 72h")

    return " · ".join(messages) or "No check window", {
        "friendly_name": "Plant watering forecast",
        "icon": "mdi:flower",
        "as_of": now.isoformat(),
        "valid_until": (now + 2 * REFRESH).isoformat(),
        "check_now": checks,
        "check_probes": probes,
        "watch_72h": upcoming,
        "plants": plants,
    }


class PlantForecast(Hass):
    """Read the named probes together and publish only the advisory sensor."""

    def initialize(self) -> None:
        """Schedule a Recorder snapshot at startup and every half hour."""
        self.run_every(self.refresh, "immediate", REFRESH)

    def refresh(self, **_kwargs: object) -> None:
        """Replace the summary and clear old guidance on a failed read.

        Args:
            **_kwargs: Scheduler metadata supplied by AppDaemon.
        """
        try:
            groups = cast(
                "list[list[dict[str, object]]] | None",
                self.get_history(
                    entity_id=INPUTS,
                    days=4,
                    minimal_response=True,
                    no_attributes=True,
                ),
            )
            now = datetime.now(UTC)
            state, attributes = summary(parse_history(groups, now), now)
        except Exception as exc:
            self.log(
                "Plant history unavailable (%s)",
                type(exc).__name__,
                level="WARNING",
            )
            state = "unavailable"
            attributes = {"friendly_name": "Plant watering forecast"}

        self.set_state(ENTITY, state=state, attributes=attributes, replace=True)
