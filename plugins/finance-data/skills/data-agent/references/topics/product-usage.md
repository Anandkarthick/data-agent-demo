# Product usage

## Covers
Feature adoption, event volumes, engagement depth.

## Semantic models
- **Primary:** `sem__events`
- **Join:** `sem__users` for attributes

## Default metrics
- `event_count`
- `active_users`

## Common filters
- `event_name`
- `event_at` date range

## Example questions
- How many times was feature X used yesterday?
- How many unique users used feature X?

## Traps
- `event_count` ≠ unique users — use `count(distinct user_id)` for actors.
- Always bound date range on high-volume event tables.
