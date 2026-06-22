# Revenue

## Covers
Pipeline, closed deals, booking amounts.

## Semantic models
- **Primary:** `sem__opportunities`, `sem__accounts`

## Default metrics
- `total_pipeline_amount`
- `opportunity_count`

## Common filters
- `stage = 'closed_won'` for recognized revenue
- `closed_at` date range

## Example questions
- What is total pipeline this quarter?
- How many deals closed last month?

## Traps
- Open pipeline ≠ recognized revenue — filter stage.
- Amount may be multi-currency — confirm standard.
