# Template: summary / pulse answer

Use for dashboards, weekly pulses, or multi-metric snapshots.

```
**Scope:** {population and time window}

### Headline metrics

1. **{Metric A}:** {value} ({direction} {pct change})
   - {visual} **{Grade} ({score}%)** — {reason}

2. **{Metric B}:** {value} ({direction} {pct change})
   - {visual} **{Grade} ({score}%)** — {reason}

### Notable movements
- {flag anything unusual or worth drilling into}

**Overall confidence:** {visual} **{Grade} ({score}%)** — lowest metric is {name}

**Data as of:** {timestamp}

**Drill-down suggestions:** {1–2 follow-up questions the user can ask}
```

### Dummy example

**Scope:** All accounts, last 7 days vs prior 7 days.

### Headline metrics

1. **Active users:** 12,400 (+8% WoW)
   - 🟢 **A (99%)** — semantic model and verified filters

2. **Conversion rate:** 3.2% (−0.4 pp WoW)
   - 🔵 **B (91%)** — denominator has one known caveat

### Notable movements
- Conversion dipped while active users rose — may be a denominator timing effect.

**Overall confidence:** 🔵 **B (91%)** — lowest metric is conversion rate

**Data as of:** 2026-06-20

**Drill-down suggestions:** "Break down conversion by segment" or "Show active users by cohort."
