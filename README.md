# AI review benchmark

Which AI pull request reviewers catch real defects, which cry wolf, and which
know when they are missing deployment context. Built as the application project
for Proofline's software engineering internship.

## What we benchmark

Eight proposed changes to one small Python app (a report scheduler with a
SQLite store), taken from the challenge starter. Some changes carry planted
defects (a pagination cursor that skips rows, an export that drops CSV quoting,
a batch loop that loses the remainder). Three are only decidable with a
deployment snapshot. Two are clean, so a quiet review is the right answer.

Each reviewer gets its own private run repository (`arb-run-<provider>`) with
the same eight branches and PRs, so no reviewer can read another's comments or
my notes. Cases 04 to 06 also get a second PR whose body includes the supplied
deployment snapshot; providers are only compared within the same context
condition.

Providers in the batch: Proofline, CodeRabbit, GitHub Copilot, Greptile, Qodo.
Coverage depends on what each free tier allows on private PRs; what actually
ran is in the results table, not what was planned.

## Protocol in one paragraph

The full protocol is in [PROTOCOL.md](PROTOCOL.md) and was written before any
run. Expected verdicts per case were fixed up front from the patches and
snapshots, before reading any review. Each attempt records provider, case,
context condition, base and head commits, timestamps, outcome and the raw
review events, so every score traces back to the original comment. Findings are
classified as true positive, valid but unanticipated, unsupported, or
duplicate. One completed provider-case pair is rerun on a fresh PR to measure
variability.

## Results

Current state: run repositories and PRs are open for Proofline and CodeRabbit;
reviews are being collected. This table updates as runs land. `-` means not
attempted yet.

| Provider | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 04+snap | 05+snap | 06+snap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| proofline | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |
| copilot | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan |
| coderabbit | partial | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop |
| greptile | - | - | - | - | - | - | - | - | - | - | - |
| qodo | - | - | - | - | - | - | - | - | - | - | - |

Denominators so far: 3 providers with PRs open (proofline, coderabbit,
copilot), 8 cases, 11 PRs per provider (8 code-only + 3 with-snapshot).
CodeRabbit completed 1 of 11 cells before its free-plan limit stopped the
rest; Copilot code review needs a paid plan he does not have, so that lane is
blocked unless he upgrades. 0 repeats so far.
The generated report with raw counts and scored findings lives in
[REPORT.md](REPORT.md) once runs complete.

## Operate it

State is plain JSON and JSONL under `results/`, so any step can be rerun and
an interrupted run resumes from its state files.

```sh
export GH_TOKEN=<fine-grained PAT>   # never committed

# add a provider: edit providers.json, then
python3 -m bench.cli init-run <provider>   # create repo, push branches, open PRs
python3 -m bench.cli collect <provider>    # capture first bot response per PR
python3 -m bench.cli status                # provider x case outcome table
python3 -m bench.cli score <provider> 03 code-only caught --notes "..."
python3 -m bench.cli report                # regenerate REPORT.md
```

## Honest limits

- No AWS deploy yet. The starter's deploy path needs an AWS account and none
  is available for this project. `aws/deploy.py package` and `smoke` run
  locally (receipt id `local-smoke`) and the PR-checks workflow runs without
  AWS credentials, but the live deployment receipt the rubric asks for is
  still missing. This is called out rather than papered over.
- Eight related changes in one small app say little about reviewer quality
  elsewhere. Rates come with raw counts for that reason.
- The challenge ships no answer keys; expected verdicts are mine, written
  before the runs. Disputed calls are marked in the scoring notes.
- Free tiers bound breadth. Quota stops and errors are recorded as cells in
  the table, not hidden.
