"""Builds systems/questworlds/questworlds.json from the QuestWorlds SRD.

    git clone https://github.com/ChaosiumInc/QuestWorlds.git
    python3 -I tools/questworlds_import.py QuestWorlds systems/questworlds/questworlds.json

The SRD (version 0.97, Markdown sources in that repository) is released by
Moon Design Publications under the ORC License; see
systems/questworlds/LICENSE-questworlds.md. The script takes the plot edit
table (section 7.3), the example flaws of section 2.1.2 and the example
keywords of sections 2.1.1, 2.2 and 2.7.2, with their sentences word for word.
Every quoted text is checked against the source, so a changed SRD stops the
script instead of shipping text it no longer has.
"""

import json
import os
import re
import sys

SRD = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "QuestWorlds"


def read(name):
    with open(os.path.join(SRD, name), encoding="utf-8") as f:
        return f.read()


def plain(text):
    return re.sub(r"\*\*?([^*]+)\*\*?", r"\1", text).replace("’", "'").strip()


def sentence_with(text, words):
    for paragraph in plain(text).split("\n\n"):
        for s in re.split(r'(?<=[.!?])\s+|(?<=[.!?]")\s+', paragraph.replace("\n", " ")):
            if words in s:
                return re.sub(r"\s+", " ", s).strip()
    raise SystemExit("not found in the SRD: " + words)


def item(kind, name, description, implementation):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


entities = []

plot = read("7.3_Plot_Edits.md")
rows = re.findall(r"^\|(Marginal|Minor|Major)\s*\|(\d)\|([^|]+)\|([^|]+)\|$", plot, re.M)
if len(rows) != 3:
    raise SystemExit("plot edit table not found")
for level, cost, impact, example in rows:
    entities.append(item("Plot edits", level + " plot edit", plain(impact) + ".", {
        "qwPlotEditItem": {"Plot edit": {"Cost": int(cost), "Impact": plain(impact), "Example": plain(example)}}}))

abilities = read("2.1_Abilities.md")
flaw_kinds = [
    ("Psychological", "psychological challenges", ["Addict", "Afraid of Snakes", "Needs Lucky Rabbit's Foot"]),
    ("Physical", "physical challenges", ["One-Eyed", "Wheelchair-Bound", "Asthmatic"]),
    ("Philosophy", "philosophy", ["Code Against Killing", "Pacifist", "Radical Candor"]),
    ("Relationship", "relationship that creates obligations", ["Frail Aunt", "Single Dad", "Blackmailed"]),
]
for kind, words, names in flaw_kinds:
    text = sentence_with(abilities, words)
    for name in names:
        if '"' + name not in text:
            raise SystemExit("flaw not in the SRD sentence: " + name)
        entities.append(item("Flaw ideas", name, text, {"qwFlawItem": {"Flaw": {"Kind": kind}}}))

flaws = read("2.7_Flaws.md")
silence = sentence_with(flaws, '"Gangster"')
entities.append(item("Flaw ideas", "Code of Silence", silence, {"qwFlawItem": {"Flaw": {"Kind": "Philosophy"}}}))

if "Detective 15" not in abilities or "Deduction +5" not in abilities or "Hard Drinking +5" not in abilities:
    raise SystemExit("breakout example not found")
entities.append(item("Keyword ideas", "Detective", sentence_with(abilities, "In this example"), {
    "qwKeywordItem": {"Keyword": {"Kind": "Occupation", "Breakouts": "Deduction, Hard Drinking"}}}))

gear = read("2.2_Possessions_and_Equipment.md")
equipment = sentence_with(gear, "Athenian Hoplite")
entities.append(item("Keyword ideas", "Athenian Hoplite", equipment, {"qwKeywordItem": {"Keyword": {"Kind": "Occupation"}}}))
entities.append(item("Keyword ideas", "Country Doctor", equipment, {"qwKeywordItem": {"Keyword": {"Kind": "Occupation"}}}))
entities.append(item("Keyword ideas", "Gangster", silence, {"qwKeywordItem": {"Keyword": {"Kind": "Occupation", "Flaws": "Code of Silence"}}}))
heritage = sentence_with(abilities, "Dwarf of the Chalk Hills")
entities.append(item("Keyword ideas", "Dwarf of the Chalk Hills", heritage, {"qwKeywordItem": {"Keyword": {"Kind": "Heritage"}}}))
entities.append(item("Keyword ideas", "Private Detective", heritage, {"qwKeywordItem": {"Keyword": {"Kind": "Occupation"}}}))

library = {
    "name": "QuestWorlds SRD examples",
    "description": "The plot edit table, the example flaws and the example keywords of the QuestWorlds System Reference Document 0.97 by Moon Design Publications (https://github.com/ChaosiumInc/QuestWorlds), licensed under the ORC License (www.chaosium.com/orclicense). QuestWorlds © copyright 2019–2023 Moon Design Publications LLC. Text unchanged apart from Markdown emphasis and typographic apostrophes.",
    "url": "/systems/questworlds/questworlds.json",
    "gamemaster": "",
    "entities": entities,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(len(entities), "items")
