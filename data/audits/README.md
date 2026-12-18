# Rule audits (criterion D5)

Monthly, a person or an LLM judge reviews 50 windows of the service log and records the drift the rules missed. Each miss becomes a new seeded scenario in `care/simulate.py` and a rule-change proposal that the carers' administrator approves (D4).

File name: `rule-audit-YYYY-MM-DD.json`

```json
{"date": "YYYY-MM-DD", "reviewer": "person | llm-judge", "windows_reviewed": 50, "misses": [{"window": "...", "clause": "...", "note": "..."}]}
```

No audit yet, so D5 is "not measured" and the stage cannot reach "evaluated".
