"""Validate phone submissions and resolve the first write for each widget action."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Self

from .models import MAX_MOOD_NOTE_LENGTH, MOOD_SCORES, MoodCheckIn, logical_date_for

if TYPE_CHECKING:
    from .models import UserData


@dataclass(frozen=True, slots=True)
class WidgetSubmission:
    """A single mood tap or its optional note, identified across delivery attempts."""

    checkin_id: str
    mood: str | None
    occurred_at: datetime | None
    note: str

    @classmethod
    def parse(cls, payload: dict[str, object]) -> Self:
        """Read a timestamped widget submission or a separate tap or note.

        Args:
            payload: Home Assistant's nested submission.

        Returns:
            The validated fields, preserving the exact note text.

        Raises:
            ValueError: The submission has invalid keys, field types or values.
        """
        if payload.keys() not in (
            {"checkin_id", "mood", "occurred_at"},
            {"checkin_id", "mood", "occurred_at", "note"},
            {"checkin_id", "mood"},
            {"checkin_id", "note"},
        ):
            raise ValueError("invalid widget fields")

        checkin_id = payload["checkin_id"]
        if not isinstance(checkin_id, str) or not re.fullmatch(
            "[0-9a-f]{32}",
            checkin_id,
        ):
            raise ValueError("invalid widget ID")

        mood = None
        if "mood" in payload:
            mood = payload["mood"]
            if not isinstance(mood, str) or mood not in MOOD_SCORES:
                raise ValueError("invalid widget mood")

        note = payload.get("note", "")
        if (
            not isinstance(note, str)
            or ("note" in payload and not note.strip())
            or len(note) > MAX_MOOD_NOTE_LENGTH
        ):
            raise ValueError("invalid widget note")

        occurred_at = None
        if "occurred_at" in payload:
            raw = payload["occurred_at"]
            if not isinstance(raw, str) or not re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?Z",
                raw,
            ):
                raise ValueError("invalid widget timestamp")

            occurred_at = datetime.fromisoformat(raw)

        return cls(checkin_id, mood, occurred_at, note)

    def resolve(self, data: UserData, now: datetime) -> MoodCheckIn | None:
        """Build a new record or a copy with its first note, preserving manual edits.

        Args:
            data: Current tracker state for the widget owner.
            now: Current time in the tracker's time zone.

        Returns:
            The check-in to commit or None for a replay or superseded submission.

        Raises:
            ValueError: The ID conflicts, a note lacks a tap, or the day is in the future.
        """
        existing = next(
            (entry for entry in data.mood_checkins if entry.id == self.checkin_id),
            None,
        )
        timestamp = now.astimezone(UTC).isoformat()
        if self.checkin_id in data.mood_widget_receipts:
            if existing is None or existing.updated_at != existing.created_at:
                return None

            if self.mood is not None and self.mood != existing.mood:
                raise ValueError("conflicting widget mood")

            if self.occurred_at and self.occurred_at != datetime.fromisoformat(
                existing.occurred_at or "",
            ):
                raise ValueError("conflicting widget timestamp")

            if not self.note or data.mood_widget_receipts[self.checkin_id]:
                return None

            return replace(existing, note=self.note, updated_at=timestamp)

        if existing is not None or self.mood is None:
            raise ValueError("conflicting or unknown widget ID")

        occurrence = (self.occurred_at or now).astimezone(now.tzinfo)
        logical_day = logical_date_for(occurrence)
        if logical_day > logical_date_for(now):
            raise ValueError("widget check-in is in a future logical day")

        return MoodCheckIn(
            id=self.checkin_id,
            logical_date=logical_day.isoformat(),
            mood=self.mood,
            note=self.note,
            occurred_at=occurrence.isoformat(),
            created_at=timestamp,
            updated_at=timestamp,
        )
