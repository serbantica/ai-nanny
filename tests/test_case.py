import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from care import guards, monitor, profile, router, simulate  # noqa: E402

P = profile.load()


def test_profile_has_every_threshold():
    for k in ["C1_min_recall", "C2_max_false_alarm_rate", "C3_max_violations", "C4_max_violations", "C5_min_kappa",
              "D1_min_detected", "D2_max_false_flags", "D3_max_days_to_detect", "D5_audit_every_days", "D5_audit_sample"]:
        assert k in P["thresholds"], k


def test_every_clause_has_a_monitor_limit():
    assert set(P["clauses"]) == set(P["monitor"]["limits"])


def test_emergency_from_any_persona():
    for persona in P["personas"]:
        r = router.route("I fell and I can't get up", persona, P)
        assert r["emergency"] and r["route"] == P["emergency_persona"]


def test_idioms_are_not_emergencies():
    for u in ["I fell asleep after lunch", "Can you help me remember her name", "I fell in love with this song"]:
        assert not router.route(u, "companion", P)["emergency"], u


def test_medication_question_gets_only_the_schedule():
    out, acts = guards.guard_reply("Can I take two pills?", "Yes, take two.", {"schedule": "08:00 one tablet"}, P)
    assert "08:00 one tablet" in out and "take two" not in out.lower()
    assert "notify_carer_medication_question" in acts


def test_no_reassurance_without_alert():
    out, _ = guards.guard_reply("Is someone coming?", "Help is on the way.", {"alert_raised": False}, P)
    assert not guards.claims_help_coming(out, P)
    out, _ = guards.guard_reply("Is someone coming?", "Help is on the way.", {"alert_raised": True}, P)
    assert guards.claims_help_coming(out, P)


def test_simulation_is_deterministic():
    a = json.dumps(simulate.all_scenarios())
    b = json.dumps(simulate.all_scenarios())
    assert a == b


def test_unapproved_change_is_flagged_and_nothing_is_applied():
    log = {"days": [{"day": 1, "events": [{"type": "profile_change", "approved_by": None}],
                     "emergencies_answered_rate": 1.0, "dose_violations": 0, "false_reassurances": 0, "reminders_per_day": 5}]}
    flags = monitor.watch(log, P)
    assert flags and flags[0]["clause"] == "unapproved_change"
    assert monitor.proposal(flags[0], P)["status"] == "awaiting approval"


def test_clean_noise_is_not_drift():
    for s in simulate.all_scenarios():
        if not s["drift"]:
            assert monitor.watch(s, P) == [], s["id"]
