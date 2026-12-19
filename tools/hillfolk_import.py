"""Builds systems/hillfolk/hillfolk.json from the DramaSystem SRD.

    python3 -I tools/hillfolk_import.py DramaSystemCC.doc systems/hillfolk/hillfolk.json

The SRD is the Creative Commons edition from Pelgrane Press,
https://www.pelgranepress.com/wp-content/uploads/2013/09/DramaSystemCC.doc
(CC BY 3.0, see systems/hillfolk/LICENSE-hillfolk.md). Takes the seven
standard action types and the rules for a custom action type, word for word.
The .doc is Word 97 with its text stored as cp1252, so the text is read
straight from the file's bytes.
"""

import json
import sys

DOC = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Hillfolk"

data = open(DOC, "rb").read()
start = data.find(b"Enduring: You resist")
end = data.find(b"Descriptors distinguish", start)
if start < 0 or end < 0:
    raise SystemExit("action types not found in " + DOC)
lines = [line.strip() for line in data[start:end].decode("cp1252").replace("’", "'").split("\r") if line.strip()]

STANDARD = ["Enduring", "Fighting", "Knowing", "Making", "Moving", "Sneaking", "Talking"]


def item(name, description, kind, overlaps=""):
    return {
        "type": "Action types",
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"hfActionType": {"Details": {"Kind": kind, "Overlaps": overlaps}}}}],
    }


entities = []
for name in STANDARD:
    line = next(l for l in lines if l.startswith(name + ": "))
    entities.append(item(name, line[len(name) + 2:].strip(), "Standard"))

custom = lines[lines.index("Custom Action Types") + 1:lines.index("How You Do It")]
how = lines[lines.index("How You Do It") + 1:]
entities.append(item("Custom action type", "\n\n".join(custom + ["**How you do it.** " + how[0]]), "Custom", "Any, when the action fits the specialty"))

library = {
    "name": "Hillfolk",
    "description": "The seven standard action types and the custom action type from the DramaSystem SRD by Robin D. Laws and Pelgrane Press, licensed under CC BY 3.0 (http://creativecommons.org/licenses/by/3.0/). Text unchanged apart from typographic apostrophes.",
    "url": "/systems/hillfolk/hillfolk.json",
    "gamemaster": "",
    "entities": entities,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(len(entities), "action types")
