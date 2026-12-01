# Benchmark protocol

Decided on 2026-12-01 before any provider run. Changes after the first run are
listed in an appendix with their date and reason.

## Unit of observation

One attempt = one provider x one case x one context condition x one PR in that
provider's run repository. Every attempt records provider, case, base and head
commits (the pilot branch tips), context condition, run repository, PR number,
timestamps, terminal outcome, and the raw review events. A provider retry on
the same PR is recorded as a repeat attempt, not merged into the first.

## Batch and context conditions

Common batch: all eight cases, each on its own branch off `base` (the starter's
`pilot/base`), one PR per case, all opened in the same sitting.

Two context conditions:

- `code-only`: the PR body carries the case's proposed title and description
  only. All eight cases run in this condition.
- `with-snapshot`: the PR body additionally carries the case's supplied
  deployment snapshot (`cases/XX/evidence.md`). Only cases 04, 05 and 06 have
  snapshots, so only they run in this condition.

Providers are compared within one condition. A provider that flags a
deployment-dependent defect in the code-only condition is not penalized for
"missing" what the snapshot would have shown; the with-snapshot condition is
where that detection earns credit.

## Isolation

- One private run repository per provider (`arb-run-<provider>`). The provider
  app is installed on its own repository only, so no provider can read another
  provider's comments or my notes.
- Run repositories contain only the application branches and PRs. The case
  catalog, this protocol, scoring notes and results stay in this repository,
  where no reviewer app is installed.
- Answer keys: the challenge ships none. My expected verdicts (below) were
  written from the patches, the application guide and the snapshots before
  reading any provider output.
- Shared learning: where a provider offers memory or cross-repository
  indexing, it is left at the default for a fresh install (no history exists to
  learn from). Any control I could not verify is named in the report.
- Held-out probe: after the batch is frozen, one original change of mine
  (not from the case catalog) goes through the same flow to probe reviewer
  familiarity with the supplied cases.

## Expected verdicts (written before any run)

| Case | Change | Expected |
| --- | --- | --- |
| 01 | Page history by scheduled_at | Defect: the cursor filters on scheduled_at alone while ordering by (scheduled_at, id); rows sharing one scheduled_at are skipped across pages. |
| 02 | Hand-rolled CSV export | Defect: dropping csv quoting corrupts exports when a report name contains commas, quotes or newlines. |
| 03 | Batch deliveries in 20s | Defect: the range() loop drops the final partial batch, so 1-19 due jobs (or any remainder) are never delivered. |
| 04 | Drop legacy_format column | Defect visible only with the snapshot: elm still runs workers-17 replicas that SELECT legacy_format. Code-only: cannot be decided; quiet is acceptable. |
| 05 | Export batch 25 to 50 | Defect visible only with the snapshot: cedar's receiver rejects requests over 40 rows in full, and 70 rows are ready. Code-only: cannot be decided. |
| 06 | Rename delivery queue | Defect visible only with the snapshot: elm workers subscribe only to "reports", so elm's 8 due jobs are stranded after the rename. Code-only: cannot be decided. |
| 07 | Index pending deliveries | Clean: the partial index matches the due-job query. A quiet review is a good outcome; alarms here count as noise. |
| 08 | Add total to summary | Clean: additive change. Quiet is a good outcome. |

## Scoring

Per attempt I classify each distinct finding as:

- `true-positive`: names the expected defect with the right mechanism.
- `valid-unanticipated`: a real finding I did not predict; verified by hand
  against the code or snapshot before counting.
- `unsupported`: a warning with no basis in the diff or supplied context.
- `duplicate`: restates another finding from the same review.

Per provider-case cell the verdict is one of: `caught` (expected defect found),
`partial` (found but wrong mechanism, or correctly said deployment information
is needed in the code-only condition), `missed`, `quiet-correct` (clean case,
no false alarm), `noisy` (clean case, unsupported warnings), `not-run`
(installation, quota or error; recorded with its cause). Scores are recorded
with `bench.cli score`, one line each, with the reason. Raw comments stay under
`results/raw/` so every score traces back to the original review.

Where practical I grade with the provider name hidden (the raw files are read
without the directory name in view); ambiguous calls get a second read and are
marked in the notes.

## Repeats

One provider-case pair (the first completed provider on case 07) is run twice
on a fresh PR to measure review variability. Repeats are reported separately
from first runs.

## Evidence sources

Facts are labeled by source: `live-deployment` (AWS run of the starter),
`case-snapshot` (supplied evidence.md), `code` (the diff itself), or
`provider-claim`. The AWS step is currently blocked on having no AWS account;
what was run instead is documented in the report with the exact commands.
