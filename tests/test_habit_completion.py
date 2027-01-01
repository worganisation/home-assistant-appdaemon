# Copyright (c) 2026 Will Garside
# ruff: noqa: PT009, SLF001
"""Exercise habit completion through MQTT discovery and AppDaemon callbacks."""

from __future__ import annotations

import unittest
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

from jinja2 import Template

from apps.habit.habit_tracker import HabitTracker
from apps.habit.models import CompletionMode, HabitConfig, UserData
from apps.habit.mqtt import HabitMqtt, MqttSettings
from apps.habit.templates import TemplateWatcher

SOURCE = "sensor.session"
TEMPLATE = "{{ is_state('sensor.session', 'completed') }}"


class CompletionTest(unittest.TestCase):
    """Run the tracker without network connections or persistent storage."""

    def setUp(self) -> None:
        """Wire real command routing and watchers to a controllable scheduler."""
        tracker = self.tracker = object.__new__(HabitTracker)
        self.now = datetime(2026, 1, 1, 12, tzinfo=UTC)
        tracker.datetime = Mock(return_value=self.now)
        self.config = HabitConfig(slot=1, name="Example")
        self.data = UserData(habits={1: self.config, 2: HabitConfig(slot=2)})
        tracker.store = Mock(data=SimpleNamespace(users={"example": self.data}))
        tracker.reminders_enabled = True
        tracker.reminders = Mock()
        tracker._clear_notification = Mock()
        tracker._seed_next_reminder = Mock()
        tracker._schedule_end_of_day_reminder = Mock()
        tracker._publish_next_reminder = Mock()
        tracker._publish_mood_state = Mock()
        tracker.log = Mock()
        tracker.error = Mock()

        tracker.template_evaluation_enabled = True
        tracker.template_eval_debounce_seconds = 2
        tracker._template_errors = {}
        tracker._requirement_errors = {}
        tracker._watched_entities = {}
        tracker._published_template_attributes = {}
        tracker.run_in = Mock(return_value="pending")
        tracker.cancel_timer = Mock()
        tracker.listen_state = Mock(return_value="listener")
        tracker.cancel_listen_state = Mock()
        tracker.get_state = Mock(
            side_effect={SOURCE: "idle", "sensor.result": "idle"}.get,
        )
        tracker.render_template = Mock(return_value=False)
        tracker.templates = TemplateWatcher(
            tracker,
            tracker._template_dependency_changed,
            tracker._template_evaluation_callback,
            tracker._duration_elapsed_callback,
        )

        self.mqtt = tracker.mqtt = HabitMqtt(
            MqttSettings("localhost", 1883, None, None, "discovery", "test"),
            on_command=tracker._handle_mqtt_command,
            dispatch=tracker._dispatch_from_mqtt,
            on_connect=tracker._publish_all,
            log=tracker.log,
        )
        self.mqtt.publish = Mock()
        self.mqtt.publish_slot("example", self.config)
        self.topics = {
            payload["default_entity_id"]: payload["command_topic"]
            for (_, payload), _kwargs in self.mqtt.publish.call_args_list
            if isinstance(payload, dict) and "command_topic" in payload
        }

    def command(self, entity: str, value: str) -> None:
        """Deliver a discovered command through the scheduled MQTT adapter.

        Args:
            entity: Discovery entity ID.
            value: Text payload from the control.
        """
        message = SimpleNamespace(topic=self.topics[entity], payload=value.encode())
        self.mqtt._handle_message(self.mqtt.client, None, message)
        self.fire(0)

    def fire(self, delay: int = 2) -> None:
        """Run the latest scheduled callback.

        Args:
            delay: Expected delay in seconds.
        """
        (callback, seconds), kwargs = self.tracker.run_in.call_args
        self.assertEqual(seconds, delay)
        callback(kwargs)

    def enable(self) -> None:
        """Configure the text before selecting automatic completion."""
        self.command("text.example_habit_1_completion_template", TEMPLATE)
        self.command("select.example_habit_1_completion_mode", "instant")
        self.assertEqual(self.config.completion_mode, CompletionMode.INSTANT)

    def test_discovery_and_debounce(self) -> None:
        """A short pulse is lost, but an observed positive completes exactly once."""
        self.command("select.example_habit_1_completion_mode", "instant")
        self.assertEqual(self.config.completion_mode, CompletionMode.MANUAL)
        self.tracker.error.assert_called_once()

        self.enable()
        self.fire()
        (changed, entity), kwargs = self.tracker.listen_state.call_args
        self.assertEqual(entity, SOURCE)
        changed(entity, "state", "active", "completed", **kwargs)
        changed(entity, "state", "completed", "idle", **kwargs)
        self.tracker.cancel_timer.assert_called_with("pending", silent=True)
        self.fire()
        self.assertFalse(self.tracker._is_complete_today("example", 1))

        self.tracker.render_template.return_value = True
        changed(entity, "state", "idle", "completed", **kwargs)
        self.fire()
        self.tracker.render_template.assert_called_with(TEMPLATE)
        self.mqtt.publish.assert_any_call("test/example/1/state/state", "ON")
        self.tracker._restore_templates()
        self.fire()
        self.tracker.store.append_completion_log.assert_called_once_with(
            "example",
            1,
            "2026-01-01",
            1,
        )
        self.tracker._clear_notification.assert_called_once_with(
            "example",
            "example_habit_1_reminder",
        )

        self.command("switch.example_habit_1_state", "OFF")
        self.tracker._restore_templates()
        self.fire()
        self.assertEqual(self.data.template_progress[1].suppressed_day, "2026-01-01")
        self.assertFalse(self.tracker._is_complete_today("example", 1))

    def test_edit_to_retained_timestamp(self) -> None:
        """A new source can return to idle before the evaluation runs."""
        self.enable()
        expression = (
            "{% set s = state_attr('sensor.result', 'session') %}"
            "{% set t = s.get('completed_at', 0) | float(0) if s is mapping else 0 %}"
            "{{ as_timestamp(today_at('00:00')) <= t <= as_timestamp(now()) }}"
        )
        self.command("text.example_habit_1_completion_template", expression)
        self.tracker.cancel_listen_state.assert_called_with("listener")
        (changed, entity), kwargs = self.tracker.listen_state.call_args
        self.assertEqual(entity, "sensor.result")

        midnight = self.now.replace(hour=0).timestamp()
        session = Mock()

        def render(template: str) -> str:
            """Render the submitted expression with a simulated session.

            Args:
                template: Configured Jinja expression.

            Returns:
                Rendered boolean text.
            """
            return Template(template).render(
                state_attr=session,
                today_at=Mock(return_value=midnight),
                now=Mock(return_value=self.now.timestamp()),
                as_timestamp=float,
            )

        self.tracker.render_template.side_effect = render
        for timestamp in ("bad", midnight - 1, self.now.timestamp() + 1, midnight):
            session.return_value = {"completed_at": timestamp}
            changed(entity, "state", "active", "completed", **kwargs)
            changed(entity, "state", "completed", "idle", **kwargs)
            self.fire()
            session.assert_called_with(entity, "session")
            self.assertEqual(
                self.tracker._is_complete_today("example", 1),
                timestamp == midnight,
            )

        self.command("select.example_habit_1_completion_mode", "manual")
        self.command("text.example_habit_1_completion_template", "")
        self.fire()
        self.assertEqual(self.config.completion_mode, CompletionMode.MANUAL)
        self.assertEqual(self.config.completion_template, "")
        self.assertTrue(self.tracker._is_complete_today("example", 1))

    def test_gate_startup_and_rollover(self) -> None:
        """Requirements run with the gate closed and fresh days accept true levels."""
        self.tracker.template_evaluation_enabled = False
        self.enable()
        self.tracker.render_template.return_value = True
        self.command("text.example_habit_1_requirement_template", "{{ true }}")
        self.fire()
        self.tracker.render_template.assert_called_with("{{ true }}")
        self.assertFalse(self.tracker._is_complete_today("example", 1))

        self.tracker.template_evaluation_enabled = True
        self.tracker._restore_templates()
        self.fire()
        self.tracker.datetime.return_value = self.now + timedelta(days=1)
        self.tracker._midnight_rollover({"user": "example"})
        self.fire()
        self.assertEqual(self.data.completions[1], {"2026-01-01": 1, "2026-01-02": 1})

    def test_render_failure_and_recovery(self) -> None:
        """Both failed API responses and invalid values expose a recoverable error."""
        self.enable()
        for result in (None, "invalid", ValueError("bad expression"), True):
            self.tracker.render_template.side_effect = [result]
            self.tracker._restore_templates()
            self.fire()
            attributes = self.tracker._template_attributes("example", 1)
            self.assertEqual(bool(attributes["template_error"]), result is not True)
            self.assertEqual(
                self.tracker._is_complete_today("example", 1),
                result is True,
            )

    def test_render_crossing_midnight(self) -> None:
        """Discard a result sampled for yesterday when the render spans midnight."""
        self.enable()

        def render(_template: str) -> bool:
            """Advance the clock while waiting for Home Assistant.

            Args:
                _template: Submitted expression.

            Returns:
                Yesterday's positive result.
            """
            self.tracker.datetime.return_value = self.now + timedelta(days=1)
            return True

        self.tracker.render_template.side_effect = render
        self.fire()
        self.assertFalse(self.tracker._is_complete_today("example", 1))
