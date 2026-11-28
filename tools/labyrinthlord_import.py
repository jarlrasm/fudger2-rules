#!/usr/bin/env python3
"""Write systems/labyrinthlord/labyrinthlord.json: the weapon, armour and ammunition
numbers of Labyrinth Lord (cost, damage, armour class, ranges, weight), with no text
from the book. The numbers were checked against a fan-made referee screen
(knightsoftheallmind.blogspot.com, 2021). Descriptions are our own words."""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "systems", "labyrinthlord", "labyrinthlord.json")

# name, cost, damage, weight, kind, two-handed, (short, medium, long) or None
WEAPONS = [
    ("Axe, battle", "6 gp", "1d8", "6 lb", "Melee", True, None),
    ("Axe, hand", "1 gp", "1d6", "3 lb", "Thrown", False, (10, 20, 30)),
    ("Club", "3 gp", "1d4", "3 lb", "Melee", False, None),
    ("Crossbow, heavy", "25 gp", "1d8", "8 lb", "Missile", False, (80, 160, 240)),
    ("Crossbow, light", "16 gp", "1d6", "4 lb", "Missile", False, (80, 160, 240)),
    ("Dagger", "3 gp", "1d4", "1 lb", "Thrown", False, (10, 20, 30)),
    ("Dagger, silver", "30 gp", "1d4", "1 lb", "Thrown", False, (10, 20, 30)),
    ("Dart", "5 sp", "1d4", "1/2 lb", "Missile", False, (15, 30, 45)),
    ("Flail", "3 gp", "1d6", "5 lb", "Melee", False, None),
    ("Flail, heavy", "8 gp", "1d8", "10 lb", "Melee", True, None),
    ("Hammer, light", "1 gp", "1d4", "2 lb", "Melee", False, None),
    ("Hammer, war", "7 gp", "1d6", "5 lb", "Melee", True, None),
    ("Javelin", "1 gp", "1d6", "2 lb", "Thrown", False, (20, 40, 60)),
    ("Lance", "7 gp", "1d6", "10 lb", "Melee", False, None),
    ("Longbow", "40 gp", "1d8", "3 lb", "Missile", False, (70, 140, 210)),
    ("Mace", "5 gp", "1d6", "3 lb", "Melee", False, None),
    ("Morningstar", "5 gp", "1d6", "6 lb", "Melee", True, None),
    ("Pick, heavy", "8 gp", "1d8", "6 lb", "Melee", True, None),
    ("Pick, light", "5 gp", "1d6", "3 lb", "Melee", False, None),
    ("Pole arm", "7 gp", "1d10", "15 lb", "Melee", True, None),
    ("Quarterstaff", "2 gp", "1d6", "4 lb", "Melee", True, None),
    ("Scimitar", "15 gp", "1d8", "4 lb", "Melee", False, None),
    ("Shortbow", "25 gp", "1d6", "2 lb", "Missile", False, (50, 100, 150)),
    ("Sling", "2 gp", "1d4", "0 lb", "Missile", False, (40, 80, 160)),
    ("Spear", "3 gp", "1d6", "6 lb", "Thrown", False, (20, 40, 60)),
    ("Sword, bastard", "20 gp", "1d8", "6 lb", "Melee", False, None),
    ("Sword, bastard (two hands)", "20 gp", "2d4", "6 lb", "Melee", True, None),
    ("Sword, long", "10 gp", "1d8", "4 lb", "Melee", False, None),
    ("Sword, short", "7 gp", "1d6", "2 lb", "Melee", False, None),
    ("Sword, two-handed", "15 gp", "1d10", "15 lb", "Melee", True, None),
    ("Trident", "4 gp", "1d6", "4 lb", "Melee", True, None),
]

# name, cost, AC, weight, kind
ARMOUR = [
    ("Banded mail", "85 gp", 4, "35 lb", "Armour"),
    ("Chain mail", "70 gp", 5, "30 lb", "Armour"),
    ("Leather", "6 gp", 8, "15 lb", "Armour"),
    ("Padded", "4 gp", 8, "10 lb", "Armour"),
    ("Plate mail", "450 gp", 3, "50 lb", "Armour"),
    ("Scale mail", "50 gp", 6, "40 lb", "Armour"),
    ("Splint mail", "75 gp", 4, "45 lb", "Armour"),
    ("Studded leather", "30 gp", 7, "20 lb", "Armour"),
    ("Shield", "10 gp", 9, "10 lb", "Shield"),
    ("Helmet", "10 gp", 9, "5 lb", "Other"),
    ("Horse barding", "150 gp", 5, "60 lb", "Other"),
]

# name, cost, weight
EQUIPMENT = [
    ("Arrows, quiver of 20", "5 gp", "3 lb"),
    ("Quarrels, heavy, case of 10", "3 gp", "1 lb"),
    ("Quarrels, light, case of 10", "3 ep", "1 lb"),
    ("Sling bullets, 10", "free", "5 lb"),
]


def item(kind, name, description, ruleset, stats):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": "LabyrinthLord", "implementation": {ruleset: {"Stats": stats}}}],
    }


def weapon(entry):
    name, cost, damage, weight, kind, two_handed, ranges = entry
    stats = {"Damage": damage, "Kind": kind, "Two Handed": two_handed, "Bonus": 0, "Cost": cost, "Weight": weight}
    if ranges:
        stats["Short Range"], stats["Medium Range"], stats["Long Range"] = ranges
    else:
        stats["Short Range"] = stats["Medium Range"] = stats["Long Range"] = 0
    if kind == "Missile":
        text = "A missile weapon. Roll to hit with DEX."
    elif kind == "Thrown":
        text = "A melee weapon that can also be thrown."
    else:
        text = "A melee weapon. Roll to hit and damage with STR."
    if two_handed:
        text += " Needs both hands."
    return item("Weapons", name, text, "weaponStats", stats)


def armour(entry):
    name, cost, ac, weight, kind = entry
    stats = {"Kind": kind, "AC": ac, "Bonus": 0, "Cost": cost, "Weight": weight}
    if kind == "Shield":
        text = "Lowers armour class by one."
    elif kind == "Other":
        text = "Worn gear that does not set the wearer's armour class."
    else:
        text = "Body armour: armour class %d while worn." % ac
    return item("Armour", name, text, "armourStats", stats)


def equipment(entry):
    name, cost, weight = entry
    return item("Equipment", name, "Ammunition.", "equipmentStats", {"Cost": cost, "Weight": weight})


def main():
    library = {
        "name": "Labyrinth Lord gear",
        "url": "/systems/labyrinthlord/labyrinthlord.json",
        "gamemaster": "",
        "description": "Weapons, armour and ammunition with their Labyrinth Lord costs, damage, armour class, ranges and weights. Numbers only; descriptions are our own words.",
        "entities": [weapon(w) for w in WEAPONS] + [armour(a) for a in ARMOUR] + [equipment(e) for e in EQUIPMENT],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote %d items to %s" % (len(library["entities"]), OUT))


if __name__ == "__main__":
    main()
