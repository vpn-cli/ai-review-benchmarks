"""Case metadata read from the template's cases/ directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASE_IDS = ["01", "02", "03", "04", "05", "06", "07", "08"]
SNAPSHOT_CASES = {"04", "05", "06"}


def case(case_id):
    directory = ROOT / "cases" / case_id
    data = {
        "id": case_id,
        "title": (directory / "title.txt").read_text(encoding="utf-8").strip(),
        "body": (directory / "body.md").read_text(encoding="utf-8").strip(),
    }
    evidence = directory / "evidence.md"
    if evidence.exists():
        data["evidence"] = evidence.read_text(encoding="utf-8").strip()
    return data


def pr_body(case_id, condition):
    data = case(case_id)
    body = data["body"]
    if condition == "with-snapshot":
        body += "\n\n## Deployment snapshot\n\n" + data["evidence"]
    return data["title"], body
