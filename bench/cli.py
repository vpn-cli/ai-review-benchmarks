"""Run, collect, score and report the AI reviewer comparison.

Commands act on one provider at a time so partial runs still overlap on the
same batch. State lives in results/ as plain JSON and JSONL so an interrupted
run can resume exactly where it stopped.
"""
import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

from . import cases as case_mod
from . import gh, providers

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
ATTEMPTS = RESULTS / "attempts.jsonl"
SCORES = RESULTS / "scores.jsonl"
BASE_BRANCH = "base"


def run_file(provider):
    return RESULTS / "runs" / f"{provider}.json"


def sh(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def push(repo, refspecs):
    url = f"https://x-access-token:{gh.token()}@github.com/{gh.OWNER}/{repo}.git"
    sh("git", "push", "--force-with-lease", url, *refspecs)


def init_run(args):
    provider = providers.get(args.provider)
    repo = provider["repo"]
    existing = gh.api("GET", f"/repos/{gh.OWNER}/{repo}", raw=True) if repo_exists(repo) else None
    if not existing:
        gh.api("POST", "/user/repos", {
            "name": repo,
            "private": True,
            "description": f"AI reviewer benchmark run repo for {args.provider}. Part of an application exercise; not a product fork.",
            "has_issues": True,
            "has_projects": False,
            "has_wiki": False,
        })
        print(f"created {repo}")
    refspecs = [f"pilot/base:refs/heads/{BASE_BRANCH}"]
    refspecs += [f"pilot/{cid}:refs/heads/case-{cid}" for cid in case_mod.CASE_IDS]
    refspecs += [f"pilot/{cid}:refs/heads/case-{cid}-snap" for cid in sorted(case_mod.SNAPSHOT_CASES)]
    push(repo, refspecs)
    state = {"repo": repo, "prs": {}}
    if run_file(args.provider).exists():
        state = json.loads(run_file(args.provider).read_text())
    for cid in case_mod.CASE_IDS:
        for branch, condition in ((f"case-{cid}", "code-only"),
                                  (f"case-{cid}-snap", "with-snapshot")):
            if condition == "with-snapshot" and cid not in case_mod.SNAPSHOT_CASES:
                continue
            key = f"{cid}:{condition}"
            if key in state["prs"]:
                continue
            title, body = case_mod.pr_body(cid, condition)
            pr = gh.api("POST", f"/repos/{gh.OWNER}/{repo}/pulls", {
                "title": title, "head": branch, "base": BASE_BRANCH, "body": body,
            })
            state["prs"][key] = {"number": pr["number"], "branch": branch, "condition": condition}
            print(f"{key}: PR #{pr['number']}")
    run_file(args.provider).write_text(json.dumps(state, indent=2) + "\n")
    providers.update(args.provider, status="run-open")


def repo_exists(repo):
    import urllib.request, urllib.error
    req = urllib.request.Request(f"{gh.API}/repos/{gh.OWNER}/{repo}",
                                 headers={"Authorization": "Bearer " + gh.token(),
                                          "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(req)
        return True
    except urllib.error.HTTPError:
        return False


def collect(args):
    provider = providers.get(args.provider)
    state = json.loads(run_file(args.provider).read_text())
    bots = set(provider["bot_logins"])
    repo = state["repo"]
    new = 0
    for key, pr in sorted(state["prs"].items()):
        number = pr["number"]
        raw_dir = RESULTS / "raw" / args.provider / key.replace(":", "-")
        raw_dir.mkdir(parents=True, exist_ok=True)
        events = []
        for kind, path in (("review", f"/repos/{gh.OWNER}/{repo}/pulls/{number}/reviews"),
                           ("review_comment", f"/repos/{gh.OWNER}/{repo}/pulls/{number}/comments"),
                           ("issue_comment", f"/repos/{gh.OWNER}/{repo}/issues/{number}/comments")):
            for item in gh.api("GET", path) or []:
                events.append({"kind": kind, "user": (item.get("user") or {}).get("login"),
                               "at": item.get("submitted_at") or item.get("created_at"),
                               "body": item.get("body", "")})
        (raw_dir / "events.json").write_text(json.dumps(events, indent=2) + "\n")
        bot_events = sorted((e for e in events if e["user"] in bots and e["body"].strip()),
                            key=lambda e: e["at"] or "")
        quota = any(("review limit reached" in e["body"].lower() or "rate limited" in e["body"].lower())
                    for e in bot_events)
        record = {
            "provider": args.provider, "case": key.split(":")[0], "condition": pr["condition"],
            "repo": repo, "pr": number, "collected_at": now(),
                        "event_count": len(events),
            "outcome": "quota_stop" if quota else ("completed" if bot_events else "no_review_yet"),
            "first_response_at": bot_events[0]["at"] if bot_events else None,
            "raw_path": str(raw_dir.relative_to(ROOT)),
        }
        if bot_events:
            record["first_response_by"] = bot_events[0]["user"]
            record["first_response_excerpt"] = bot_events[0]["body"][:500]
        append_jsonl(ATTEMPTS, record)
        new += 1
    print(f"collected {new} attempt records for {args.provider}")


def status(args):
    providers_data = providers.load()
    attempts = read_jsonl(ATTEMPTS)
    latest = {}
    for a in attempts:
        latest[(a["provider"], a["case"], a["condition"])] = a["outcome"]
    header = ["provider"] + case_mod.CASE_IDS + [f"{c}-snap" for c in sorted(case_mod.SNAPSHOT_CASES)]
    print("\t".join(header))
    for name, p in sorted(providers_data.items()):
        row = [f"{name} ({p['status']})"]
        for cid in case_mod.CASE_IDS:
            row.append(latest.get((name, cid, "code-only"), "-"))
        for cid in sorted(case_mod.SNAPSHOT_CASES):
            row.append(latest.get((name, cid, "with-snapshot"), "-"))
        print("\t".join(row))


def score(args):
    record = {
        "provider": args.provider, "case": args.case, "condition": args.condition,
        "verdict": args.verdict, "notes": args.notes, "scored_at": now(), "scorer": "vpn-cli",
    }
    append_jsonl(SCORES, record)
    print(f"scored {args.provider} {args.case} {args.condition}: {args.verdict}")


def report(args):
    attempts = read_jsonl(ATTEMPTS)
    scores = read_jsonl(SCORES)
    providers_data = providers.load()
    attempted = sorted({a["provider"] for a in attempts})
    completed = [a for a in attempts if a["outcome"] == "completed"]
    completed_pairs = {(a["provider"], a["case"], a["condition"]) for a in completed}
    lines = ["# AI review benchmark: report", ""]
    lines += ["## Denominators", "",
              f"- Distinct providers attempted: {len(attempted)} ({', '.join(attempted)})",
              f"- Distinct cases: {len(case_mod.CASE_IDS)} (8 changes, one application)",
              f"- Provider-case observations recorded: {len(attempts)}",
              f"- Completed first responses captured: {len(completed_pairs)}",
              f"- Scored attempts: {len(scores)}", ""]
    lines += ["## Provider by case (latest outcome per cell)", ""]
    latest = {}
    for a in attempts:
        latest[(a["provider"], a["case"], a["condition"])] = a["outcome"]
    cols = case_mod.CASE_IDS + [f"{c}s" for c in sorted(case_mod.SNAPSHOT_CASES)]
    lines.append("| provider | " + " | ".join(cols) + " |")
    lines.append("| --- | " + " | ".join(["---"] * len(cols)) + " |")
    for name in attempted:
        cells = [latest.get((name, c, "code-only"), "-") for c in case_mod.CASE_IDS]
        cells += [latest.get((name, c, "with-snapshot"), "-") for c in sorted(case_mod.SNAPSHOT_CASES)]
        lines.append("| " + name + " | " + " | ".join(cells) + " |")
    lines += ["", "## Scores", ""]
    for s in scores:
        lines.append(f"- {s['provider']} case {s['case']} ({s['condition']}): **{s['verdict']}** - {s['notes']}")
    (ROOT / "REPORT.md").write_text("\n".join(lines) + "\n")
    print("wrote REPORT.md")


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def append_jsonl(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(json.dumps(record) + "\n")


def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init-run", help="create the provider run repo, push branches, open PRs")
    p.add_argument("provider")
    p = sub.add_parser("collect", help="capture the first bot response per PR")
    p.add_argument("provider")
    p = sub.add_parser("status", help="provider by case outcome table")
    p = sub.add_parser("score", help="record a scoring decision with its reason")
    p.add_argument("provider")
    p.add_argument("case")
    p.add_argument("condition", choices=["code-only", "with-snapshot"])
    p.add_argument("verdict")
    p.add_argument("--notes", required=True)
    p = sub.add_parser("report", help="write REPORT.md from attempts and scores")
    args = parser.parse_args()
    {"init-run": init_run, "collect": collect, "status": status,
     "score": score, "report": report}[args.command](args)


if __name__ == "__main__":
    main()
