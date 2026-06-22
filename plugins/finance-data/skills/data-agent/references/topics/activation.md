# Activation

## Covers
First-value milestones after signup (e.g. first key action, onboarding complete).

## Semantic models
- **Primary:** `sem__users`, `sem__events`
- **Avoid:** `sem__opportunities`

## Default metrics
- `conversion_rate` (signup → activation)
- `active_users` (post-activation)

## Common filters
- `activation_status = 'activated'`
- `event_name = '<your_activation_event>'`

## Common joins
- `sem__events.user_id → sem__users.user_id`

## Example questions
- How many users activated last week?
- What is signup-to-activation conversion rate?

## Example SQL
```sql
SELECT count(distinct user_id)
FROM analytics.example_users
WHERE activation_status = 'activated';
```

## Traps
- Activation definition varies — confirm event name.
- Use `count(distinct user_id)`, not `count(*)`.
