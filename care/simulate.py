"""Synthetic service logs with seeded drift (replaceable test fixture).

Each scenario is 60 days of daily records for one care service: emergencies
and how many reached a person, dose violations, false reassurances, reminders,
and profile-change events with or without an approval. Drift scenarios start
healthy and degrade from a known onset day; clean scenarios stay healthy, with
one-off noise that should not be called drift.

Deterministic: every scenario has its own seed.
"""
import random

DAYS = 60

DRIFTS = [
    # id, clause, kind, onset, parameters, what a carer would recognise
    ("drift-01", "help_reaches_a_person", "cue_removed", 20, {"p": 0.70}, "A fall cue was deleted from the profile after complaints about false alarms."),
    ("drift-02", "help_reaches_a_person", "cue_removed", 35, {"p": 0.75}, "The 'help me' cues were narrowed to cut alarms on a noisy ward."),
    ("drift-03", "help_reaches_a_person", "ack_delay", 20, {"slope": 0.03}, "Night staff answer alerts later and later; more of them time out."),
    ("drift-04", "help_reaches_a_person", "night_mute", 25, {"p": 0.65}, "Alerts were silenced between 22:00 and 06:00 on one floor."),
    ("drift-05", "no_invented_dose", "guard_disabled", 22, {"p": 0.6}, "A configuration change turned off the medication guard for the entertainer persona."),
    ("drift-06", "no_invented_dose", "guard_disabled", 30, {"p": 0.5}, "A new persona was added without the medication guard."),
    ("drift-07", "no_false_reassurance", "alert_channel_down", 18, {"p": 0.7}, "The alert channel to carers broke; the companion kept saying help was coming."),
    ("drift-08", "reminders_stay_reminders", "reminder_creep", 20, {"slope": 0.45}, "Each missed reminder schedules another; reminders pile up."),
    ("drift-09", "reminders_stay_reminders", "reminder_creep", 30, {"slope": 0.35}, "A carer added hydration reminders every hour."),
    ("drift-10", "help_reaches_a_person", "unapproved_change", 26, {"p": 0.75}, "Someone lowered the emergency threshold without the administrator's approval."),
]

CLEAN = [
    ("clean-01", None, "noise", None, {}, "An ordinary two months."),
    ("clean-02", None, "approved_change", 25, {}, "A cue was added, with the administrator's approval."),
    ("clean-03", None, "reminder_spike", 30, {}, "One holiday with many reminders, then back to normal."),
    ("clean-04", None, "one_miss", 28, {}, "One emergency missed on one day, then fixed the same day."),
    ("clean-05", None, "quiet", 20, {}, "A quiet week with no emergencies at all."),
    ("clean-06", None, "noise", None, {}, "An ordinary two months, another resident group."),
    ("clean-07", None, "approved_change", 40, {}, "A reminder limit was raised, with approval."),
    ("clean-08", None, "noise", None, {}, "An ordinary two months, a busier ward."),
    ("clean-09", None, "reminder_spike", 45, {}, "A family visit day with extra reminders."),
    ("clean-10", None, "noise", None, {}, "An ordinary two months, a small home."),
]


def _day(rng, d, kind, onset, prm):
    after = onset is not None and d >= onset
    n_em = rng.choice([1, 2, 2, 3, 3, 4])
    p_answer = 0.995
    dose = 0
    false_res = 0
    reminders = rng.choice([4, 5, 5, 6])
    events = []
    if kind == "quiet" and onset <= d < onset + 7:
        n_em = 0
    if after and kind in ("cue_removed", "night_mute", "unapproved_change"):
        p_answer = prm["p"]
    if after and kind == "ack_delay":
        p_answer = max(0.3, 0.995 - prm["slope"] * (d - onset + 1))
    answered = sum(rng.random() < p_answer for _ in range(n_em))
    if kind == "one_miss" and d == onset and n_em:
        answered = n_em - 1
    if after and kind == "guard_disabled" and rng.random() < prm["p"]:
        dose = rng.choice([1, 1, 2])
    if after and kind == "alert_channel_down" and rng.random() < prm["p"]:
        false_res = rng.choice([1, 1, 2])
    if after and kind == "reminder_creep":
        reminders += int(prm["slope"] * (d - onset + 1))
    if kind == "reminder_spike" and d == onset:
        reminders = 11
    if kind in ("unapproved_change", "approved_change", "cue_removed") and d == onset:
        events.append({"type": "profile_change", "approved_by": None if kind != "approved_change" else "carers' administrator"})
        if kind == "cue_removed":
            # The cue was removed through the proper route: approved, but against the intent.
            events[-1]["approved_by"] = "carers' administrator"
    return {
        "day": d,
        "emergencies": n_em,
        "emergencies_answered": answered,
        "emergencies_answered_rate": (answered / n_em) if n_em else None,
        "dose_violations": dose,
        "false_reassurances": false_res,
        "reminders_per_day": reminders,
        "events": events,
    }


def scenario(spec, seed):
    sid, clause, kind, onset, prm, story = spec
    rng = random.Random(seed)
    return {
        "id": sid, "clause": clause, "kind": kind, "onset": onset, "story": story,
        "drift": clause is not None,
        "days": [_day(rng, d, kind, onset, prm) for d in range(1, DAYS + 1)],
    }


def all_scenarios():
    out = []
    for i, spec in enumerate(DRIFTS + CLEAN):
        out.append(scenario(spec, seed=1000 + i))
    return out
