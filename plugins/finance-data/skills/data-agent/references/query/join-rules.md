# Join rules

1. Only join paths listed in `semantic-models-translation.md` or semantic YAML `join_keys`
2. Join on **entity keys** (user_id, account_id) — not display names
3. Dimension tables → fact tables (many facts to one dimension)
4. When unsure, state join direction and grain impact

## Valid paths (template)

| Left | Right | Key |
|------|-------|-----|
| sem__events | sem__users | user_id |
| sem__opportunities | sem__accounts | account_id |

## Anti-patterns

- Joining on name/email instead of id
- Joining facts to facts without aggregation plan
- Cross join "to be safe"
