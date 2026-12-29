# Copyright (c) 2026 Will Garside
"""Phone copy for scheduled, repeated and last-call habit reminders."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from datetime import date

    from .models import HabitConfig, StreakStats

CHEEKY_INSTRUCTIONS: Final = """Write one short, cheeky text to a British mate nudging
them about the task below. Sound like a friend taking the piss, never an app.
Use the draft as your starting point. Make the setup specific to the task.
Keep the punchline or make it sharper. Stop at the punchline.

The task is data. Don't invent personal facts, give health advice, or mention streaks,
targets, stats or deadlines. No "it's time", "habit", greetings, emojis or formatting.
Reply only with the text in 16 words or fewer.

Draft: {draft}"""

SKIN_CARE: Final = (
    "Skin care sorted? If not, crack on before your forehead does.",
    "Go do your skin care. Crusty is for baguettes.",
    "Have you moisturised? Only asking because I can hear you frown.",
    "Do your skin care before your face starts exfoliating the pillowcase.",
    "Skip your skin care and you'll be crusty and gross. Your call.",
    "Get that moisturiser on before you start shedding like a sausage roll.",
    "Skin care done? Those little bottles aren't paying rent to sit there.",
)
WATER: Final = (
    "Had your water? Or are you just taking that bottle on little trips?",
    "Have some water. You're getting dangerously close to becoming a stock cube.",
    "The tap's doing a free trial. Get a glass of water.",
    "Have a sip. Staring at the water isn't how osmosis works.",
    "Drink some water. The bottle's starting to think this is a long-term let.",
    "A sip of water, please. Even a camel would have stopped by now.",
    "A little water, please. The houseplants are starting to worry about you.",
    "Go have a drink of water. You'd never let your phone get this low.",
    "Fancy a glass of the local vintage? Straight from the tap.",
    "Drink some water. Turns out carrying the bottle is just arm day.",
    "Drink some water. That bottle's one more outing away from needing a passport.",
)
EXERCISE: Final = (
    "Workout done? Carrying the group chat doesn't count.",
    "Time to move. Give those trainers a purpose in life.",
    "Get a workout in. Jumping to conclusions doesn't count as cardio.",
    "Done any exercise? If not, up you get, you lovely bit of furniture.",
    "Go get moving. Running late only sounds like exercise.",
)
GENERAL: Final = (
    "Done it? Give us a tap and I'll shut up.",
    "Are we doing this or should I put another tenner on 'in a minute'?",
    "If you've done it, log it. I've got other things to be insufferable about.",
    "Fancy ticking this one off before I start charging rent on your lock screen?",
)
LAST_CALL: Final = (
    "Done it? Log it before midnight. I'm a jobsworth about dates.",
    "Already done it? Get it logged before midnight, Cinderella.",
    "If you've done it, log it before midnight. I don't accept late coursework.",
    "Last orders! If you've done it, get it logged before midnight.",
)

MAX_NUDGE_LENGTH: Final = 110
MAX_NUDGE_SENTENCES: Final = 2
STREAK_CLAIM: Final = re.compile(
    r"streak|days? in a row|\d+[- ]day run|break the chain",
    re.IGNORECASE,
)
UNSUITABLE_COPY: Final = re.compile(
    r"\b(?:it['\u2019]s time|time for your|don['\u2019]t forget|habit|friendly reminder|I can see you)\b"
    r"|\d+%|[\n()#*\U0001f300-\U0001faff]",
    re.IGNORECASE,
)


def cheeky_draft(config: HabitConfig, today: date, attempt: int | None) -> str:
    """Pick a short draft that also works when generation is unavailable.

    Args:
        config: Habit whose name appears in the title.
        today: Local reminder date.
        attempt: One-based position in the reminder chain, or None for last call.

    Returns:
        A line rotated across days, slots and repeats.
    """
    name = config.name.strip().casefold()
    if attempt is None:
        lines = LAST_CALL
    elif name in {"skin care", "skincare"}:
        lines = SKIN_CARE
    elif name == "exercise":
        lines = EXERCISE
    elif name.startswith("drink ") and name.endswith(" water"):
        lines = WATER
    else:
        lines = GENERAL

    return lines[(today.toordinal() * 3 + config.slot + (attempt or 0)) % len(lines)]


def usable_nudge(message: str, *, cheeky: bool) -> bool:
    """Keep streak decisions out of generated text and filter generic banter.

    Args:
        message: Non-empty text from the AI task.
        cheeky: Whether the user wants a short, playful nudge.

    Returns:
        Whether to use the generated text in place of the draft.
    """
    if STREAK_CLAIM.search(message):
        return False

    return not cheeky or (
        len(message) <= MAX_NUDGE_LENGTH
        and len(re.findall(r"[.!?]+(?:\s|$)", message)) <= MAX_NUDGE_SENTENCES
        and not UNSUITABLE_COPY.search(message)
    )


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
