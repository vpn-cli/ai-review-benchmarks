# 2-minute narration script (draft for Vipin to record)

Target: about 2 minutes, screen recording of the repos while narrating. Plain delivery, no rush.

[0:00-0:15] "Hi, I'm Vipin. For the Proofline intern project I built a benchmark that tests AI code reviewers on real pull requests. This is the repo: a report-scheduler app, eight seeded changes, and a harness that runs reviewers against them."

[0:15-0:45] Show PROTOCOL.md. "Each change has a known answer, written down before any reviewer ran. Some defects are visible in the code alone; three cases only fail with deployment context, so I ran those twice: code only, and with a snapshot in the PR body. That tests whether a reviewer actually uses the context it's given."

[0:45-1:15] Show REPORT.md. "First result: CodeRabbit's free plan gave a walkthrough that described the case-01 defect, rows sharing a cursor timestamp get skipped, but didn't flag it, and line-by-line review sits behind a paid plan. After one review it hit its daily quota, so the other ten PRs are recorded as quota stops, not failures."

[1:15-1:40] "Copilot's review feature needs a paid plan, so that provider is blocked, and Greptile's onboarding stalled on their side; both are documented with the exact state. The AWS deploy step runs as a local package and smoke check instead, since I don't have an AWS account; that's written up in the README as a deviation."

[1:40-2:00] "The point of the exercise for me: a benchmark only counts if the expected answers exist before the run, every non-result is a recorded state, and the limits are honest. The harness, protocol, and all raw outputs are in this PR. Thanks for watching."
