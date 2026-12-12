#!/usr/bin/env python3
"""Build systems/lotr5e/lotr5e.json for The Lord of the Rings Roleplaying from
the open D&D System Reference Document 5.2.1 (CC BY 4.0), as already converted
in systems/DND/dndsrd2024.json.

Usage: python3 -I tools/lotr5e_import.py [out.json]

The Lord of the Rings Roleplaying is not open content. Only SRD weapons,
armour, travelling gear, beasts and ordinary men that suit Middle-earth are
taken; firearms, plate, spellcasting gear, vehicles and fantastic monsters are
left out. Prices (gold pieces in D&D, silver pennies in Middle-earth) and the
2024 weapon masteries are dropped.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "systems/DND/dndsrd2024.json"
SYSTEM = "LordOfTheRings5e"

LEFT_OUT_WEAPONS = {"Blowgun", "Hand Crossbow", "Musket", "Pistol", "Lance", "Trident", "Whip", "Scimitar", "Rapier", "Net"}
LEFT_OUT_ARMOUR = {"Half Plate Armor", "Plate Armor", "Splint Armor"}

GEAR = {
    "Travelling gear": ["Backpack", "Bedroll", "Blanket", "Candle", "Chain", "Climber's Kit", "Clothes, Fine", "Clothes, Traveler's",
                        "Crowbar", "Flask", "Grappling Hook", "Hunting Trap", "Lamp", "Lantern, Hooded", "Map", "Pot, Iron", "Pouch",
                        "Quiver", "Rope", "Sack", "Shovel", "Tent", "Tinderbox", "Torch", "Waterskin", "Arrows (20)", "Bullets, Sling (20)",
                        "Book", "Ink", "Ink Pen", "Parchment", "Saddle (Riding)"],
    "Provisions": ["Rations", "Feed (per day)"],
    "Tools": ["Healer's Kit", "Herbalism Kit", "Carpenter's Tools", "Smith's Tools", "Mason's Tools", "Woodcarver's Tools",
              "Leatherworker's Tools", "Jeweler's Tools", "Cartographer's Tools", "Brewer's Supplies", "Potter's Tools",
              "Weaver's Tools", "Cobbler's Tools", "Calligrapher's Supplies", "Painter's Supplies", "Cook's Utensils", "Gaming Set, Dice"],
    "Instruments": ["Musical Instrument, Drum", "Musical Instrument, Flute", "Musical Instrument, Horn", "Musical Instrument, Lute",
                    "Musical Instrument, Lyre", "Musical Instrument, Pan Flute", "Musical Instrument, Viol", "Musical Instrument, Bagpipes"],
    "Mounts": ["Pony", "Horse (Riding)", "Horse (Draft)", "Mule", "Warhorse", "Mastiff"],
}

CREATURES = ["Wolf", "Dire Wolf", "Black Bear", "Brown Bear", "Boar", "Giant Boar", "Giant Spider", "Spider", "Raven", "Swarm of Ravens",
             "Bat", "Giant Bat", "Swarm of Bats", "Eagle", "Hawk", "Owl", "Rat", "Giant Rat", "Swarm of Rats", "Venomous Snake",
             "Badger", "Cat", "Deer", "Elk", "Goat", "Mastiff", "Mule", "Pony", "Riding Horse", "Draft Horse", "Warhorse",
             "Bandit", "Berserker", "Commoner", "Guard", "Guard Captain", "Noble", "Scout", "Tough", "Tough Boss",
             "Warrior Infantry", "Warrior Veteran"]


def stats_of(entity, ruleset):
    return entity["rulesets"][0]["implementation"].get(ruleset, {})


def tidy(description):
    lines = [line for line in description.split("\n") if not line.startswith("Cost:") and not line.startswith("Mastery:")]
    text = "\n".join(lines).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def item(kind, name, description, ruleset, stats, references=None, images=None):
    entry = {
        "type": kind,
        "name": name,
        "description": description,
        "images": images or {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: stats}}],
    }
    if references:
        entry["references"] = references
    return entry


def weapon(entity):
    stats = stats_of(entity, "weaponStats").get("Stats", {})
    header = entity["description"].split("\n")[0].strip("*")
    category = " ".join(header.split()[:2]) if header.split()[:2] else "Simple Melee"
    return item("Weapons", entity["name"], tidy(entity["description"]), "lotrWeaponStats", {"Stats": {
        "Category": category,
        "Damage": stats.get("Damage", "1d4").lower(),
        "Properties": stats.get("Properties", ""),
        "Weight": stats.get("Weight", ""),
    }}, entity.get("references"), entity.get("images"))


def armour(entity):
    stats = stats_of(entity, "armourStats").get("Stats", {})
    header = entity["description"].split("\n")[0].strip("*")
    category = header.split()[0]
    return item("Armour", entity["name"], tidy(entity["description"]), "lotrArmourStats", {"Stats": {
        "Category": category,
        "AC": stats.get("AC", 11),
        "Max DEX": stats.get("Max dex modifier", 10),
        "Strength": stats.get("Minimum strength", 0),
        "Stealth": "Disadvantage" if stats.get("Stealth disadvantage") else "",
        "Weight": stats.get("Weight", ""),
    }}, entity.get("references"), entity.get("images"))


def gear(entity, category):
    weight = re.search(r"Weight:\s*([0-9/]+\s*lb\.?)", entity["description"])
    return item("Gear", entity["name"], tidy(entity["description"]), "lotrGearStats", {"Stats": {
        "Category": category,
        "Weight": weight.group(1) if weight else "",
    }}, entity.get("references"), entity.get("images"))


def modifier(score):
    return (score // 2) - 5


def attack_rows(attack):
    reach_text = attack.get("Reach", "")
    reach = re.search(r"reach (\d+)", reach_text)
    rng = re.search(r"range (\d+)", reach_text)
    base = {"Name": attack["Name"], "To hit": attack.get("To hit", 0), "Damage": attack.get("Damage", "1d6").lower()}
    rows = []
    if reach_text.startswith("Melee"):
        rows.append(dict(base, Kind="melee", Reach=int(reach.group(1)) if reach else 5))
    if "Ranged" in reach_text:
        name = attack["Name"] + (" (thrown)" if reach_text.startswith("Melee") else "")
        rows.append(dict(base, Name=name, Kind="ranged", Range=int(rng.group(1)) if rng else 0))
    return rows


def creature(entity):
    table = stats_of(entity, "creatureTable")
    basics = table.get("Basics", {})
    header = entity["description"].split("\n")[0].strip("*")
    kind = re.sub(r",.*", "", header).split()
    size = kind[0] if kind else "Medium"
    if "Humanoid" in kind:
        size = "Medium"
    ctype = " ".join(kind[1:]) if len(kind) > 1 else ""
    scores = table.get("Ability scores", {})
    saves = table.get("Saving throws", {})
    abilities = {}
    for key, short in [("Str", "STR"), ("Dex", "DEX"), ("Con", "CON"), ("Int", "INT"), ("Wis", "WIS"), ("Cha", "CHA")]:
        mod = modifier(scores.get(key, {}).get("Score", 10))
        abilities[short] = {"Modifier": mod, "Save": saves.get(key, {}).get("Modifier", mod)}
    attacks = [row for a in table.get("Attacks", []) for row in attack_rows(a)]
    attack_names = {a["Name"] for a in table.get("Attacks", [])}
    hp = table.get("Hitpoints", {})
    impl = {
        "Stat block": {
            "Size": size,
            "Type": ctype,
            "CR": basics.get("Challenge", "1").split(" ")[0],
            "Armour Class": basics.get("Armor Class", 10),
            "Speed": basics.get("Speed", "30 ft."),
            "Perception": basics.get("Passive Perception", 10),
            "Senses": basics.get("Senses", ""),
            "Languages": basics.get("Languages", ""),
            "Resistant": basics.get("Resistances", ""),
        },
        "Hit points": {"Current": hp.get("Max", 10), "Max": hp.get("Max", 10)},
        "Abilities": abilities,
        "Attacks": attacks,
        "Traits": table.get("Traits", []),
        "Actions": [a for a in table.get("Actions", []) + table.get("Bonus Actions", []) if a["Name"] not in attack_names],
        "Reactions": table.get("Reactions", []),
    }
    return item("Creature", entity["name"], entity["description"], "lotrAdversary", impl, entity.get("references"), entity.get("images"))


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "systems/lotr5e/lotr5e.json"
    srd = json.loads(SOURCE.read_text())
    by_name = {}
    for entity in srd["entities"]:
        by_name.setdefault((entity["type"], entity["name"]), entity)
    entities = []
    for entity in srd["entities"]:
        if entity["type"] in ("Melee weapons", "Ranged weapons") and entity["name"] not in LEFT_OUT_WEAPONS:
            entities.append(weapon(entity))
    for entity in srd["entities"]:
        if entity["type"] == "Armour" and entity["name"] not in LEFT_OUT_ARMOUR:
            entities.append(armour(entity))
    entities.append(item("Armour", "Shield", "*Shield*\n\nA shield gives +2 AC while carried in one hand.", "lotrArmourStats",
                         {"Stats": {"Category": "Shield", "AC": 2, "Max DEX": 10, "Strength": 0, "Stealth": "", "Weight": "6 lb."}},
                         [{"document": "srd", "page": 92}], {"/systems/icons/kinds/shield.svg": "image/svg+xml"}))
    for category, names in GEAR.items():
        for name in names:
            entities.append(gear(by_name[("Other items", name)], category))
    for name in CREATURES:
        entities.append(creature(by_name[("Creature", name)]))
    library = {
        "name": "Lord of the Rings Roleplaying SRD gear and beasts",
        "description": "Weapons, armour, travelling gear, tools, mounts, beasts and ordinary men from the D&D System Reference Document 5.2.1 that suit Middle-earth, for The Lord of the Rings Roleplaying. This work includes material from the System Reference Document 5.2.1 (\u201cSRD 5.2.1\u201d) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode. (see LICENSE-lotr5e.md). Prices and weapon masteries were left out. None of it comes from The Lord of the Rings Roleplaying, which is not open content.",
        "url": "/systems/lotr5e/lotr5e.json",
        "gamemaster": "",
        "documents": [{"key": "srd", "name": "SRD 5.2.1", "url": "/systems/DND/SRD_CC_v5.2.1.pdf", "public": True}],
        "entities": entities,
    }
    out.write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(entities)} items written to {out}")


if __name__ == "__main__":
    main()
