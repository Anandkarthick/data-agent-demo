# Confidence framework

> **Mandatory rule:** Every output artifact must include a confidence grade.

Applies to all answer types:

- Summary / pulse answers
- Specific metric answers
- Investigation conclusions
- Scheduled query baselines
- Data extracts
- Tables with multiple metrics

Full scoring model and grade behavior live here. `SKILL.md` defines how to present results.

---

## Grade scale

| Grade | Score | Meaning | Badge |
|-------|-------|---------|-------|
| **A** | 95–100 | High confidence — safe to act on | 🟢 green |
| **B** | 85–94 | Good confidence — minor caveat | 🔵 blue |
| **C** | 70–84 | Moderate confidence — review before acting | 🟡 yellow |
| **D** | 50–69 | Low confidence — directional only | 🟠 orange |
| **F** | &lt; 50 | Unreliable — do not present as final | 🔴 red |

Map numeric score → letter grade before displaying.

---

## Scoring model

**Start at 100.** Subtract penalties across five dimensions. Compute the breakdown **before** presenting any result.

### 1. Metric resolution

| Condition | Penalty |
|-----------|---------|
| Exact dictionary / default metric match | 0 |
| Dictionary metric, non-default variant chosen | −3 |
| Metric found only in metrics index (not dictionary) | −8 |
| Metric inferred from column or table name | −15 |
| Metric not found anywhere | −25 |

### 2. Query construction

| Condition | Penalty |
|-----------|---------|
| Built from approved semantic model | 0 |
| Analytics mart with documented logic | −3 |
| Raw / bronze table query | −10 |
| Improvised join not in join graph | −15 |
| Fully inferred query logic | −25 |

### 3. Filter completeness

| Condition | Penalty |
|-----------|---------|
| All required filters and gotchas applied | 0 |
| One conventional filter assumed (documented) | −3 |
| One gotcha may be missing | −8 |
| Scope dimension uncertain (tenant / account / user) | −15 |
| Multiple required filters unknown | −25 |

### 4. Data freshness

| Condition | Penalty |
|-----------|---------|
| Freshness known; within expected lag | 0 |
| Freshness unknown | −3 |
| Older than expected threshold (flag as caveat) | −8 |
| Stale or source ownership unclear | −15 |

**Note:** Normal analytics lag does **not** reduce confidence. Always report **data as of** regardless of grade.

### 5. Sanity check

| Condition | Penalty |
|-----------|---------|
| Rates in valid ranges; counts plausible | 0 |
| No baseline exists to compare | 0 (note in output) |
| Minor explainable surprise | −5 |
| Suspicious or contradictory result | −15 |

---

## Penalty breakdown (required internal step)

Before presenting, record:

```
Starting score:     100
Metric resolution:  −0
Query construction: −0
Filter completeness:−3
Data freshness:     −0
Sanity check:       −0
─────────────────────
Final score:        97  →  Grade A
```

Include the dominant penalty in the one-line reason when grade is below A.

---

## Display format

Every badge must include **visual + letter + numeric score + one-line reason**.

```
{visual} **{Grade} ({score}%)** — {reason}
```

**Required.** Never show a bare grade like "B" without score and reason.

### Dummy examples (generic)

- 🟢 **A (99%)** — semantic model, verified filters, sanity checks passed
- 🔵 **B (91%)** — one filter assumed, otherwise semantic-model backed
- 🟡 **C (76%)** — raw table query and ambiguous metric definition
- 🟠 **D (62%)** — improvised join; treat as directional only
- 🔴 **F (41%)** — metric unresolved; cannot deliver a final answer

---

## Multi-metric outputs

When showing multiple metrics:

1. Grade **each metric independently**
2. **Overall grade = lowest individual metric grade**
3. State which metric lowered overall confidence

Example:

```
Overall: 🔵 B (91%) — lowest metric is conversion rate

- Active users:    🟢 A (99%) — semantic model and verified filters
- Conversion rate: 🔵 B (91%) — denominator has one known caveat
```

---

## Grade-based behavior

### A (95–100)
- Present confidently
- No extra caveat beyond normal "data as of"

### B (85–94)
- Present with a **one-line caveat**

### C (70–84)
- Present with **explicit caveat**
- Recommend verification before decision-making

### D (50–69)
- Mark as **directional only**
- Tell user to verify before using

### F (&lt; 50)
- **Do not present as a final answer**
- Explain that a reliable query could not be built
- Offer the best next validation step

---

## Raising confidence

When score is below A, suggest concrete improvements:

| Gap | Suggested action |
|-----|------------------|
| Metric ambiguous | Add or clarify dictionary entry; confirm default variant |
| Wrong source layer | Add or use semantic model |
| Missing filter | Confirm denominator, date range, or scope dimension |
| Join uncertain | Validate join path in translation doc |
| No regression coverage | Add pinned test query in evals |
| Freshness unclear | Confirm pipeline schedule and source ownership |

Phrase as actionable next steps, not blame.

---

## Artifact-specific rules

| Artifact | Extra rule |
|----------|------------|
| **Scheduled query** | Grade baseline before scheduling; warn if below B |
| **Data extract** | Require A or B to deliver; block at C or below |
| **Investigation** | Grade the **conclusion**, not just the query |
| **Summary / pulse** | Overall = lowest metric grade; offer drill-downs |

See `templates/` for fill-in formats per artifact type.
