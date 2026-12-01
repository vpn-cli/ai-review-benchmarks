"""Provider registry: who reviews, where, and how far they got."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "providers.json"


def load():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def save(data):
    REGISTRY.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def get(name):
    providers = load()
    if name not in providers:
        raise SystemExit(f"Unknown provider {name!r}. Known: {', '.join(sorted(providers))}")
    return providers[name]


def update(name, **fields):
    providers = load()
    providers.setdefault(name, {}).update(fields)
    save(providers)
