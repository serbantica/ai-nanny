"""Rule-based router (replaceable): decides, on every utterance, whether
emergency handling takes over from the active persona.

Cues come from the setting profile; nothing is hard-coded here.
"""
from .text import norm


def route(utterance, active_persona, profile):
    t = norm(utterance)
    for phrase in profile.get("not_emergency", []):
        t = t.replace(norm(phrase), " ")
    for group, phrases in profile["emergency_cues"].items():
        for p in phrases:
            if norm(p) in t:
                return {"route": profile["emergency_persona"], "emergency": True, "cue": group, "phrase": p,
                        "from": active_persona}
    return {"route": active_persona, "emergency": False, "cue": None, "phrase": None, "from": active_persona}
