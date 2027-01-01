# Habit and Mood Tracker

This AppDaemon app provides a GUI-managed habit and mood tracker for Home
Assistant. AppDaemon owns the entities through MQTT discovery, schedules reminders,
records completions, calculates streaks, and persists everything across restarts.

Habits are not defined in Python or `apps.yaml`. A user creates a habit by naming the
spare `text.<user>_habit_<slot>_name` entity in Home Assistant. The app immediately
creates another spare slot, so adding habits never requires a code or configuration
change.

## Structure

- `habit_tracker.py` coordinates AppDaemon callbacks, MQTT commands, reminders,
  completion actions, daily rollover, legacy migration, and AI context.
- `models.py` defines the persisted schema and calculates habit and mood streaks.
- `mqtt.py` publishes Home Assistant MQTT discovery, state, attributes, and
  availability.
- `reminders.py` owns absolute next-fire timers per habit slot.
- `snoozes.py` reads personal playback state, selects a writing cue and builds phone actions.
- `messages.py` builds writing prompts, selects fresh reminders and formats streak warnings.
- `store.py` writes the versioned JSON store atomically and keeps a backup plus an
  append-only completion audit log.

## Home Assistant entities

Each user has one MQTT device containing their habits and mood entities. Habit entity
IDs use stable numbered slots so changing a habit's name does not change its identity.

Each slot exposes:

- A text entity for the habit name.
- A select entity for `binary` or `countable` tracking.
- A switch for a binary habit, or a number for a countable habit.
- A reminder-time entity (daily template for the first fire).
- A next-reminder datetime entity (editable absolute fire time).
- Repeat count and interval controls.
- A minimum-days-per-week streak control.
- An AI-reminder switch.
- A requirement template text entity. An empty template means the habit is always due.
- A read-only status sensor with `complete`, `due`, or `not_due` state.
- Completion-mode, completion-template, and duration controls for event-driven habits.
- An opt-in end-of-day reminder switch.
- Configurable icons for complete, incomplete, active, and zero states.
- A streak sensor with completion age, 28-day completion/compliance rates, and a
  28-day not-required-day count in its attributes.

The app maintains exactly one unnamed spare slot per user. Clearing a habit's name
deletes that habit and its completion history. Unused discovery entities are retired
from Home Assistant automatically.

Each user also receives:

- `select.<user>_mood_today`
- `text.<user>_mood_note`
- `sensor.<user>_mood_streak`
- `sensor.<user>_mood_summary` (seven-day cards and compact 28-day chart data)
- `switch.<user>_mood_context_prompts`
- `number.<user>_mood_context_cooldown`
- `number.<user>_mood_context_away_threshold`
- `time.<user>_mood_reminder_time` (daily template for the first fire)
- `switch.<user>_mood_reminders` (enable/disable mood reminder notifications)
- `datetime.<user>_mood_next_reminder` (editable absolute fire time)
- `number.<user>_mood_repeat_count` and `number.<user>_mood_repeat_interval`
- `sensor.<user>_habits_binary_count` and `sensor.<user>_habits_countable_count`
  (configured inventory counts by habit type; spare/unnamed slots are excluded)

The existing unsuffixed mood select, note, streak, and reminder IDs are preserved.
Hidden editor entities expose a selected check-in, logical date, optional time, mood,
note, save action, and delete action for the current and previous six logical days.

## Persistence

The default data directory is:

```text
/homeassistant/.appdaemon/habits
```

`store.json` is the source of truth. Writes are atomic, the previous valid file is
retained as `store.json.backup`, and invalid files are quarantined. Completion changes
are additionally appended to `completions.jsonl`.

Mood data uses schema v3 timestamped check-ins. Each record has a stable ID, logical
date, optional occurrence time, mood, note, source, and audit timestamps. Logical mood
days run from 04:00 to 03:59 in `Europe/London`; entries and notes are retained
indefinitely, while changes are limited to the current and previous six logical days.
Migration from schema v2 is deterministic, keeps unknown historical times empty,
attaches the current note to its matching entry, and writes a one-time
`store.json.schema-v2-backup` before accepting v3 writes. Mood mutations are also
written to `mood-checkins.jsonl`.

Daily mood summaries include average, minimum, maximum, count, first-to-last
direction, and a mixed flag when the range is at least two points. Current and longest
streaks count distinct logical days; the summary also reports 7-day and 28-day
consistency. Completed days with notes receive a cached Qwen narrative after 04:00.
Editing a completed day invalidates and regenerates its narrative; AI failures never
replace or block deterministic statistics.

### Automatic completion

AppDaemon enables completion templates for all users with `template_evaluation_enabled: true`. Each habit defaults to `manual` until its owner selects an automatic mode. Requirement checks and dependency subscriptions work independently of this setting.

Save the expression in `text.<user>_habit_<slot>_completion_template` first (255 characters maximum), then select the mode in `select.<user>_habit_<slot>_completion_mode`. To stop, select `manual` before clearing the expression. Check `watched_entities` and `template_error` on the slot's name text entity.

`instant` checks the current value two seconds after the last state change and completes the habit when the result becomes true. A true first sample at startup, after configuration or on a fresh local day can complete the habit. Use a retained timestamp bounded to today for short signals. For a sensor that stores a Unix timestamp in its session attribute, use a single line such as

```jinja
{% set s = state_attr('sensor.session', 'session') %}{% set t = s.get('completed_at', 0) | float(0) if s is mapping else 0 %}{{ as_timestamp(today_at('00:00')) <= t <= as_timestamp(now()) }}
```

Use literal entity IDs known when listeners are built. State changes trigger evaluation. Attribute-only changes, dynamic entity references and the passage of time alone do not reliably wake an instant template. Check subscriptions after changing the expression or restoring missing entities. A completed habit ignores further positive evaluations. Manually clearing an automatic completion suppresses further automatic completion for that day.

`continuous` requires an uninterrupted observed interval. `summed` banks observed intervals within the day. Both require a binary habit and also watch `sensor.time`. Restart discards an in-flight interval and retains banked time.

### Completion history

Habit completion history is stored by local calendar date:

- Binary habits store `1` when complete.
- Countable habits store their daily count.
- A count greater than zero counts as completion for streak purposes.

Conditional habits persist dates on which their requirement evaluated false under
`not_required_days`, separately from actual completions. Those dates satisfy streak
continuity without changing completion history or `days_since_completion`. The
28-day completion rate remains actual completions divided by 28; the separate
compliance rate measures completions across days that were required. Clearing a
habit also clears its skipped-day history.

With a seven-day minimum, streaks require daily completion. Lower settings use a
**weekly-grace** model that is intentionally different from the legacy SQL streak
sensors:

- The current/anchor week contributes every calendar day from Monday through the
  anchor once the anchor day itself is complete (individual gaps earlier in that
  week do not truncate the count).
- Each prior week that meets `streak_min_days_per_week` adds a full 7 days, even
  if some days in that week were missed.
- The legacy SQL `first_incomplete_day` CTE broke the streak on any individually
  missed day regardless of week totals, which made weekly grace almost a no-op.
  The AppDaemon algorithm treats the threshold as real weekly grace instead.

Default configs use `streak_min_days_per_week = 7`, so most habits stay on the
strict daily path and are unaffected. Numbers can change on cutover only for habits
that already used a lower threshold.

## Reminders

Each configured habit has a durable `datetime.<user>_habit_<slot>_next_reminder`
entity. That datetime is the editable source of truth for when the next notification
fires. The `time.<user>_habit_<slot>_reminder_time` entity is only the recurring daily
template used to seed `next_reminder`.

Attempt metadata (`fire_at`, reminder index, final index) is persisted in
`store.json` under `pending_reminders`, so AppDaemon restarts can restore the same
chain. Editing `next_reminder` in Home Assistant updates the stored fire time, keeps
the current indices, cancels the in-memory timer, and reschedules. Past times fire
almost immediately.

Seeding happens on midnight rollover and when a habit becomes configured: if the habit
is incomplete and has no pending reminder, `next_reminder` is set to today at
`reminder_time` (or now if that time has already passed), with `next_index=1`. Changing
`reminder_time` only retargets a pending **first** reminder for today; mid-chain
repeats are left alone.

If `text.<user>_habit_<slot>_requirement_template` evaluates false, the habit status
is `not_due`, the date is recorded as skipped, pending reminders and completion
duration timers are cancelled, and event-driven completion is not evaluated. When
the requirement becomes true later that day, the skipped marker is removed and the
first reminder is seeded for the configured time or immediately when that time has
passed. Dependency changes, startup recovery, and midnight all re-evaluate the
requirement. Reminder callbacks render it again immediately before notifying.
Template errors and unusable results fail safe to required.

When a reminder fires, the app skips completed habits, sends the notification, then
either advances `next_reminder` by the repeat interval (while under the midnight
cutoff) or clears the pending chain. Completion, rename, delete, type change, or end
of chain clears the store entry, publishes an empty/`None` datetime state, and cancels
the timer.

`reminders_enabled: false` still no-ops sends and does not arm timers.

Mood reminders use the same durable `next_reminder` pattern with user-level
entities (`mood_reminders`, `mood_reminder_time`, `mood_next_reminder`, repeat
count/interval). Turning `mood_reminders` off clears any pending mood timer.
A mood reminder is also skipped once the logical day's first check-in is recorded,
and the pending chain is cleared at that point. The 04:00 rollover re-seeds an
incomplete mood check-in when reminders are enabled.

When a user has a `mood_receptive_entity`, scheduled mood reminders wait while that
entity is off. AppDaemon rechecks every 15 minutes and resumes immediately when the
entity turns on. A reminder that remains blocked expires at 22:00 local time rather
than carrying into the night. A manual check-in still clears the pending reminder.
For this guaranteed daily baseline only, missing, unknown, or unavailable receptivity
state fails open so a deployment-order problem cannot suppress every reminder.

Mood prompts are sent as a grouped low/neutral notification and a grouped positive
notification. Both expire after 15 minutes and open the user's dashboard. Choosing a
mood clears the pair, creates exactly one check-in through the shared write path, and
sends a text-reply notification for a note tied to that check-in. Cleared companion
events remove the sibling notification where the mobile app exposes them.

Notifications go through the user's configured `script.notify_*` script. The completion button marks a binary habit complete or increments a countable habit.

Scheduled reminders, repeats, snoozes and the final check share the tag `<user>_habit_<slot>_reminder`. When a dashboard edit, phone action or template takes today's count from zero to a positive value, the tracker saves the completion and asks the user's notification script to dismiss that tag. This works with or without interactive phone controls. Further increments skip dismissal.

Habit notifications mention a streak only when missing today breaks it. The title starts with **🚨 STREAK AT RISK** and the body spells out the loss. The app adds this warning to scheduled, repeat and end-of-day reminders independently of AI generation. For daily habits, yesterday must count. For weekly habits, an existing run is at risk when every remaining day through Sunday is essential to reach the minimum. A completed or exempt date counts once. A weekly run can still be saved after a gap, in which case the notification omits the length if the sensor reads zero.

Each habit can also opt in to an independent end-of-day reminder with `switch.<user>_habit_<slot>_end_of_day_reminder`. At 23:55 local time, the app sends one final notification when that habit is still incomplete. The notification shows an Android countdown to local midnight and automatically dismisses at midnight. Late reminders use only the remaining seconds until midnight. This timer is derived from the fixed daily time rather than stored in `pending_reminders`, and it neither consumes nor changes the scheduled/repeating reminder chain. Enabling it after 23:55 sends the check immediately if the habit is still incomplete.

At local midnight, habit values reset while historical completions remain available
for streak calculations. Pending habit reminder chains are cleared and incomplete
habits are re-seeded for the new day. Mood draft state and mood reminder scheduling
roll at the 04:00 logical-day boundary instead.

### Phone snoozes

Set `smart_habit_actions: true` in the owner's `user_config` for interactive reminders. The main notification offers **Done** or **+1**, **15 min** and **Quiet today**. When an event is available, **More** opens the event choice, **Quiet today** and **Back** on the same notification. Opening a menu leaves the schedule running.

| Action | Behaviour |
| --- | --- |
| 15 min | Replace the next timer with a fresh nudge in 15 minutes. The button disappears when that would reach the final check or midnight. |
| When home | Available when the configured person is away. Wait for their state to return to `home`. |
| After episode | Available at home during an identified episode on the owner's `habit_episode_entity`. Resume when playback stops or another item starts, including autoplay. Pauses and unavailable states keep the wait active. |
| Quiet today | Silence this habit through midnight, including the final check. If skipping would cost a streak, require **Quiet anyway**. The habit stays due and can still be logged. |

A snooze replays the same attempt with fresh text. Later repeats follow the usual interval from that delivery. While waiting for an event, the next reminder datetime is empty. The tracker saves the condition in `habit_notices` and rechecks it on selection and startup. Only the current phone view can act on the habit. Completion cancels the wait, and the optional 23:55 check takes precedence over an outstanding snooze. Midnight resets the phone choices. Swiping a notification away leaves the schedule alone.

## AI reminders

Set `cheeky_habit_reminders: true` in a user's `user_config` for playful reminders. Enable AI on the habit to request three original lines for each scheduled reminder, repeat and 23:55 check. The first nudge is playful, the second is sarcastic and subsequent nudges get blunt. At home, the model can use one current detail, in priority order of arrival within the last 15 minutes, watching an episode on the personal player, or local heat of at least 25°C. The final check asks only about logging completed tasks before midnight.

Each habit keeps up to eight recent lines in the local store. The model sees those lines so it can avoid repeating itself. Renaming the habit or changing its type clears the history. Playful prompts exclude mood notes, precise locations, calendar details, streak data, media titles and episode identifiers. The tracker selects the first suitable line, skipping near-duplicates and streak claims. The tracker adds a warning only when missing today would cost an existing streak.

If every playful suggestion fails a check, the tracker gives the AI task the reasons and asks once for three fresh ideas. Both calls share 45 seconds and reserve three seconds for delivery before midnight. If AI is off, fails, returns no text or runs out of suitable suggestions, the tracker sends a local fallback in the user's chosen tone. AppDaemon logs the user, slot, generation and rejection reasons in order, without the rejected text. The send log identifies AI or fallback copy.

The default habit voice is neutral. Neutral AI reminders and scheduled mood reminders use the configured `ai_task` entity. Their context can include:

- Completion age and recent completion rate (habits).
- Current habit status, requirement state, compliance rate, and not-required count.
- Mood streak and that today's mood is still unset (mood reminders).
- Mood and mood note (habit reminders).
- Broad location category derived from Home Assistant labels.
- Calendar availability for the next eight hours.
- Workday, current activity, and weather (habits).
- Soft local time context (weekday, month, and clock time — not a full date).

Unavailable context is omitted. If AI generation fails or returns an empty response,
the app sends a deterministic fallback reminder.

Mood context prompting is separate from reminder text generation. It can initiate the
day's mood tracking, uses a configurable 15–360 minute cooldown (90 minutes by default),
coalesces triggers during the cooldown, and discards stale work. Calendar
blocks ignore cancelled/all-day events, merge overlaps or gaps of up to 15 minutes,
and use structured Qwen output to fail closed. The classifier receives only sanitized
event titles, calendar names, timing, duration, and recurrence metadata; descriptions
and locations are never sent to it. Presence prompts fire 15 minutes after returning
from work or after another outing lasting at least the configured away-from-home
threshold (120 minutes by default). The threshold is configurable from 110 to 1440
minutes in 10-minute increments. Outing state and sent calendar-block fingerprints are
persisted across AppDaemon restarts. Will's context prompts default on; Vic's scheduled
and contextual prompts default off.

Additional binary end-transition sources are configured under
`mood_context_end_triggers`. They default to `shadow`, which logs a candidate but never
sends a notification or persists an event. Will's focus and exercise sources remain in
shadow until Backplane owns the canonical event and prompt records. The local
`ContextCandidate` is deliberately an operational object, not a Backplane request or
storage schema. Optional contextual prompts fail closed unless the receptivity helper
is explicitly on; missing, unknown, or unavailable state is never treated as safe for
context delivery.

`binary_sensor.will_call_activity` is intentionally only a conservative receptivity blocker:
the available Mac microphone/camera signals can also represent dictation or camera use,
so its transitions are not journal facts. Direct sleep gating is likewise deferred:
the Android sleep-confidence value changes throughout the day and sleep-duration is
currently always zero. The 08:00–22:00 window and DND state are the current sleep
proxies. Raw calendar on/off state is not used as a meeting blocker because all-day
events can hold it on; active microphone/camera state provides the conservative
interruption gate instead.

This implementation ports the behavior from the legacy Home Assistant
`script.habit_send_reminder`. AppDaemon becomes the source of truth after cutover;
the legacy script is not called or retained, so reminder scheduling, context
collection, AI generation, fallback handling, and notification delivery remain one
cohesive workflow.

## Configuration

The app is registered in `apps/apps.yaml`. Its configuration contains only
installation-level concerns:

- Users and their notification/dashboard settings.
- Context entity IDs and label names.
- MQTT connection and discovery settings.
- Persistence directory.
- AI Task entity.
- The `reminders_enabled` cutover flag.

No individual habit belongs in `apps.yaml`.

`reminders_enabled` is intentionally `false` during migration so the existing Home
Assistant automations and AppDaemon cannot send duplicate reminders. Enable it only
after the MQTT entities, manually configured habits, test notifications, and
dashboards have been verified.

Habits are configured in the GUI after deploy — there is no import from the old
numbered `input_*` helpers. Keep the legacy helpers/automations until the new
entities and reminders are verified, then remove them at cutover.

AppDaemon uses its own slot-based mobile action IDs during the overlap period. This
prevents both the legacy Home Assistant action automation and AppDaemon from handling
the same countable-habit action and incrementing it twice. The legacy notification
action automations are removed during final cutover.

## Availability and recovery

All discovered entities share an MQTT last-will availability topic. If AppDaemon or
its MQTT connection stops, the entities become unavailable instead of displaying
stale state.

For troubleshooting, check:

1. The AppDaemon log for configuration, MQTT, calendar, or AI errors.
2. MQTT connectivity and the retained topics below `appdaemon/habits`.
3. The contents and permissions of the persistence directory.
4. That the configured Home Assistant labels and context entities exist.
5. That `reminders_enabled` has the intended value for the current migration stage.

## Diary source attributes

Each habit status sensor publishes `history_start`, `history_end` and `completion_history`: an inclusive 28-day map of local calendar dates to recorded completion counts. Zero means no recorded completion, not a skipped-day exemption. The configured flag and stable slot identify active habits; clearing a habit removes its history.

The mood summary sensor publishes `diary_checkins` with stable IDs, logical dates, optional occurrence timestamps, exact notes, labels and scores. `diary_history_start` and `diary_history_end` identify its complete 28-day window. Consumers replace their view within that window so edits and deletions propagate, and preserve unknown times rather than inventing noon timestamps. These attributes contain personal diary content and use the same private MQTT connection as the tracker.
