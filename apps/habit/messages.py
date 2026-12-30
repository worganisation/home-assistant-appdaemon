# Copyright (c) 2026 Will Garside
"""Phone copy for scheduled, repeated and last-call habit reminders."""

from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from .models import HabitConfig, StreakStats

CHEEKY_INSTRUCTIONS: Final = """For the given task, write three original jokes that also work as reminders.
Make them sound like my brutally honest mate texting me. Keep it simple.
Tell me to do the task and why, in one funny sentence. Stick to real consequences.
12 words or less. No stats, streaks, health advice, threats or emojis.
Use only the facts given. Don't invent activities, time spent, or progress.
Put each on a line by itself, best first."""

MAX_NUDGE_LENGTH: Final = 110
MAX_NUDGE_SENTENCES: Final = 3
REPEAT_SIMILARITY: Final = 0.8
STREAK_CLAIM: Final = re.compile(
    r"streak|days? in a row|\d+[- ]day run|break the chain",
    re.IGNORECASE,
)
UNSUITABLE_COPY: Final = re.compile(
    r"\b(?:it['\u2019]s time|time for your|don['\u2019]t forget|habit|friendly reminder|I can see you)\b"
    r"|\b(?:first|second|third|fourth|fifth|last|next|another|one more) (?:scene|episode)\b"
    r"|^skip it\b|\d+%|\b(?:skip today|I saw you|I['\u2019]ve seen you)\b|[\n()#*\U0001f300-\U0001faff]",
    re.IGNORECASE,
)


def cheeky_context(config: HabitConfig, attempt: int | None, cue: str = "") -> str:
    """Describe the task and exclude recent ideas without supplying a draft.

    Args:
        config: Habit and the last few reminders for this slot.
        attempt: One-based reminder index, or None for the final logging check.
        cue: One verified observation about the current situation.

    Returns:
        Task, tone and recent lines to avoid.
    """
    context: list[str] = []
    recent = [
        line
        for line in config.recent_nudges
        if ("midnight" in line.casefold()) == (attempt is None)
    ]
    if recent:
        context.append(
            "Avoid reusing these ideas: " + json.dumps(recent, ensure_ascii=False),
        )

    if attempt is None:
        context.append(
            "Task: Logging an already completed task. Start each line by asking "
            "if it's done. Then tell me to log it before midnight. Include 'log' "
            "and 'before midnight' every time. Be sarcastic about the paperwork.",
        )
    else:
        if attempt == 1:
            context.append("First nudge. Keep it playful and lightly cheeky.")
        elif attempt == 2:  # noqa: PLR2004
            context.append("Use biting sarcasm about putting this task off.")
        else:
            context.append(
                "Repeated nudge. Sound utterly fed up. Swear at the delay and name the task. "
                "Roast the procrastination, never the person's worth.",
            )

        if cue:
            context.append(
                f"Use this fact for the punchline: {cue} "
                "No invented people, viewing progress, or other details.",
            )
        elif recent and "?" not in recent[-1]:
            context.append("Make each reminder a sarcastic question about the task.")

        context.append(f"Task: {json.dumps(config.name, ensure_ascii=False)}")

    return "\n".join(context)


def _normalise(text: str) -> str:
    """Ignore spelling differences caused by punctuation, case or spacing.

    Args:
        text: Reminder text to compare.

    Returns:
        Lowercase letters and numbers only.
    """
    return "".join(char for char in text.casefold() if char.isalnum())


def select_nudge(
    message: str,
    config: HabitConfig,
    *,
    cheeky: bool,
    final: bool,
) -> str | None:
    """Select the first fresh, usable suggestion in the model's preferred order.

    Args:
        message: The AI task's plain text response.
        config: Habit with its named quantities and recent lines.
        cheeky: Whether the model was asked for several playful alternatives.
        final: Whether the reminder is only for logging before midnight.

    Returns:
        A single nudge or None to use the plain reminder.
    """
    if not cheeky:
        return None if STREAK_CLAIM.search(message) else message

    quantities = set(re.findall(r"\b\d+\w*", config.name.casefold()))
    previous = [_normalise(line) for line in config.recent_nudges]
    for line in message.splitlines():
        candidate = re.sub(r"^\s*(?:[1-3][.)]|[-•])\s+", "", line).strip(' "“”')
        if (
            not candidate
            or len(candidate) > MAX_NUDGE_LENGTH
            or len(re.findall(r"[.!?]+(?:\s|$)", candidate)) > MAX_NUDGE_SENTENCES
            or STREAK_CLAIM.search(candidate)
            or UNSUITABLE_COPY.search(candidate)
            or not quantities.issuperset(re.findall(r"\b\d+\w*", candidate.casefold()))
        ):
            continue

        if not final and "midnight" in candidate.casefold():
            continue

        if final and not (
            re.search(r"\blog\b", candidate, re.IGNORECASE)
            and "before midnight" in candidate.casefold()
        ):
            continue

        normalised = _normalise(candidate)
        if normalised and all(
            SequenceMatcher(None, normalised, old).ratio() < REPEAT_SIMILARITY
            for old in previous
        ):
            return candidate

    return None


def habit_notification(
    config: HabitConfig,
    stats: StreakStats,
    message: str,
) -> tuple[str, str]:
    """Add an unmistakable warning only when skipping today costs the run.

    Args:
        config: Habit identified by the notification.
        stats: Current streak and whether today is essential.
        message: Generated or deterministic nudge.

    Returns:
        The phone title and body.
    """
    if not stats.streak_at_risk:
        return config.name, message

    length = f"{stats.streak}-day " if stats.streak else ""
    return (
        f"🚨 STREAK AT RISK · {config.name}",
        f"{message} Miss today and you lose your {length}streak!",
    )
