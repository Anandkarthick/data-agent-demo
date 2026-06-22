# Template: data extract checklist

Data extracts require **A or B** confidence. Block delivery at C or below.

## Pre-delivery checklist

- [ ] Business term resolved in dictionary
- [ ] Query built from semantic model or approved mart
- [ ] Grain documented; counts use distinct keys
- [ ] Required filters and gotchas applied
- [ ] Scope (tenant / account / user) explicit
- [ ] **Confidence grade computed** (see `../rules.md`)
- [ ] Grade is **A or B** — if C or below, stop and request validation

## Delivery block

| Grade | Action |
|-------|--------|
| A or B | May deliver extract with badge and data-as-of |
| C | **Block** — explain gaps; offer validation steps |
| D | **Block** — directional preview only, no file handoff |
| F | **Block** — cannot build reliable extract |

## Extract header (include in delivery note)

```
Extract: {description}
Rows: {approx count}
Grain: {one row per what}
Filters: {summary}
Data as of: {timestamp}
Confidence: {visual} **{Grade} ({score}%)** — {reason}
```

### Dummy example

Extract: Active users by region for Q2 2026
Rows: ~45,000
Grain: one row per user per region (deduped to latest region)
Filters: activity flag true; calendar Q2 2026
Data as of: 2026-06-20
Confidence: 🟢 **A (97%)** — semantic model, verified filters, extract scope confirmed
