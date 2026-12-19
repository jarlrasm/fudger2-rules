#!/usr/bin/env python3
"""Build the Ruins of Symbaroum built-in library from the open 5e SRD.

Ruins of Symbaroum's own text (origins, classes, approaches, feats,
artifacts, monsters) is not open content, so the library holds only SRD
material: spells, weapons and armor, read from the D&D system's SRD 5.2
library (systems/DND/dndsrd2024.json, CC BY 4.0) and converted to the
Ruins of Symbaroum library types. Prices are given in thaler, shillings
and ortegs, the setting's gold, silver and copper.

Usage: python3 -I tools/ruinssymbaroum_import.py
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEMS = os.path.join(HERE, "..", "systems")
SOURCE = os.path.join(SYSTEMS, "DND", "dndsrd2024.json")
TARGET = os.path.join(SYSTEMS, "ruinssymbaroum", "ruinssymbaroum.json")

SYSTEM = "RuinsOfSymbaroum"

ABILITIES = {
    "Strength": "STR",
    "Dexterity": "DEX",
    "Constitution": "CON",
    "Intelligence": "INT",
    "Wisdom": "WIS",
    "Charisma": "CHA",
}

COINS = {"GP": "thaler", "SP": "shillings", "CP": "ortegs", "PP": "thaler"}


def coins(text):
    def swap(match):
        amount = int(match.group(1).replace(",", ""))
        unit = match.group(2).upper()
        if unit == "PP":
            amount *= 10
        word = COINS[unit]
        if amount == 1 and word.endswith("s"):
            word = word[:-1]
        return f"{amount} {word}"

    return re.sub(r"([0-9][0-9,]*)\s*(GP|SP|CP|PP)\b", swap, text)


def stats_of(entity, name):
    return entity["rulesets"][0]["implementation"].get(name, {}).get("Stats", {})


def item(kind, name, description, stats_name, stats, entity):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "rulesets": [{"system": SYSTEM, "implementation": {stats_name: {"Stats": stats}}}],
        "images": entity.get("images", {}),
    }


def school_of(first_line):
    match = re.match(r"\*(?:Level [0-9] )?([A-Za-z]+)(?: Cantrip)?", first_line)
    return match.group(1) if match else ""


def spell(entity):
    s = stats_of(entity, "spellStats")
    lines = entity["description"].split("\n")
    casting = s.get("Casting time", "")
    stats = {
        "Level": int(s.get("level", 0) or 0),
        "School": school_of(lines[0]),
        "Ritual": "Ritual" in casting,
        "Concentration": "Concentration" in s.get("Duration", ""),
        "Casting time": casting.replace(" or Ritual", ""),
        "Range": s.get("Range", ""),
        "Components": s.get("Components", ""),
        "Duration": s.get("Duration", ""),
    }
    if s.get("Spell attack") in ("Melee", "Ranged"):
        stats["Attack"] = s["Spell attack"]
    save = ABILITIES.get(s.get("Saving throw", ""))
    if save:
        stats["Save"] = save
        if s.get("On save") in ("Half", "None"):
            stats["On save"] = s["On save"]
    if s.get("Damage"):
        stats["Damage"] = s["Damage"]
    heading = re.sub(r"\s*\([^)]*\)\*$", "*", lines[0])
    description = heading + "\n\n" + "\n".join(lines[2:]).strip() if len(lines) > 2 else entity["description"]
    return item("Spells", entity["name"], description, "rosSpellStats", stats, entity)


def weapon(entity):
    s = stats_of(entity, "weaponStats")
    first = entity["description"].split("\n")[0]
    category = re.sub(r"[*]|\s*Weapon", "", first).strip()
    cost = re.search(r"Cost:\s*([^\n]+)", entity["description"])
    stats = {
        "Category": category,
        "Damage": s.get("Damage", "1d4"),
        "Properties": s.get("Properties", ""),
        "Cost": coins(cost.group(1)) if cost else "",
        "Weight": s.get("Weight", ""),
    }
    mastery = re.search(r"Mastery:[^\n]*", entity["description"])
    description = f"*{category} weapon*" + (f"\n\n{mastery.group(0)}" if mastery else "")
    return item("Weapons", entity["name"], description, "rosWeaponStats", stats, entity)


def armor(entity):
    s = stats_of(entity, "armourStats")
    first = entity["description"].split("\n")[0]
    category = re.sub(r"[*]|\s*Armor", "", first).strip()
    cost = re.search(r"Cost:\s*([^\n]+)", entity["description"])
    max_dex = s.get("Max dex modifier")
    stats = {
        "Category": category,
        "AC": s.get("AC", 10),
        "Max DEX": 10 if max_dex is None else max_dex,
        "Strength": s.get("Minimum strength", 0),
        "Stealth": "Disadvantage" if s.get("Stealth disadvantage") else "",
        "Cost": coins(cost.group(1)) if cost else "",
        "Weight": s.get("Weight", ""),
    }
    return item("Armor", entity["name"], coins(entity["description"]), "rosArmorStats", stats, entity)


def shield():
    return {
        "type": "Armor",
        "name": "Shield",
        "description": "*Shield*\nArmor Class: +2\nCost: 10 thaler",
        "rulesets": [{"system": SYSTEM, "implementation": {"rosArmorStats": {"Stats": {
            "Category": "Shield", "AC": 2, "Max DEX": 10, "Strength": 0, "Stealth": "",
            "Cost": "10 thaler", "Weight": "6 lb."}}}}],
        "images": {"/images/armour.svg": "image/svg+xml"},
    }


def main():
    with open(SOURCE, encoding="utf-8") as f:
        source = json.load(f)
    entities = source["entities"]
    spells = [spell(e) for e in entities if e["type"] == "Spells"]
    weapons = [weapon(e) for e in entities if e["type"] in ("Melee weapons", "Ranged weapons")]
    armors = [armor(e) for e in entities if e["type"] == "Armour"] + [shield()]
    library = {
        "name": "Ruins of Symbaroum SRD",
        "description": "Spells, weapons and armor from the System Reference Document 5.2 by Wizards of the Coast LLC, licensed under CC BY 4.0, converted for Ruins of Symbaroum: prices in thaler, shillings and ortegs, spell saves as ability keys. Ruins of Symbaroum's own classes, origins, feats, artifacts and monsters are not open content and are not included.",
        "url": "/systems/ruinssymbaroum/ruinssymbaroum.json",
        "gamemaster": "",
        "entities": sorted(spells, key=lambda e: e["name"]) + sorted(weapons, key=lambda e: e["name"]) + armors,
    }
    with open(TARGET, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{len(spells)} spells, {len(weapons)} weapons, {len(armors)} armor -> {TARGET}")


if __name__ == "__main__":
    main()
