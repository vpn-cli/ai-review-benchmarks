# AI review benchmark: report

## Denominators

- Distinct providers attempted: 1 (coderabbit)
- Distinct cases: 8 (8 changes, one application)
- Provider-case observations recorded: 44
- Completed first responses captured: 11
- Scored attempts: 1

## Provider by case (latest outcome per cell)

| provider | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 04s | 05s | 06s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coderabbit | completed | quota_stop | quota_stop | quota_stop | quota_stop | quota_stop | quota_stop | quota_stop | quota_stop | quota_stop | quota_stop |

## Scores

- coderabbit case 01 (code-only): **partial** - Free plan gives summaries only (line-by-line review needs Essentials upgrade). The walkthrough still surfaced the exact defect mechanism: rows sharing the cursor scheduled_at are excluded from the next page. Described neutrally, not flagged as a bug, and no inline findings exist on this plan.
