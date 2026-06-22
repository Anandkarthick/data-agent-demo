# Template: scheduled query baseline

Run **before** freezing a query on a schedule.

```
**Query purpose:** {what this recurring report answers}

**Semantic model(s):** {names}

**Baseline SQL:** {or reference to saved query}

**Pre-schedule confidence:** {visual} **{Grade} ({score}%)** — {reason}

**Schedule recommendation:**
- [ ] A or B — safe to schedule
- [ ] C — schedule only with explicit review owner
- [ ] D or F — do not schedule; fix query first

**Data as of at baseline:** {timestamp}

**Drift check:** {link to eval test id if pinned}
```

### Dummy example

**Query purpose:** Weekly active users by region.

**Semantic model(s):** `sem__users`, `sem__events`

**Pre-schedule confidence:** 🔵 **B (88%)** — semantic model; region filter assumed default

**Schedule recommendation:**
- [x] A or B — safe to schedule
- [ ] C — schedule only with explicit review owner
- [ ] D or F — do not schedule; fix query first

**Warning:** If grade drops below B during baseline review, warn the user before enabling the schedule.
