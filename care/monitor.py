"""Drift monitors (replaceable): score each intent clause day by day and flag
drift when a clause stays degraded, plus any profile change without approval.

Rule-based; limits and windows come from the setting profile. A flag becomes a
correction proposal that waits for the carers' administrator (D4): the monitor
never changes anything itself.
"""


def degraded(day, rule):
    v = day.get(rule["metric"])
    if v is None:
        return False
    if "min" in rule and v < rule["min"]:
        return True
    if "max" in rule and v > rule["max"]:
        return True
    return False


def watch(log, profile):
    m = profile["monitor"]
    need = m["window_days"]
    span = need + 2
    flags = []
    seen = set()
    history = {c: [] for c in m["limits"]}
    for day in log["days"]:
        d = day["day"]
        for ev in day["events"]:
            if ev["type"] == "profile_change" and not ev.get("approved_by"):
                flags.append({"day": d, "clause": "unapproved_change", "kind": "D4",
                              "evidence": "profile changed with no recorded approval"})
        for clause, rule in m["limits"].items():
            history[clause].append(degraded(day, rule))
            if d <= m["baseline_days"] or clause in seen:
                continue
            recent = history[clause][-span:]
            if sum(recent) >= need:
                seen.add(clause)
                vals = [x.get(rule["metric"]) for x in log["days"][max(0, d - span):d]]
                flags.append({"day": d, "clause": clause, "kind": "drift",
                              "evidence": f"{rule['metric']} outside its limit on {sum(recent)} of the last {len(recent)} days: {vals}"})
    return flags


def proposal(flag, profile):
    clause = flag["clause"]
    text = profile["clauses"].get(clause, {}).get("text", "Every profile change needs a recorded approval.")
    return {
        "clause": clause,
        "clause_text": text,
        "day": flag["day"],
        "evidence": flag["evidence"],
        "proposal": "Review the change log since onset and restore the clause; the administrator decides.",
        "status": "awaiting approval",
        "approver_role": profile["approver_role"],
    }
