#!/usr/bin/env python3
"""Write systems/lotfp/lotfp.json: the weapon and armour numbers of Lamentations of
the Flame Princess Rules & Magic (damage, cost, ranges, armour class, encumbrance),
with no text from the book. The numbers were checked against two fan sources: the
Jeff's Gameblog post "LotFP vs BX - weapons & armor" (jrients.blogspot.com, 2016) and
the open-source LotFP encumbrance helper (github.com/8kto/ttrpg-lotfp-helpers).
Descriptions are our own words. Prices are city prices in silver pieces."""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "systems", "lotfp", "lotfp.json")

SYSTEM = "LotFP"

# name, cost, damage, kind, size, two-handed, second rank, (short, medium, long),
# AC ignored, penalty vs AC 15, description
WEAPONS = [
    ("Great weapon", "50 sp", "1d10", "Melee", "Oversized", True, False, None, 0, 0,
     "A two-handed sword, maul or great axe."),
    ("Medium weapon", "20 sp", "1d8", "Melee", "Regular", False, False, None, 0, 0,
     "A one-handed sword, mace or battle axe."),
    ("Small weapon", "10 sp", "1d6", "Melee", "Regular", False, False, None, 0, 0,
     "A short sword, hand axe or war hammer."),
    ("Minor weapon", "5 sp", "1d4", "Melee", "Regular", False, False, None, 0, -2,
     "A dagger or club. Clumsy against a well armoured foe."),
    ("Rapier", "15 sp", "1d8", "Melee", "Regular", False, False, None, 0, -2,
     "A light thrusting sword that struggles against heavy armour."),
    ("Spear", "5 sp", "1d6", "Melee", "Regular", False, True, None, 0, 0,
     "Strikes from the second rank and can be set against a charge."),
    ("Polearm", "30 sp", "1d8", "Melee", "Oversized", True, True, None, 0, 0,
     "A halberd or bill. Strikes from the second rank, can be set against a charge, and bites better into plate."),
    ("Lance", "30 sp", "1d10", "Melee", "Oversized", True, True, None, 0, 0,
     "Held in one hand only when charging on horseback; on foot it fights like a pike."),
    ("Staff", "5 sp", "1d4", "Melee", "Regular", True, False, None, 0, 0,
     "A walking staff, held in both hands."),
    ("Whip", "10 sp", "1d3", "Melee", "Regular", False, False, None, 0, 0,
     "Reaches 10 feet, but does nothing against a target in real armour."),
    ("Cestus", "10 sp", "1d3", "Melee", "Negligible", False, False, None, 0, 0,
     "A weighted fighting glove."),
    ("Garrote", "5 sp", "1d6", "Melee", "Negligible", False, False, None, 0, 0,
     "Used only from surprise or in a grapple, then chokes every round."),
    ("Longbow", "45 sp", "1d6", "Missile", "Oversized", True, False, (50, 600, 900), 0, 0,
     "A tall bow for long shots."),
    ("Shortbow", "25 sp", "1d6", "Missile", "Regular", True, False, (50, 300, 450), 0, 0,
     "A short hunting bow."),
    ("Heavy crossbow", "30 sp", "1d8", "Missile", "Oversized", True, False, (50, 200, 600), 4, 0,
     "Shoots once every three rounds and punches through 4 points of armour class."),
    ("Light crossbow", "25 sp", "1d6", "Missile", "Regular", True, False, (50, 150, 400), 2, 0,
     "Shoots every other round and punches through 2 points of armour class."),
    ("Sling", "1 sp", "1d4", "Missile", "Negligible", False, False, (50, 300, 450), 0, 0,
     "Lead bullets go the full range, stones half as far."),
    ("Dart", "1 sp", "1d4", "Missile", "Regular", False, False, (10, 20, 30), 0, 0,
     "A small throwing dart."),
    ("Rock", "", "1d2", "Missile", "Negligible", False, False, (10, 20, 30), 0, 0,
     "Whatever is lying around."),
]

# name, cost, kind, AC, melee bonus, ranged bonus, encumbrance points, description
ARMOUR = [
    ("Leather armor", "25 sp", "Armor", 14, 0, 0, 0, "Boiled leather. Light and cheap."),
    ("Chain armor", "100 sp", "Armor", 16, 0, 0, 1, "A mail shirt. Knights and veterans wear it; it weighs a point of encumbrance."),
    ("Plate armor", "1000 sp", "Armor", 18, 0, 0, 2, "A full harness for the rich and important. Two points of encumbrance."),
    ("Shield", "10 sp", "Shield", 14, 1, 2, 1, "Better against arrows than against blades. A point of encumbrance."),
]


def weapon(row):
    name, cost, damage, kind, size, two, second, ranges, pierce, penalty, text = row
    short, medium, long_ = ranges if ranges else (0, 0, 0)
    return {
        "type": "Weapons",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": [{
            "system": SYSTEM,
            "implementation": {"lotfpWeaponStats": {"Stats": {
                "Kind": kind,
                "Damage": damage,
                "Short Range": short,
                "Medium Range": medium,
                "Long Range": long_,
                "AC Ignored": pierce,
                "Penalty vs AC 15": penalty,
                "Size": size,
                "Two Handed": two,
                "Second Rank": second,
                "Cost": cost,
            }}},
        }],
    }


def armour(row):
    name, cost, kind, ac, melee, ranged, points, text = row
    return {
        "type": "Armor",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": [{
            "system": SYSTEM,
            "implementation": {"lotfpArmorStats": {"Stats": {
                "Kind": kind,
                "AC": ac,
                "Melee Bonus": melee,
                "Ranged Bonus": ranged,
                "Encumbrance Points": points,
                "Cost": cost,
            }}},
        }],
    }


def main():
    library = {
        "name": "LotFP arms and armor",
        "url": "/systems/lotfp/lotfp.json",
        "gamemaster": "",
        "description": "Weapons, shields and armour with their Lamentations of the Flame Princess damage, armour class, ranges, encumbrance and city prices in silver. Numbers only; descriptions are our own words.",
        "entities": [weapon(w) for w in WEAPONS] + [armour(a) for a in ARMOUR],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
