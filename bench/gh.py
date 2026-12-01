"""Minimal GitHub REST client using the stdlib only."""
import json
import os
import urllib.request
import urllib.error

API = "https://api.github.com"
OWNER = "vpn-cli"


def token():
    tok = os.environ.get("GH_TOKEN")
    if not tok:
        raise SystemExit("Set GH_TOKEN (fine-grained PAT) in the environment; never commit it.")
    return tok


def api(method, path, body=None, raw=False):
    req = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Authorization": "Bearer " + token(),
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            payload = resp.read().decode()
            return payload if raw else (json.loads(payload) if payload.strip() else None)
    except urllib.error.HTTPError as err:
        detail = err.read().decode()[:400]
        raise SystemExit(f"GitHub API {method} {path} -> {err.code}: {detail}")
