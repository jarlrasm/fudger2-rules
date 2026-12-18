"""Build systems/wickedones/wickedones.json from the Wicked Ones rulebook text.

Wicked Ones by Ben Nielson (Bandit Camp) was dedicated to the public domain under
CC0 1.0 in January 2024 (https://github.com/chuckdee68/WickedOnes). The text is
read from Adam Kleizer's markdown rendition of the book
(https://github.com/adamkleizer/wickedones), also CC0.

Usage: python3 -I tools/wickedones_import.py <markdown checkout> systems/wickedones/wickedones.json
Then run python3 -I tools/library_images.py systems (and revert the other systems it rewrites).
"""

import json
import re
import sys

SRC = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "WickedOnes"
URL = "/systems/wickedones/wickedones.json"

CALLINGS = ["Brute", "Conniver", "Crafter", "Hunter", "Marauder", "Shadow", "Shaman", "Warlock", "Zealot"]
THEMES = ["Enclave", "Forge", "Hideout", "Stronghold", "Temple"]


def read(name):
    return open(f"{SRC}/{name}", encoding="utf-8").read().split("\n")


def clean(text):
    text = re.sub(r"\[(comment|context|randomizable)\]: #.*", "", text)
    text = re.sub(r"</?ins>", "", text)
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"**\1**", text)
    text = re.sub(r"^> ?", "", text, flags=re.M)
    text = text.replace("¸", "")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def entity(type_, name, description, ruleset, stats):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: stats}}],
    }


def body(lines, start, stop):
    """Paragraph text from `start` up to `stop`, leaving out examples of play."""
    kept, skipping = [], False
    for line in lines[start:stop]:
        if line.startswith("[context]: # (example of play)") or line.startswith("[context]: # (tips)"):
            skipping = True
            continue
        if skipping:
            if line.startswith(">") or line.strip() == "":
                if line.strip() == "" and kept and kept[-1] == "":
                    skipping = False
                continue
            skipping = False
        kept.append(line)
    return clean("\n".join(kept))


def heading_index(lines, text, after=0):
    return next(i for i in range(after, len(lines)) if lines[i].strip() == text)


def next_heading(lines, start, levels):
    pattern = re.compile(r"^#{1,%d} " % levels)
    return next((i for i in range(start + 1, len(lines)) if pattern.match(lines[i])), len(lines))


def callings():
    lines = read("02. Chapter 2 - Characters.md")
    abilities, items = [], []
    for calling in CALLINGS:
        start = heading_index(lines, f"## {calling}")
        stop = next_heading(lines, start, 2)
        section = lines[start:stop]
        core = next(line for line in section if re.match(r"^> \*\*\*[^*]+\*\*\*:", line))
        name, text = re.match(r"^> \*\*\*([^*]+)\*\*\*: (.*)$", core).groups()
        abilities.append(entity("Abilities", name.strip(), clean(text) + f"\n\nCore ability of the {calling}.", "woAbility", {"Stats": {"Calling": calling, "Core": True}}))
        for i, line in enumerate(section):
            heading = re.match(r"^#### (.+)$", line)
            if not heading:
                continue
            title = heading.group(1).strip()
            end = next_heading(section, i, 4)
            if title.startswith("Example"):
                for row in section[i + 1:end]:
                    for cell in row.strip().strip("|").split("|"):
                        word = cell.strip()
                        if word and not re.match(r"^:?-+:?$", word) and not word.startswith("[") and row.startswith("|") and not row.startswith("| |"):
                            items.append(entity("Items", word[0].upper() + word[1:], f"An example {calling} item.", "woItem", {"Stats": {"Kind": "Gear", "Tier": 0, "Calling": calling}}))
                continue
            abilities.append(entity("Abilities", title, body(section, i + 1, end), "woAbility", {"Stats": {"Calling": calling, "Core": False}}))
    primal = next(line for line in lines if line.startswith("> **Primal Ability:**"))
    primal_index = lines.index(primal)
    text = clean("\n".join([primal.replace("**Primal Ability:** ", "")] + lines[primal_index + 1:primal_index + 4]))
    abilities.append(entity("Abilities", "Primal Ability", text + "\n\nTaken in place of the core ability or the first calling ability.", "woAbility", {"Stats": {"Calling": "Any", "Core": False}}))
    return abilities, items


def dark_arts_items():
    lines = read("03. Chapter 3 - Dark Arts.md")
    result = []
    for heading, kind in [("#### Example Concoctions", "Concoction"), ("#### Example Contraptions", "Contraption"), ("#### Example Potions", "Potion"), ("#### Example Magic Items", "Magic item")]:
        start = heading_index(lines, heading)
        stop = next_heading(lines, start, 4)
        for row in lines[start + 1:stop]:
            row = row.replace("*High* Pitch Whistle:", "*High Pitch Whistle*:")
            match = re.match(r"^\|\s*(\d)(\d)\s*\|\s*\*([^*]+)\*([a-z]*):\s*(.*?)\s*\|?\s*$", row)
            if match:
                tier = (int(match.group(1)) + 1) // 2
                result.append(entity("Items", (match.group(3) + match.group(4)).strip(), clean(match.group(5)), "woItem", {"Stats": {"Kind": kind, "Tier": tier, "Calling": ""}}))
    return result


def spells():
    lines = read("03. Chapter 3 - Dark Arts.md")
    result = []
    kind = ""
    path = ""
    tier = 0
    for line in lines:
        if line.startswith("## "):
            kind = line[3:].strip()
            continue
        if kind not in ("Sorcery", "Witchcraft", "Channeling"):
            continue
        section = re.match(r"^### (.+)$", line)
        if section:
            path = re.split(r"\s*[:,]\s*", section.group(1).strip())[0]
            tier = 0
            continue
        level = re.match(r"^#### Tier (\d)", line)
        if level:
            tier = int(level.group(1))
            continue
        spell = re.match(r"^> - \*\*\*([^*]+)\*\*\*:\s*(.*)$", line)
        if spell and tier and path:
            result.append(entity("Spells", spell.group(1).strip(), clean(spell.group(2)), "woSpell", {"Stats": {"Path": path, "Tier": tier, "Art": kind}}))
    return result


def rooms():
    lines = read("04. Chapter 4 - Dungeons.md")
    result = []
    for heading, tier in [("#### Tier 1 Rooms and Structures", 1), ("#### Tier 2 Rooms & Structures", 2)]:
        start = heading_index(lines, heading)
        stop = next_heading(lines, start, 4)
        for line in lines[start + 1:stop]:
            match = re.match(r"^(?:\*\*\*)?([A-Z][A-Za-z ]+?)(?:\*\*\*)?: (.*)$", line.strip())
            if match:
                result.append(entity("Rooms", match.group(1).strip(), clean(match.group(2)), "woRoom", {"Stats": {"Tier": tier, "Theme": ""}}))
    for theme in THEMES:
        start = heading_index(lines, f"## {theme}")
        stop = next_heading(lines, start, 2)
        section = lines[start:stop]
        core = next(line for line in section if re.match(r"^> \*\*\*[^*]+\*\*\*:", line))
        name, text = re.match(r"^> \*\*\*([^*]+)\*\*\*: (.*)$", core).groups()
        result.append(entity("Rooms", name.strip(), clean(text) + f"\n\nCore function of the {theme} theme.", "woRoom", {"Stats": {"Tier": 0, "Theme": theme}}))
        for i, line in enumerate(section):
            heading = re.match(r"^#### (.+)$", line)
            if heading:
                end = next_heading(section, i, 4)
                result.append(entity("Rooms", heading.group(1).strip(), body(section, i + 1, end), "woRoom", {"Stats": {"Tier": 3, "Theme": theme}}))
    return result


def adventurers():
    lines = read("07. Chapter 7 - Gamemaster.md")
    result = []
    start = heading_index(lines, "### Pre-Made Adventurers")
    i = start
    while i < len(lines):
        heading = re.match(r"^#### The (.+)$", lines[i])
        if not heading:
            if lines[i].startswith("## ") or (lines[i].startswith("### ") and i > start):
                break
            i += 1
            continue
        name = heading.group(1).strip()
        end = next_heading(lines, i, 4)
        fields = {}
        current = None
        for line in lines[i + 1:end]:
            sub = re.match(r"^##### (.+)$", line)
            if sub:
                current = sub.group(1).strip()
                fields[current] = []
            elif current and line.strip():
                fields[current].append(re.sub(r"^- ", "", line.strip()))
        stats = {
            "Adversary": {
                "Kind": "Adventurer",
                "Class": name,
                "Tier": 1,
                "Positive Trait": " ".join(fields.get("Positive Trait", [])),
                "Negative Trait": " ".join(fields.get("Negative Trait", [])),
                "Motivation": " ".join(fields.get("Motivation", [])),
            },
            "Moves": {
                "Passive": " ".join(fields.get("Passive", [])),
                "Offensive Moves": "\n".join(fields.get("Offensive Moves", [])),
                "Defensive Moves": "\n".join(fields.get("Defensive Moves", [])),
            },
        }
        description = f"A pre-made {name.lower()} adventurer. Set the tier (0 to 4) to fit the dungeon; hearts are tier + 1."
        creature = entity("Creature", f"The {name}", description, "woAdversary", stats)
        del creature["images"]
        result.append(creature)
        i = end
    return result


def merged_items(items):
    """One item per name; an item listed for several callings names them all."""
    result = {}
    for item in items:
        stats = item["rulesets"][0]["implementation"]["woItem"]["Stats"]
        if item["name"] in result:
            kept = result[item["name"]]["rulesets"][0]["implementation"]["woItem"]["Stats"]
            kept["Calling"] = kept["Calling"] + ", " + stats["Calling"]
            result[item["name"]]["description"] = "An example item of the " + kept["Calling"].replace(", ", " and ") + "."
        else:
            result[item["name"]] = item
    return list(result.values())


def unique_spells(spell_list):
    """Spells that share a name with another get their path added to it."""
    names = [s["name"] for s in spell_list]
    for spell in spell_list:
        if names.count(spell["name"]) > 1:
            spell["name"] = spell["name"] + " (" + spell["rulesets"][0]["implementation"]["woSpell"]["Stats"]["Path"] + ")"
    return spell_list


ability_entities, calling_items = callings()
library = {
    "name": "Wicked Ones",
    "description": "Calling abilities and example items, concoctions, contraptions, potions and magic items, spells of every sorcery and witchcraft path and the gods' domains, dungeon rooms of every theme, and the pre-made adventurers from Wicked Ones by Ben Nielson (Bandit Camp), dedicated to the public domain under CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/). Converted from Adam Kleizer's markdown text of the book (https://github.com/adamkleizer/wickedones).",
    "url": URL,
    "gamemaster": "",
    "entities": ability_entities + merged_items(calling_items) + dark_arts_items() + unique_spells(spells()) + rooms() + adventurers(),
}

json.dump(library, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
counts = {}
for e in library["entities"]:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(len(library["entities"]), "entities", counts)
