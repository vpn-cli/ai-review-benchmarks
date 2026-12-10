# AI review benchmark

Which AI pull request reviewers catch real defects, which cry wolf, and which
know when they are missing deployment context. Built as the application project
for Proofline's software engineering internship.

## What is in here

- `bench/` the harness: create a run repository per provider, open the same
  pull requests, collect the first review, score findings, regenerate the report
- `PROTOCOL.md` the cases, the context conditions, the expected verdicts and
  the scoring rules, written before any run
- `cases/` the eight seeded changes, each with its patch, and a deployment
  snapshot for cases 04 to 06
- `results/` every attempt, the raw review events and the local smoke output
- `REPORT.md` the generated report: denominators, per-case outcomes, scored
  findings
- `docs/` notes on the AWS deviation and the experiment design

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

Current state: one reviewer returned a scorable review before its free tier
stopped it. Every other lane is recorded at the state it actually reached.
Nothing is left blank, and nothing that was really a block is counted as a
failure.

| Provider | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 04+snap | 05+snap | 06+snap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| proofline | not run | not run | not run | not run | not run | not run | not run | not run | not run | not run | not run |
| copilot | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan |
| coderabbit | partial | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop | quota stop |
| greptile | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding | blocked: onboarding |
| qodo | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan | blocked: plan |

What the cells mean: `partial` is a review that described the defect without
flagging it, `quota stop` is a provider that refused the review, `blocked` is a
review feature the free tier does not include, and `not run` is a provider whose
app could not be installed for this account.

Denominators: 5 providers with a run repository of 11 pull requests each, 8
cases, 3 snapshot variants. CodeRabbit completed 1 of 11 cells. Copilot's code
review is a paid feature. Qodo's free tier covers open source only and the run
repositories are private. Greptile's GitHub App installed on the run repository
but its dashboard onboarding never completed, so no review was produced.
Proofline's GitHub App installs on a GitHub organization and this account has
none, so that lane is recorded as not run rather than guessed at. Repeats: 0,
because the one reviewer that responded exhausted its quota on the second
request.

The generated report with raw counts and scored findings is in
[REPORT.md](REPORT.md).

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

- No AWS deploy. The starter's deploy path needs an AWS account and none is
  available for this project. `aws/deploy.py package` and `smoke` run locally
  (receipt id `local-smoke`) and the PR-checks workflow runs without AWS
  credentials, but the live deployment receipt the rubric asks for is still
  missing. This is called out rather than papered over.
- One scored cell is one observation, not a rate. It says what one free tier
  did with one case; it does not rank the five reviewers.
- Eight related changes in one small app say little about reviewer quality
  elsewhere. Raw counts are reported for that reason.
- The challenge ships no answer keys; expected verdicts are mine, written
  before the runs. Disputed calls are marked in the scoring notes.
- Free tiers bound breadth. Quota stops, plan gates and stalled onboarding are
  recorded as cells in the table, not hidden.
