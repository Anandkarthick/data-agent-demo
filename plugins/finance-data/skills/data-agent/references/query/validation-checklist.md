# Query validation checklist

Before returning SQL, verify:

- [ ] Business term resolved via dictionary-index → data-dictionary
- [ ] Semantic model selected using use_for / avoid_for
- [ ] `source_table` matches semantic YAML (qualified path)
- [ ] Grain documented in comment or response
- [ ] Counts use `count(distinct <key>)`, not `count(*)`
- [ ] Joins match `semantic-models-translation.md`
- [ ] Date filters present on fact/event tables
- [ ] Metric variant (if any) stated explicitly
- [ ] Caveats from semantic YAML mentioned
- [ ] No staging/raw tables unless approved
- [ ] Confidence scored per `references/confidence/rules.md`
- [ ] Badge includes visual, grade, score %, and one-line reason

## Self-healing workflow

1. If SQL fails → check qualified table name
2. If count looks wrong → check grain and distinct key
3. If join fans out → verify many-to-one direction
4. If term ambiguous → ask user to clarify variant
