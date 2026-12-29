# Copyright (c) 2026 Will Garside
# ruff: noqa: PT009, SLF001
"""Streak risk and phone notification behaviour for habit reminders."""

from __future__ import annotations

import json
import unittest
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

from apps.habit.habit_tracker import HabitTracker
from apps.habit.messages import cheeky_draft
from apps.habit.models import HabitConfig, HabitType, UserData, calculate_streak


class StreakRiskTest(unittest.TestCase):
    """Exercise the last opportunity to maintain a run."""

    def test_daily_streak_needs_an_open_day_and_a_run(self) -> None:
        """A count or exemption bridges yesterday and protects today once satisfied."""
        today = date(2026, 12, 28)
        yesterday = (today - timedelta(days=1)).isoformat()

        for counts, exempt, at_risk in (
            ({}, set(), False),
            ({yesterday: 3, today.isoformat(): 0}, set(), True),
            ({}, {yesterday}, True),
            ({yesterday: 1, today.isoformat(): 2}, set(), False),
            ({yesterday: 1}, {today.isoformat()}, False),
        ):
            with self.subTest(counts=counts, exempt=exempt):
                stats = calculate_streak(
                    counts,
                    today=today,
                    min_days_per_week=7,
                    not_required_days=exempt,
                )

                self.assertEqual(stats.streak_at_risk, at_risk)

    def test_weekly_grace_counts_distinct_days_through_sunday(self) -> None:
        """Only the last viable path to five days warrants a warning."""
        monday = date(2026, 12, 28)
        days = [(monday + timedelta(days=i)).isoformat() for i in range(7)]
        counts = {days[0]: 3, days[1]: 1, days[4]: 0}

        for exempt, at_risk in (
            ({days[1]}, False),  # Two credits and two days left cannot reach five.
            ({days[1], days[2]}, True),  # Saturday and Sunday are both essential.
            ({days[2], days[3]}, False),  # Sunday alone would suffice.
        ):
            with self.subTest(exempt=exempt):
                stats = calculate_streak(
                    counts,
                    today=monday + timedelta(days=5),
                    min_days_per_week=5,
                    not_required_days=exempt,
                )

                self.assertEqual(stats.streak_at_risk, at_risk)

    def test_weekly_run_survives_a_gap_across_weeks(self) -> None:
        """Wednesday can be pivotal even without a Tuesday anchor."""
        monday = date(2026, 12, 28)
        last_week = {(monday - timedelta(days=i)).isoformat(): 1 for i in range(1, 6)}

        for counts, offset, at_risk in (
            ({}, 2, False),
            (last_week, 0, False),
            (last_week, 2, True),
            (last_week, 3, False),
        ):
            with self.subTest(counts=counts, offset=offset):
                stats = calculate_streak(
                    counts,
                    today=monday + timedelta(days=offset),
                    min_days_per_week=5,
                )

                self.assertEqual(stats.streak_at_risk, at_risk)


class HabitNotificationTest(unittest.TestCase):
    """Capture the actual script payload without sending a phone notification."""

    def setUp(self) -> None:
        """Set up a scheduled habit with two days of history and a fixed local clock."""
        self.now = datetime(2026, 12, 30, 20, 55, tzinfo=UTC)
        self.habit = HabitConfig(
            slot=1,
            name="Skin Care",
            ai_enabled=True,
            end_of_day_reminder_enabled=True,
        )
        self.data = UserData(
            habits={1: self.habit},
            completions={1: {"2026-12-28": 1, "2026-12-29": 1}},
        )

        self.tracker = object.__new__(HabitTracker)
        self.tracker.store = SimpleNamespace(
            data=SimpleNamespace(users={"will": self.data}),
            save=Mock(),
        )
        self.tracker.args = {
            "ai_task_entity": "ai_task.reminders",
            "user_config": {
                "will": {
                    "notify_script": "script.notify_will",
                    "dashboard_url": "/habits",
                    "cheeky_habit_reminders": True,
                },
            },
        }
        self.tracker.datetime = Mock(return_value=self.now)
        self.tracker.reminders_enabled = True
        self.tracker.reminders = Mock()
        self.tracker.mqtt = None
        self.tracker._requirement_errors = {}
        self.tracker.log = Mock()
        self.tracker.error = Mock()
        self.tracker.call_service = Mock()

    def test_ai_copy_gets_a_loud_warning_and_the_correct_action(self) -> None:
        """Even a model that says nothing about risk gets the correct warning."""
        nudge = "Go do your skin care. Crusty is for baguettes."
        self.tracker.call_service.return_value = {"result": {"data": nudge}}

        self.tracker._send_reminder("will", 1, 1)

        generation, notification = self.tracker.call_service.call_args_list
        self.assertIn("Skin Care", generation.kwargs["service_data"]["instructions"])
        payload = notification.kwargs["variables"]
        self.assertEqual(payload["title"], "🚨 STREAK AT RISK · Skin Care")
        self.assertIn(nudge, payload["message"])
        self.assertIn("lose your 2-day streak!", payload["message"])
        self.assertEqual(
            json.loads(payload["actions"])[0]["action"],
            "MARK_HABIT_AS_COMPLETE__WILL__1",
        )

    def test_weekly_grace_replaces_false_ai_warning_and_generic_repeats(self) -> None:
        """A safe Wednesday gets rotating copy despite model errors or bad advice."""
        self.habit.streak_min_days_per_week = 5
        self.habit.repeat_count = 2
        self.tracker.call_service.side_effect = [
            {"data": "Don't lose that streak!"},
            None,
            {"data": "It's time for your skin care habit."},
            None,
            TimeoutError,
            None,
        ]

        messages = set()
        for index in range(1, 4):
            self.tracker._send_reminder("will", 1, index)

            payload = self.tracker.call_service.call_args.kwargs["variables"]
            self.assertEqual(payload["title"], self.habit.name)
            self.assertEqual(
                payload["message"],
                cheeky_draft(self.habit, self.now.date(), index),
            )
            messages.add(payload["message"])

        self.assertEqual(len(messages), 3)

    def test_countable_repeats_keep_risk_on_failure_or_with_ai_off(self) -> None:
        """The deterministic warning and increment action survive missing AI text."""
        self.habit.habit_type = HabitType.COUNTABLE
        self.habit.name = "Glasses of water"
        self.tracker.call_service.return_value = {"data": " "}

        for enabled in (True, False):
            self.habit.ai_enabled = enabled
            self.tracker._send_reminder("will", 1, 2)

            payload = self.tracker.call_service.call_args.kwargs["variables"]
            self.assertIn("STREAK AT RISK", payload["title"])
            self.assertIn("lose your 2-day streak!", payload["message"])
            self.assertEqual(
                json.loads(payload["actions"])[0]["action"],
                "INCREMENT_HABIT__WILL__1",
            )

    def test_recoverable_weekly_run_gets_a_warning_without_a_zero_length(self) -> None:
        """A gap can leave a run to save even when the sensor temporarily reads zero."""
        self.habit.streak_min_days_per_week = 5
        self.data.completions[1] = {f"2026-12-{day}": 1 for day in range(21, 26)}
        self.tracker.call_service.return_value = {
            "data": "You can skip today. Safe streak!",
        }

        self.tracker._send_reminder("will", 1, 1)

        payload = self.tracker.call_service.call_args.kwargs["variables"]
        self.assertEqual(payload["title"], "🚨 STREAK AT RISK · Skin Care")
        self.assertIn("Miss today and you lose your streak!", payload["message"])

    def test_final_check_warns_only_on_a_pivotal_day(self) -> None:
        """The last call keeps its countdown with and without remaining grace."""
        self.tracker.datetime.return_value = self.now.replace(hour=23, minute=55)

        for minimum, at_risk in ((5, False), (7, True)):
            self.habit.streak_min_days_per_week = minimum
            self.data.end_of_day_reminder_sent_days.clear()
            self.tracker._send_end_of_day_reminder("will", 1)

            payload = self.tracker.call_service.call_args.kwargs["variables"]
            self.assertEqual("STREAK AT RISK" in payload["title"], at_risk)
            self.assertEqual("streak" in payload["message"], at_risk)
            self.assertIn("before midnight", payload["message"])
            self.assertEqual(payload["timeout"], 300)
            self.assertTrue(payload["chronometer"])
