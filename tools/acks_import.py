#!/usr/bin/env python3
"""Builds systems/acks/acks.json: the Adventurer Conqueror King System library of
spells, proficiencies, weapons, armour, equipment and monsters.

Source: the ACKS System Reference Document in markdown, a transcription of the
Adventurer Conqueror King System core rulebook (Autarch, 2011-2012), from
https://github.com/jhhoffmann/ACKS_SRD (commit 6f81996, March 2019). Its OGL
page carries the rulebook's designation:

    DESIGNATION OF PRODUCT IDENTITY: All trademarks, registered trademarks,
    proper names (characters, deities, etc.), dialogue, plots, storylines,
    locations, characters, artworks, logos, symbols, graphic designs, and
    trade dress. Autarch, Adventure Conqueror King, Adventurer Conqueror King
    System, ACKS are trademarks of Autarch.

    DESIGNATION OF OPEN GAME CONTENT: All text and tables, with the exception
    of material specifically excluded in the declaration of product identity,
    are open game content.

So this script takes, as Open Game Content under the OGL 1.0a:
- Chapter 3: the armour, weapon and adventuring equipment tables with the
  missile ranges from chapter 6, and the equipment descriptions.
- Chapter 4: every proficiency description and the class lists it is on.
- Chapter 5: every spell with its range, type, level, duration and text.
- Chapter 8: every monster's statistics and description.

Clone the SRD and run:

    git clone https://github.com/jhhoffmann/ACKS_SRD <dir>
    python3 -I tools/acks_import.py <dir> systems/acks/acks.json
    python3 tools/library_images.py systems   (then revert other systems' JSON files)
"""

import json
import math
import re
import sys

SYSTEM = "Adventurer Conqueror King System"
SRC = sys.argv[1]
OUT = sys.argv[2]


def read(n):
    with open(f"{SRC}/Chapter{n:02d}.md", encoding="utf-8") as f:
        return f.read()


SETTING = [
    ("the ancient Zaharans", "ancient sorcerer-kings"),
    ("during the Empyrean War that toppled the Archaic Kingdom", "during a war of the ancient world"),
    ("during the Empyrean War", "during an ancient war"),
    ("the malignant mage Vermeren", "a malignant mage"),
]


def clean(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    for old, new in SETTING:
        text = text.replace(old, new)
    text = text.replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"[ \t]+", " ", text).strip()


def keep(paragraph):
    p = paragraph.strip()
    return p and not p.startswith("|") and not p.startswith("#") and not p.startswith("*Example*")


def section(text, start, end=None):
    i = text.index(start)
    j = text.index(end, i + len(start)) if end else len(text)
    return text[i:j]


def table_rows(block):
    rows = []
    for line in block.split("\n"):
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                continue
            rows.append(cells)
    return rows


def entity(kind, name, description, ruleset, values):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
    }


def paragraphs_by_bold(text):
    out = {}
    for m in re.finditer(r"^\*\*(.+?)\*\*:\s*(.*)$", text, re.M):
        out[m.group(1).strip()] = clean(m.group(2))
    return out


ch3 = read(3)
descriptions = paragraphs_by_bold(section(ch3, "## Equipment Descriptions", "## Encumbrance"))


def describe(name, fallback):
    keys = [name]
    m = re.match(r"(.*?)\s*\((.*)\)$", name)
    base = m.group(1) if m else name
    words = base.split()
    if len(words) == 2:
        keys.append(f"{words[1]}, {words[0]}")
    keys.append(base)
    keys.append(base.rstrip("s"))
    for k in keys:
        for d, text in descriptions.items():
            if d.lower() == k.lower():
                return text
    return fallback


RANGES = {}
for row in table_rows(section(read(6), "#### Missile Weapon Ranges", "## Damage")):
    nums = [int(x) for x in re.findall(r"(\d+)'", " ".join(row[1:]))]
    if len(nums) == 3:
        RANGES[row[0]] = nums

RANGE_OF = {
    "Arbalest": "Arbalest", "Hand Axe": "Axe (thrown)", "Composite Bow": "Bow, Composite", "Longbow": "Bow, Long",
    "Shortbow": "Bow, Short", "Crossbow": "Crossbow", "Dagger": "Dagger (thrown)", "Silver Dagger": "Dagger (thrown)",
    "Darts (5)": "Dart", "Javelin": "Javelin", "Sling with 30 Sling Bullets": "Sling", "Spear": "Spear",
}
MISSILE = {"Arbalest", "Composite Bow", "Longbow", "Shortbow", "Crossbow", "Sling with 30 Sling Bullets", "Darts (5)"}
HEAVY = {"Great Axe (two-handed)", "Arbalest", "Crossbow", "Composite Bow", "Longbow", "Shortbow", "Morning Star (two-handed)",
         "Lance (mounted)", "Pole Arm (two-handed)", "Spear", "Two-Handed Sword", "Staff"}

entities = []

armour_block = ch3[ch3.index("| Armor "):]
for row in table_rows(armour_block.split("\n\n")[0])[1:]:
    name, cost, ac = row[0], row[1], row[2]
    if name == "Clothing Only":
        continue
    kind = "Shield" if name == "Shield" else "Barding" if "Barding" in name else "Armour"
    acv = int(ac.replace("+", ""))
    entities.append(entity("Armour", name, describe(name, f"Armour Class {ac}."), "acksArmourStats",
                           {"Stats": {"AC": acv, "Kind": kind, "Cost": cost}}))

weapon_block = ch3[ch3.index("| Weapons "):]
for row in table_rows(weapon_block.split("\n\n")[0])[1:]:
    name, cost, dmg = row[0], row[1], row[2]
    if name.startswith("*") or dmg in ("-", ""):
        continue
    if "Ballista" in name or "Catapult" in name:
        continue
    parts = dmg.split("/")
    rng = RANGES.get(RANGE_OF.get(name, ""), [0, 0, 0])
    kind = "Missile" if name in MISSILE else "Melee and Thrown" if rng[2] > 0 else "Melee"
    stats = {"Damage": parts[0], "Kind": kind, "Cost": cost, "Heavy": name in HEAVY}
    if len(parts) > 1:
        stats["Two Handed Damage"] = parts[1]
    if rng[2] > 0:
        stats.update({"Short Range": rng[0], "Medium Range": rng[1], "Long Range": rng[2]})
    text = f"Damage {dmg}" + (" (one hand / two hands)" if len(parts) > 1 else "") + (f"; range {rng[0]}/{rng[1]}/{rng[2]} feet" if rng[2] else "") + "."
    entities.append(entity("Weapons", name, describe(name, "") + ("\n\n" if describe(name, "") else "") + text,
                           "acksWeaponStats", {"Stats": stats}))

for title in ["| Adventuring Equipment", "| Clothing ", "| Land Transport"]:
    block = ch3[ch3.index(title):].split("\n\n")[0]
    for row in table_rows(block)[1:]:
        name, cost = row[0], row[1]
        if name in ("Barrel (20 gallon)",) or name.startswith("Stabling"):
            continue
        heavy = any(w in name for w in ["Pole, Wooden", "Chest", "Barrel", "Tent"])
        entities.append(entity("Equipment", name, describe(name, f"Costs {cost}."), "acksEquipmentStats",
                               {"Stats": {"Cost": cost, "Heavy": heavy}}))

ch4 = read(4)
lists = {}
for m in re.finditer(r"^\*\*(.+?) Proficiency List\*\*:\s*(.*)$", section(ch4, "## Proficiency Lists", "## Proficiency Descriptions"), re.M):
    who = m.group(1)
    for prof in re.split(r",\s*(?![^()]*\))", m.group(2)):
        base = re.sub(r"\s*\(.*\)", "", prof).strip().rstrip(".")
        lists.setdefault(base, []).append(who)

profs = section(ch4, "## Proficiency Descriptions", "## Proficiencies of Normal")
for m in re.finditer(r"^\*\*(.+?)\*\*:\s*(.*?)(?=^\*\*|^#### |\Z)", profs, re.M | re.S):
    raw = m.group(1).strip()
    name = re.sub(r"\s*\(G\)", "", raw).strip()
    if name.endswith("Progression"):
        continue
    text = clean(re.sub(r"\n\n+", "\n\n", m.group(2)).strip())
    text = "\n\n".join(clean(p) for p in m.group(2).strip().split("\n\n") if keep(p))
    who = lists.get(name, [])
    if "(G)" in raw and "General" not in who:
        who = ["General"] + who
    throw = re.search(r"throw of (\d+)\+", text)
    repeat = bool(re.search(r"more than once|multiple times|taken (?:twice|again)", text))
    entities.append(entity("Proficiencies", name, text, "acksProficiencyStats",
                           {"Stats": {"Lists": ", ".join(who) if who else "General",
                                      "Throw": f"{throw.group(1)}+" if throw else "",
                                      "Repeatable": repeat}}))

ch5 = read(5)
spells = section(ch5, "## Spell Index")
for m in re.finditer(r"^#### (.+?)\n(.*?)(?=^#### |\Z)", spells, re.M | re.S):
    raw, body = m.group(1).strip(), m.group(2)
    rows = table_rows(body)
    info = {r[0].rstrip(":"): r[1] for r in rows if len(r) >= 2}
    kinds = [(k, int(v)) for k, v in info.items() if k in ("Arcane", "Divine") and v.isdigit()]
    if not kinds:
        continue
    name = raw.rstrip("*").strip()
    text = "\n\n".join(clean(p) for p in body.split("\n\n") if keep(p))
    also = "; ".join(f"{k} {v}" for k, v in kinds)
    head = f"*{also}; range {info.get('Range', '')}; duration {info.get('Duration', '')}.*"
    entities.append(entity("Spells", name, head + "\n\n" + text, "acksSpellStats",
                           {"Stats": {"Type": kinds[0][0], "Level": kinds[0][1], "Range": info.get("Range", ""),
                                      "Duration": info.get("Duration", ""), "Reversible": raw.endswith("*")}}))

UNDEAD = re.compile(r"\bundead\b", re.I)


def monster_type(name, text):
    low = text.lower()
    if UNDEAD.search(low[:400]):
        return "Undead"
    if name.startswith("Giant, ") or name in ("Ogre", "Troll", "Ettin", "Cyclops"):
        return "Giant Humanoid"
    for word, kind in [("beastm", "Beastman"), ("construct", "Construct"), ("ooze", "Ooze"), ("pudding", "Ooze"), ("jelly", "Ooze"),
                       ("insect", "Vermin"), ("elemental", "Summoned Creature")]:
        if word in low[:300] or word in name.lower():
            return kind
    return "Other"


def hd_number(hd):
    m = re.match(r"\s*(\d+)", hd)
    return int(m.group(1)) if m else 1


def attack_rows(attacks, damage):
    names = re.search(r"\((.*?)\)", attacks)
    labels = [n.strip() for n in re.split(r",|/| or | and ", names.group(1))] if names else []
    dmgs = [d.strip() for d in damage.split("/")] if damage else []
    rows = []
    for i, d in enumerate(dmgs):
        if not re.search(r"\d+d\d+", d) and "weapon" not in d.lower():
            continue
        label = labels[i] if i < len(labels) else (labels[0] if labels else "Attack")
        dice = re.search(r"\d+d\d+(?:\s*[+-]\s*\d+)?", d)
        rows.append({"Name": label.capitalize()[:40] or "Attack", "Damage": dice.group(0).replace(" ", "") if dice else "1d6"})
    return rows or [{"Name": "Attack", "Damage": "1d6"}]


ch8 = read(8)
listing = section(ch8, "## Monster Listings")
HEADER = re.compile(r"^\| [^|\n]+(\|[^|\n]+)+$")


def monster(name, info, text):
    hd = info.get("Hit Dice", "1")
    try:
        ac = int(re.match(r"-?\d+", info.get("Armor Class", "0")).group(0))
    except AttributeError:
        ac = 0
    hp = max(1, math.floor(hd_number(hd) * 4.5))
    try:
        morale = int(info.get("Morale", "0").replace("+", "").split()[0])
    except (ValueError, IndexError):
        morale = 0
    try:
        xp = int(re.sub(r"[^\d]", "", info.get("XP", "0").split()[0]) or 0)
    except IndexError:
        xp = 0
    align = info.get("Alignment", "Neutral").split()[0].strip(",") if info.get("Alignment") else "Neutral"
    move = info.get("Movement", "")
    if move in ("", "-"):
        move = "; ".join(f"{k.lower()} {v}" for k, v in info.items() if k in ("Swim", "Fly", "Burrow", "Climb") and v not in ("", "-"))
    stats = {
        "Type": monster_type(name, text),
        "Armour Class": ac,
        "Hit Dice": hd,
        "Max HP": hp,
        "HP": hp,
        "Attacks": info.get("Attacks", ""),
        "Damage": info.get("Damage", ""),
        "Movement": move,
        "Save As": info.get("Save", "F1"),
        "Morale": max(-6, min(4, morale)),
        "Alignment": align if align in ("Lawful", "Neutral", "Chaotic") else "Neutral",
        "Treasure Type": info.get("Treasure Type", ""),
        "XP": xp,
        "In Lair": info.get("% In Lair", ""),
        "Encountered": "; ".join(v for v in [info.get("Dungeon Enc", ""), info.get("Wilderness Enc", "")] if v and v not in ("-", "None")),
    }
    extra = "; ".join(f"{k} {v}" for k, v in info.items() if k not in ("% In Lair", "Dungeon Enc", "Wilderness Enc", "Alignment", "Movement", "Armor Class", "Hit Dice", "Attacks", "Damage", "Save", "Morale", "Treasure Type", "XP") and v not in ("", "-"))
    if extra:
        text = f"*{extra}.*\n\n" + text
    entities.append(entity("Creature", name, text, "creatureTable",
                           {"Monster": stats, "Attacks": attack_rows(info.get("Attacks", ""), info.get("Damage", ""))}))


for sec in re.split(r"^### ", listing, flags=re.M)[1:]:
    lines = sec.split("\n")
    k = 0
    while k < len(lines):
        if lines[k].startswith("|") and k + 1 < len(lines) and lines[k + 1].startswith("| :"):
            rows = []
            while k < len(lines) and lines[k].startswith("|"):
                rows.append(lines[k]); k += 1
            cells = table_rows("\n".join(rows))
            if not any(r[0].rstrip(":") == "Hit Dice" for r in cells[1:]):
                continue
            start = k
            while k < len(lines) and not (lines[k].startswith("|") and k + 1 < len(lines) and lines[k + 1].startswith("| :")):
                k += 1
            rest = "\n".join(lines[start:k])
            text = "\n\n".join(clean(p) for p in rest.split("\n\n") if keep(p))
            header = cells[0]
            base = header[0]
            for col in range(1, len(header)):
                variant = header[col]
                info = {r[0].rstrip(":"): (r[col] if col < len(r) else "") for r in cells[1:] if len(r) >= 2}
                name = base if variant in ("-", "") else f"{base}, {variant}"
                monster(name, info, text)
        else:
            k += 1

seen = set()
unique = []
for e in entities:
    key = (e["type"], e["name"])
    if key in seen:
        continue
    seen.add(key)
    unique.append(e)

library = {
    "name": "ACKS open content",
    "url": "/systems/acks/acks.json",
    "gamemaster": "",
    "description": "Spells, proficiencies, weapons, armour, equipment and monsters from the Adventurer Conqueror King System core rules, "
                   "Open Game Content under the Open Game License 1.0a, copyright 2011 Autarch; authors Alexander Macris, Tavis Allison, "
                   "Greg Tito and Ryan Browning. Taken from the markdown System Reference Document at github.com/jhhoffmann/ACKS_SRD. "
                   "See LICENSE-acks.md next to this library. Adventurer Conqueror King System and ACKS are trademarks of Autarch; "
                   "this library is not affiliated with or endorsed by Autarch (autarch.co).",
    "entities": unique,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")

counts = {}
for e in unique:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(counts)
