# Template: investigation conclusion

Grade the **conclusion**, not only the supporting query.

```
**Conclusion:** {direct answer to the investigation question}

**Evidence:**
- {finding 1 with source}
- {finding 2 with source}

**Caveats:** {what could change the conclusion}

**Confidence:** {visual} **{Grade} ({score}%)** — {reason}

**To raise confidence:** {specific validation step if below A}
```

### Dummy example

**Conclusion:** The week-over-week drop in conversion is likely driven by a campaign pause, not a product regression.

**Evidence:**
- Conversion fell 0.4 pp in the same week traffic mix shifted toward organic (semantic model: events + users).
- No corresponding drop in activation or retention for the same cohort.

**Caveats:** Campaign spend data was not joined; conclusion is correlational.

**Confidence:** 🟡 **C (78%)** — one filter assumed; external spend not in warehouse

**To raise confidence:** Confirm campaign calendar with marketing ops or add spend dimension to semantic model.
