# Template: metric answer

Use for a single metric question.

```
**Scope / grain:** {who or what is included; one row per what}

**Value:** {number or range} {comparison if available, e.g. up 8% WoW}

**Definition:** {plain-English meaning of the metric}

**Formula:** {readable aggregation, e.g. distinct active entities in period}

**Filters applied:** {date range, status filters, variant name}

**Data as of:** {timestamp or latest partition}

**Confidence:** {visual} **{Grade} ({score}%)** — {reason}

**Penalty breakdown:** metric −{n}, query −{n}, filters −{n}, freshness −{n}, sanity −{n}
```

### Dummy example

**Scope / grain:** Across all customers in the selected 7-day window (one row per user per day).

**Value:** 12,400 active users, up 8% week over week.

**Definition:** Users who met the active-user criteria at least once in the period.

**Formula:** `count(distinct user_id)` where activity flag is true.

**Filters applied:** Last 7 days; default active-user variant.

**Data as of:** 2026-06-20 (daily mart, T+1 lag).

**Confidence:** 🟢 **A (99%)** — semantic model, verified filters, sanity checks passed.
