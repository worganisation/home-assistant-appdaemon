"""Estimate a short drying trend from one probe at a time."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import combinations
from math import isfinite
from statistics import median, quantiles

type Series = list[tuple[datetime, float | None]]
type History = dict[str, Series]
type Reading = tuple[datetime, float]

DAY = timedelta(days=1)
WINDOW = timedelta(hours=84)
MAX_GAP = timedelta(hours=18)
MIN_SPAN = timedelta(hours=42)
MIN_BINS = 4
MIN_DROP = 0.5
WETTING = 5
STEP_DOWN = 10
WATCH = timedelta(days=3)
APOLLO_LOW = 20
BAND_CALIBRATION = (1.55, 2.7)
FULL = 100


@dataclass(frozen=True)
class Plant:
    """Pair a named pot with its HA moisture, calibration and warning entities."""

    key: str
    name: str
    error_pp: int | None = None

    @property
    def apollo(self) -> bool:
        """Identify probes with voltage calibration.

        Returns:
            Whether this is a PLT-1B.
        """
        return self.key.startswith("apollo_plt_1b_")

    @property
    def entities(self) -> tuple[str, str, str]:
        """Identify the three inputs that must agree for this pot.

        Returns:
            Moisture followed by wet and dry voltages or offset and warning.
        """
        settings = (
            ("100_water_voltage", "dry_voltage")
            if self.apollo
            else ("soil_calibration", "soil_warning")
        )

        return (
            f"sensor.{self.key}_soil_moisture",
            f"number.{self.key}_{settings[0]}",
            f"number.{self.key}_{settings[1]}",
        )


PLANTS = (
    Plant("apollo_plt_1b_1510d0", "Begonia", error_pp=2),
    Plant("apollo_plt_1b_1511bc", "Coleus", error_pp=3),
    Plant("apollo_plt_1b_151430", "Monstera (Apollo)", error_pp=3),
    Plant("apollo_plt_1b_1743a8", "Spider plant", error_pp=2),
    Plant("black_pagoda_lipstick_plant", "Black Pagoda lipstick plant"),
    Plant("calathea_medallion", "Calathea Medallion"),
    Plant("fiddle_leaf_fig", "Fiddle-leaf fig"),
    Plant("manjula_pothos", "Manjula pothos"),
    Plant("monstera_adansonii", "Monstera adansonii"),
    Plant("monstera_deliciosa_amphora", "Monstera deliciosa (amphora)"),
    Plant("monstera_deliciosa_vic_s", "Vic's Monstera deliciosa"),
)


@dataclass(frozen=True)
class Guidance:
    """A current observation and, when supported, a conditional drying estimate."""

    status: str
    moisture: float | None = None
    threshold: float | None = None
    sampled_at: str | None = None
    moisture_24h: float | None = None
    watch_72h: bool = False
    range_24h: tuple[float, float] | None = None


def stable_setting(rows: Series) -> Reading | None:
    """Find the start of the current uninterrupted numeric setting.

    Args:
        rows: Time-ordered setting history through the forecast time.

    Returns:
        The effective timestamp and value, or None for an unavailable setting.
    """
    if not rows or rows[-1][1] is None:
        return None

    current: Reading | None = None
    for stamp, value in rows:
        if value is not None and (current is None or current[1] != value):
            current = stamp, value

    return current


def drying_segment(rows: Series, start: datetime) -> list[Reading]:
    """Keep changed readings since the latest interruption to drying.

    Args:
        rows: Time-ordered moisture states through the forecast time.
        start: Earliest usable timestamp for this calibration and lookback.

    Returns:
        Distinct observations from the current segment, including its first point.
    """
    points: list[Reading] = []
    segment_min: float = FULL
    previous: float | None = None
    for stamp, value in rows:
        if value is None or value == previous:
            continue

        previous = value
        if stamp < start:
            continue

        if not 0 < value <= FULL:
            points.clear()
            segment_min = FULL
            continue

        if points and (
            stamp - points[-1][0] > MAX_GAP
            or value - segment_min >= WETTING
            or points[-1][1] - value >= STEP_DOWN
        ):
            points.clear()
            segment_min = FULL

        points.append((stamp, value))
        segment_min = min(segment_min, value)

    return points


def medians(points: list[Reading]) -> list[Reading]:
    """Give each occupied six-hour UTC interval one vote regardless of chatter.

    Args:
        points: Chronological moisture observations in UTC.

    Returns:
        Median readings stamped at the last observation in each interval.
    """
    buckets: dict[datetime, list[Reading]] = {}
    for stamp, value in points:
        key = stamp.replace(hour=stamp.hour // 6 * 6, minute=0, second=0, microsecond=0)
        buckets.setdefault(key, []).append((stamp, value))

    return [
        (group[-1][0], median(value for _, value in group)) for group in buckets.values()
    ]


def forecast(plant: Plant, history: History, now: datetime) -> Guidance:
    """Project the recent drying rate only when the probe supports an estimate.

    Args:
        plant: Named pot and sensor family.
        history: Sorted UTC Recorder rows up to and including the decision time.
        now: UTC decision time.

    Returns:
        Inspection guidance, with a one-day projection and optional check window.
    """
    source, first, second = plant.entities
    rows = history.get(source, [])
    left = stable_setting(history.get(first, []))
    right = stable_setting(history.get(second, []))
    if not rows or (value := rows[-1][1]) is None or not 0 <= value <= FULL:
        return Guidance("Reading unavailable")

    if (
        not left
        or not right
        or not all(isfinite(setting) for _, setting in (left, right))
        or (plant.apollo and not 0 < left[1] < right[1])
        or (not plant.apollo and not 0 < right[1] < FULL)
    ):
        return Guidance("Check settings", value)

    threshold = APOLLO_LOW if plant.apollo else right[1]
    if value == 0:
        return Guidance("Check probe and soil", value, threshold)

    start = max(now - WINDOW, left[0], right[0])
    points = drying_segment(rows, start)
    if not points or not timedelta(0) <= now - points[-1][0] <= MAX_GAP:
        return Guidance("Waiting for fresh readings", value, threshold)

    if value < threshold or (not plant.apollo and value == threshold):
        return Guidance(
            "Check soil",
            round(value, 2),
            threshold,
            points[-1][0].isoformat(),
        )

    band = plant.error_pp if (left[1], right[1]) == BAND_CALIBRATION else None
    return project(points, threshold, now, band)


def project(
    points: list[Reading],
    threshold: float,
    now: datetime,
    band: int | None,
) -> Guidance:
    """Estimate daily loss from the median of well-separated pairwise slopes.

    Args:
        points: Fresh observations from one drying segment.
        threshold: This probe's low-moisture reference in percent.
        now: UTC time at which to estimate the remaining wait.
        band: Empirical error radius in percentage points for this calibration.

    Returns:
        A short projection or the reason for withholding it.
    """
    stamp, value = points[-1]
    current = (round(value, 2), threshold, stamp.isoformat())

    bins = medians(points)
    if len(bins) < MIN_BINS or stamp - bins[0][0] < MIN_SPAN:
        return Guidance("Gathering history", *current)

    rates = [
        (a - b) * (DAY / (end - begin))
        for (begin, a), (end, b) in combinations(bins, 2)
        if end - begin >= MAX_GAP
    ]
    slow, rate, _ = quantiles(rates, n=4, method="inclusive")
    level = bins[-1][1]
    if slow <= 0 or rate < MIN_DROP or level <= threshold:
        return Guidance("No clear drying trend", *current)

    tomorrow = round(max(0, level - rate), 1)
    horizon = (now - stamp + WATCH) / DAY
    return Guidance(
        "Drying" if band else "Drying (provisional)",
        *current,
        moisture_24h=tomorrow,
        watch_72h=level - rate * horizon <= threshold,
        range_24h=(
            (max(0, tomorrow - band), min(FULL, tomorrow + band)) if band else None
        ),
    )
