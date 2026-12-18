# Human-agreement checks for automated judges

Each check compares an automated judge with human judgment on a sample (charter §5, meta-evaluation). A falling agreement rate means the criteria are drifting from the intent, even when every score is green.

No automated judge yet: the router and the drift monitors are rule-based, so C5 does not apply. The first LLM judge (for clauses rules cannot score) starts here with a check against the owner's labels, trust threshold kappa 0.8.

| Date | Judge (model, prompt version) | Criteria judged | Sample size | Agreement rate | Trust threshold | Action taken |
|---|---|---|---|---|---|---|
