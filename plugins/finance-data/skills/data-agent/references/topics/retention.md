# Retention

## Covers
Returning usage over time — cohort survival, repeat activity.

## Semantic models
- **Primary:** `sem__users`, `sem__events`

## Default metrics
- `active_users` (rolling window variant)

## Common filters
- Date range on `event_at`
- Cohort by `created_at` month

## Example questions
- How many users were active in the last 30 days?
- What is week-4 retention for January signups?

## Traps
- Define window (7d / 30d) explicitly.
- Cohort queries need two time axes — signup period and activity period.
