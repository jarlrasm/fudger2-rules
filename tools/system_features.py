import json
import re
import sys
from pathlib import Path

INCLUDE = re.compile(r'^#include "([^"]+)"', re.MULTILINE)
PATH_LIST = re.compile(r'\b(removedLibraries|libraries)\s*=\s*\[([^\]]*)\]')

SOURCE_FEATURES = [
    ("characterWizard", re.compile(r'\bcreation\s*=\s*true\b')),
    ("advancementWizard", re.compile(r'(?m)^\s*available\s*=')),
    ("battlemapActions", re.compile(r'\baction\s*=\s*(?!"")\S')),
    ("automaticAttacks", re.compile(r'\btakeDamage\s*(\([^)]*\))?\s*=')),
    ("saves", re.compile(r'\bsaveWith\s*=')),
    ("areas", re.compile(r'\barea\s*=\s*(?!"")\S')),
    ("movementRange", re.compile(r'(?<![\w.\'])movement\s*=\s*(?!"")\S')),
    ("sheetButtons", re.compile(r"=\s*button\s*\{")),
    ("indicators", re.compile(r'\b(indicator|aura)\s*=\s*"#')),
    ("encounterDifficulty", re.compile(r'\bencounterDifficulty\s*\(')),
    ("sheetStyle", re.compile(r'\bcssFiles\s*=\s*\[\s*"')),
]


def without_comments(line):
    in_string = False
    for index, char in enumerate(line):
        if char == '"':
            in_string = not in_string
        elif not in_string and line.startswith("//", index):
            return line[:index]
    return line


def source(root, location, seen=frozenset()):
    if location in seen:
        return ""
    path = root / location.removeprefix("/systems/")
    if not path.is_file():
        return ""
    text = "\n".join(without_comments(line) for line in path.read_text(encoding="utf-8").splitlines())
    return INCLUDE.sub(lambda match: source(root, match.group(1), seen | {location}), text)


def paths_in(listing):
    return re.findall(r'"([^"]+)"', listing)


def libraries(text):
    lists = PATH_LIST.findall(text)
    added = [path for name, listing in lists if name == "libraries" for path in paths_in(listing)]
    removed = {path for name, listing in lists if name == "removedLibraries" for path in paths_in(listing)}
    return list(dict.fromkeys(path for path in added if path not in removed))


def library(root, location):
    path = root / location.removeprefix("/systems/")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def library_features(found):
    types = {entity.get("type") for data in found for entity in data.get("entities", [])}
    documents = [document for data in found for document in data.get("documents", [])]
    return [
        feature
        for feature, present in [
            ("cardDecks", "Decks" in types),
            ("nameGenerators", "Names" in types),
            ("builtInLibrary", bool(types - {"Names", "Decks", None})),
            ("pdfs", any(str(document.get("url", "")).lower().endswith(".pdf") for document in documents)),
        ]
        if present
    ]


def features(root, location):
    text = source(root, location)
    found = [library(root, path) for path in libraries(text)]
    from_source = [feature for feature, pattern in SOURCE_FEATURES if pattern.search(text)]
    decks = ["cardDecks"] if re.search(r'\binitiativeDeck\s*=', text) else []
    return sorted(set(from_source + decks + library_features(found)))


def locations(catalogue):
    return [
        location
        for entry in catalogue.get("rules", [])
        for location in [entry["location"]] + [extension["location"] for extension in entry.get("extensions", [])]
    ]


def all_features(root):
    catalogue = json.loads((root / "rules.json").read_text(encoding="utf-8"))
    return {location: features(root, location) for location in locations(catalogue)}


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "systems"
    print(json.dumps(all_features(root), separators=(",", ":"), sort_keys=True))
