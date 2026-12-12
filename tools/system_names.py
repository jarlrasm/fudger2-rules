import json
import re
import sys
from pathlib import Path

from system_features import source

SYSTEM_BLOCK = re.compile(r'(?m)^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*system\b')


def identifier(root, location):
    found = SYSTEM_BLOCK.findall(source(root, location))
    return found[-1] if found else None


def all_names(root):
    catalogue = json.loads((root / "rules.json").read_text(encoding="utf-8"))
    entries = catalogue.get("rules", [])
    pairs = [(identifier(root, entry["location"]), entry["name"]) for entry in entries]
    by_identifier = {key: name for key, name in reversed(pairs) if key}
    by_location = {entry["location"]: entry["name"] for entry in entries if entry.get("location")}
    return {**by_location, **by_identifier}


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "systems"
    print(json.dumps(all_names(root), separators=(",", ":"), sort_keys=True))
