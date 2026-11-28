"""Builds the Brancalonia library from the D&D SRD 5.2 library Fudger already ships.

Brancalonia (Acchiappasogni / Two Little Mice, English edition Acheron Books)
is a 5e setting. Its OGL 1.0a notice designates only the SRD as Open Game
Content and nothing of Brancalonia's own, so this library holds 5e SRD material
only: weapons, armor, gear, spells up to 3rd level (knaves stop at 6th level)
and creatures up to CR 8. It reads systems/DND/dndsrd2024.json (SRD 5.2,
CC BY 4.0, converted from Open5e), keeps the text, drops the 2024 weapon
mastery lines, and writes prices in silver, as Brancalonia uses silver where
the SRD uses gold (gold to silver, silver to copper).

    python3 -I tools/brancalonia_import.py systems/DND/dndsrd2024.json systems/brancalonia
"""

import json
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
SYSTEM = "Brancalonia"
ABILITIES = ["STR", "DEX", "CON", "INT", "WIS", "CHA"]
SOURCE_ABILITIES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]
SAVES = {"Strength": "STR", "Dexterity": "DEX", "Constitution": "CON", "Intelligence": "INT", "Wisdom": "WIS", "Charisma": "CHA", "Several": "Several"}
SKILL_ABILITY = {
    "Athletics": "Str", "Acrobatics": "Dex", "Sleight of Hand": "Dex", "Stealth": "Dex",
    "Arcana": "Int", "History": "Int", "Investigation": "Int", "Nature": "Int", "Religion": "Int",
    "Animal Handling": "Wis", "Insight": "Wis", "Medicine": "Wis", "Perception": "Wis", "Survival": "Wis",
    "Deception": "Cha", "Intimidation": "Cha", "Performance": "Cha", "Persuasion": "Cha",
}
GEAR = {"Adventuring Gear", "Tools", "Equipment Pack", "Mount", "Ammunition", "Spellcasting Focus", "Land Vehicle", "Waterborne Vehicle"}
MAX_CR_EIGHTHS = 64


def silver(text):
    text = re.sub(r"([0-9][0-9,]*)\s*GP\b", r"\1 sp", text)
    text = re.sub(r"([0-9][0-9,]*)\s*SP\b", r"\1 cp", text)
    text = re.sub(r"([0-9][0-9,]*)\s*CP\b", r"\1 cp", text)
    return text


def cost_in(description):
    m = re.search(r"Cost:\s*([0-9][0-9,]*\s*[GSC]P)", description)
    return silver(m.group(1)) if m else ""


def without_mastery(description):
    return re.sub(r"\n\nMastery:[^\n]*", "", description)


def entity(source, kind, ruleset, values, description=None):
    out = {
        "type": kind,
        "name": source["name"],
        "description": silver(source["description"] if description is None else description),
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
    }
    if source.get("references"):
        out["references"] = source["references"]
    return out


def stats(source, name):
    return source["rulesets"][0]["implementation"].get(name, {}).get("Stats", {})


def weapon(source):
    head = source["description"].split("\n")[0].strip("*")
    category = head.replace(" Weapon", "")
    s = stats(source, "weaponStats")
    values = {"Stats": {
        "Category": category,
        "Damage": s.get("Damage", "1d4"),
        "Properties": s.get("Properties", ""),
        "Weight": s.get("Weight", ""),
        "Cost": cost_in(source["description"]),
        "Shoddy": False,
        "Broken": False,
        "Equipped": True,
    }}
    return entity(source, "Weapons", "weaponStats", values, without_mastery(source["description"]))


def armor(source):
    head = source["description"].split("\n")[0].strip("*")
    category = head.replace(" Armor", "")
    s = stats(source, "armourStats")
    values = {"Stats": {
        "Category": category,
        "AC": s.get("AC", 10),
        "Max DEX": s.get("Max dex modifier", 10),
        "Strength": s.get("Minimum strength", 0),
        "Properties": "Stealth disadvantage" if s.get("Stealth disadvantage") else "",
        "Weight": s.get("Weight", ""),
        "Cost": cost_in(source["description"]),
        "Shoddy": False,
        "Broken": False,
        "Equipped": True,
    }}
    return entity(source, "Armor", "armorStats", values)


def shield(source):
    values = {"Stats": {
        "Category": "Shield", "AC": 2, "Max DEX": 10, "Strength": 0, "Properties": "",
        "Weight": "6 lb.", "Cost": cost_in(source["description"]), "Shoddy": False, "Broken": False, "Equipped": True,
    }}
    return entity(source, "Armor", "armorStats", values)


def gear(source, category):
    weight = re.search(r"Weight:\s*([^.\n]*(?:lb|oz)\.?)", source["description"])
    values = {"Stats": {
        "Category": category,
        "Cost": cost_in(source["description"]),
        "Weight": weight.group(1) if weight else "",
        "Shoddy": False,
    }}
    return entity(source, "Gear", "gearStats", values)


def spell(source):
    head = source["description"].split("\n")[0].strip("*")
    s = stats(source, "spellStats")
    level = s.get("level", 0)
    m = re.match(r"(?:Level [0-9] )?(\w+)(?: Cantrip)? \((.*)\)", head)
    school = m.group(1) if m else ""
    classes = m.group(2) if m else ""
    values = {"Stats": {
        "Level": level,
        "Classes": classes,
        "School": school,
        "Casting time": s.get("Casting time", ""),
        "Range": s.get("Range", ""),
        "Components": s.get("Components", ""),
        "Duration": s.get("Duration", ""),
        "Save": SAVES.get(s.get("Saving throw", ""), ""),
        "Attack": s.get("Spell attack", "") != "",
    }}
    return entity(source, "Spells", "spellStats", values)


def eighths(cr):
    return {"1/8": 1, "1/4": 2, "1/2": 4}.get(cr, 8 * int(cr) if cr.isdigit() else 0)


def creature(source):
    c = source["rulesets"][0]["implementation"]["creatureTable"]
    basics = c["Basics"]
    cr = basics.get("Challenge", "0").split(" ")[0]
    xp = re.search(r"\(([0-9,]+) XP", basics.get("Challenge", ""))
    head = source["description"].split("\n")[0].strip("*")
    m = re.match(r"(Tiny|Small|Medium|Large|Huge|Gargantuan)(?: or \w+)? ([^,]*)", head)
    scores = {a: c["Ability scores"][a]["Score"] for a in SOURCE_ABILITIES}
    skills = []
    for skill, ability in SKILL_ABILITY.items():
        mod = c["Skills"].get(skill, {}).get("Modifier", 0)
        if mod != scores[ability] // 2 - 5:
            skills.append(skill + " " + ("+" if mod >= 0 else "") + str(mod))
    hp = c["Hitpoints"]["Max"]
    values = {
        "Stat block": {
            "Size": m.group(1) if m else "Medium",
            "Type": m.group(2) if m else "",
            "CR": cr,
            "XP": int(xp.group(1).replace(",", "")) if xp else 0,
            "Armor Class": basics.get("Armor Class", 10),
            "Speed": basics.get("Speed", "30 ft."),
            "Initiative": basics.get("Initiative", 0),
            "Passive Perception": basics.get("Passive Perception", 10),
            "Senses": basics.get("Senses", ""),
            "Languages": basics.get("Languages", ""),
            "Skills": ", ".join(sorted(skills)),
            "Resistances": basics.get("Resistances", ""),
            "Immunities": basics.get("Immunities", ""),
        },
        "Hit points": {"Current": hp, "Max": hp},
        "Abilities": {a: {"Score": scores[s], "Save": c["Saving throws"][s]["Modifier"]} for a, s in zip(ABILITIES, SOURCE_ABILITIES)},
        "Brawl": {"Beating": scores["Str"] // 2 - 5 + 2, "Whacks": 0, "Kind": "Brawler", "Mob size": 1},
        "Traits": c.get("Traits", []),
        "Actions": c.get("Actions", []),
        "Bonus actions": c.get("Bonus Actions", []),
        "Reactions": c.get("Reactions", []),
        "Legendary actions": c.get("Legendary Actions", []),
    }
    return entity(source, "Creature", "creatureTable", values), eighths(cr)


def build():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    out = []
    for e in data["entities"]:
        kind = e["type"]
        if kind in ("Melee weapons", "Ranged weapons"):
            out.append(weapon(e))
        elif kind == "Armour":
            out.append(armor(e))
        elif kind == "Other items":
            category = e["description"].split("\n")[0].strip("*")
            if e["name"] == "Shield":
                out.append(shield(e))
            elif category in GEAR:
                out.append(gear(e, category))
        elif kind == "Spells" and stats(e, "spellStats").get("level", 9) <= 3:
            out.append(spell(e))
        elif kind == "Creature":
            c, size = creature(e)
            if size <= MAX_CR_EIGHTHS:
                out.append(c)
    order = ["Weapons", "Armor", "Gear", "Spells", "Creature"]
    out.sort(key=lambda x: (order.index(x["type"]), x["name"]))
    return out, data["documents"]


entities, documents = build()
library = {
    "name": "Brancalonia SRD",
    "description": "5e System Reference Document material for Brancalonia: weapons, armor, gear, spells up to 3rd level and creatures up to CR 8, with prices in silver. This work includes material from the System Reference Document 5.2 by Wizards of the Coast LLC, licensed under CC-BY-4.0, converted from the Open5e API. It holds no Brancalonia text: Brancalonia's own material is not Open Game Content.",
    "url": "/systems/brancalonia/brancalonia.json",
    "gamemaster": "",
    "documents": documents,
    "entities": entities,
}
(OUT / "brancalonia.json").write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
counts = {}
for e in entities:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(counts)
