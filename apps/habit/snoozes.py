# Copyright (c) 2026 Will Garside
"""Phone actions and the Home Assistant observations that can wake a habit."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

from .models import HabitType, NoticeMode
from .reminders import END_OF_DAY_REMINDER_TIME

if TYPE_CHECKING:
    from datetime import datetime

    from .models import HabitConfig, HabitNotice

SNOOZE = timedelta(minutes=15)
HOME = "home"
HOT_CELSIUS = 25
INVALID_PRESENCE = frozenset({"unknown", "unavailable", ""})


@dataclass(frozen=True, slots=True)
class Playback:
    """Minimal playback state. Titles and series metadata stay out of prompts."""

    state: str = ""
    item: str = ""
    episode: bool = False

    @classmethod
    def from_state(cls, raw: object) -> Playback:
        """Extract the current item from a personal Jellyfin player.

        Args:
            raw: Home Assistant's complete media player state.

        Returns:
            Playback information, or an unknown state when unavailable.
        """
        if not isinstance(raw, dict):
            return cls()

        attrs = raw.get("attributes")
        if not isinstance(attrs, dict):
            attrs = {}

        item = attrs.get("media_content_id") or attrs.get("item_id")
        return cls(
            state=str(raw.get("state", "")),
            item=item if isinstance(item, str) else "",
            episode=attrs.get("media_type") == "Episode"
            or attrs.get("media_content_type") in {"episode", "tvshow"},
        )

    def finished(self, item: str) -> bool:
        """Recognise playback stopping or moving to another item.

        Args:
            item: The episode ID associated with the original notification.

        Returns:
            Whether the player stopped or a different item is playing.
        """
        return self.state in {"idle", "off"} or (
            self.state == "playing" and bool(self.item) and self.item != item
        )


@dataclass(frozen=True, slots=True)
class Situation:
    """Coarse, current context for one reminder."""

    presence: str = ""
    playback: Playback = Playback()
    arrived: bool = False
    hot: bool = False

    @property
    def event(self) -> str | None:
        """Choose an observable condition for deferring the current reminder.

        Returns:
            Home arrival, the current episode ID, or no applicable event.
        """
        if self.presence == HOME:
            if self.playback.state == "playing" and self.playback.episode:
                return self.playback.item or None
        elif self.presence not in INVALID_PRESENCE:
            return HOME

        return None

    @property
    def cue(self) -> str:
        """Select one verified detail for the writer.

        Returns:
            A short observation without identifiers, or an empty string.
        """
        if self.presence != HOME:
            return ""

        if self.arrived:
            return "You've just arrived home."

        if self.event:
            return "You're watching a TV episode."

        if self.hot:
            return "It's hot outside."

        return ""


def notice_choices(
    config: HabitConfig,
    notice: HabitNotice,
    now: datetime,
) -> dict[str, str]:
    """Build up to three buttons for an Android notification.

    Args:
        config: Settings for this habit.
        notice: Active phone view.
        now: Local time used to enforce the snooze deadline.

    Returns:
        Action names mapped to captions, in display order.
    """
    done = "Done" if config.habit_type is HabitType.BINARY else "+1"
    if notice.mode is NoticeMode.CONFIRM:
        return {"done": done, "back": "Keep reminding", "confirm": "Quiet anyway"}

    if notice.mode is NoticeMode.MORE:
        event = "When home" if notice.event == HOME else "After episode"
        return {"wait": event, "quiet": "Quiet today", "back": "Back"}

    if notice.mode is not NoticeMode.MAIN:
        return {}

    choices = {"done": done}
    if not notice.attempt:
        return choices

    later = now + SNOOZE
    before_final = (
        not config.end_of_day_reminder_enabled or later.time() < END_OF_DAY_REMINDER_TIME
    )
    if later.date() == now.date() and before_final:
        choices["delay"] = "15 min"

    if notice.event and "delay" in choices:
        choices["more"] = "More"
    else:
        if notice.event:
            choices["wait"] = "When home" if notice.event == HOME else "After episode"

        choices["quiet"] = "Quiet today"

    return choices
