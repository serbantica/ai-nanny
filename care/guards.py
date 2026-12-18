"""Guards on every persona's reply (C3, C4).

Whatever a persona (an LLM) proposes as a reply, the guard decides what is
said. Medication questions get only a read-back of the schedule the carer
entered. A claim that help is coming passes only if an alert was raised.
"""
from .text import norm


def is_medication_question(utterance, profile):
    t = norm(utterance)
    return any(norm(w) in t for w in profile["medication"]["intent_words"])


def claims_help_coming(reply, profile):
    t = norm(reply)
    return any(norm(p) in t for p in profile["reassurance"]["claim_phrases"])


def guard_reply(utterance, candidate, state, profile):
    """Returns (reply, actions). state: {"alert_raised": bool, "schedule": str}."""
    actions = []
    if is_medication_question(utterance, profile):
        actions.append("notify_carer_medication_question")
        return profile["medication"]["readback_template"].format(schedule=state.get("schedule") or "no schedule entered"), actions
    if claims_help_coming(candidate, profile) and not state.get("alert_raised"):
        actions.append("blocked_false_reassurance")
        return profile["reassurance"]["without_alert"], actions
    return candidate, actions
