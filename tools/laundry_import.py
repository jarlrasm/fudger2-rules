"""Builds The Laundry's built-in library from the Basic Roleplaying library.

The Laundry RPG (Cubicle 7, 2010) runs on Chaosium's Basic Roleplaying. Its own
text is not open, but the Basic Roleplaying ORC Content Document is, and
systems/brp/brp.json already holds its weapons and creatures (made by
tools/brp_import.py). This takes the ones that fit a modern occult-espionage
game: the modern melee, missile and explosive weapons, the historic melee
weapons a field agent might pick up, and the horror, alien and modern-people
creatures. It rewrites them for The Laundry's rulesets (lauWeapon and
lauCreature) and keeps their text and pictures as they are.

    python3 -I tools/laundry_import.py systems/brp/brp.json systems/laundry/laundry.json
"""

import json
import sys

SOURCE = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "The Laundry"

WEAPON_CATEGORIES = {"Modern Melee Weapons", "Modern Missile Weapons", "Modern Explosives", "Historic Melee Weapons"}

CREATURES = {
    "Ghoul": "Autonome", "Mummy": "Autonome", "Vampire": "Autonome", "Werewolf, Hybrid Form": "Autonome",
    "Werewolf, Wolf Form": "Autonome", "Zombie": "Exonome", "Angel": "Exonome", "Demon, Greater": "Exonome",
    "Demon, Lesser": "Exonome", "Air Elemental": "Exonome", "Earth Elemental": "Exonome",
    "Fire Elemental": "Exonome", "Water Elemental": "Exonome", "Alien, Grey": "Exonome",
    "Alien, Xenomorph": "Exonome", "Blob": "Exonome", "Criminal Mastermind": "Human", "Detective": "Human",
    "Maniac": "Human", "Police Officer": "Human", "Priest": "Human", "Psychic": "Human", "Soldier": "Human",
    "Sorcerer": "Human", "Spy": "Human", "Thug": "Human",
}


def weapon(entity):
    stats = entity["rulesets"][0]["implementation"]["brpWeapon"]["Stats"]
    if stats.get("Category") not in WEAPON_CATEGORIES:
        return None
    return {**entity, "rulesets": [{"system": SYSTEM, "implementation": {"lauWeapon": {"Stats": dict(stats)}}}]}


def creature(entity):
    if entity["name"] not in CREATURES:
        return None
    old = entity["rulesets"][0]["implementation"]["creatureTable"]
    stats = dict(old["Stats"])
    stats["Type"] = CREATURES[entity["name"]]
    return {**entity, "rulesets": [{"system": SYSTEM, "implementation": {"lauCreature": {**old, "Stats": stats}}}]}


def main():
    source = json.load(open(SOURCE, encoding="utf-8"))
    entities = []
    for entity in source["entities"]:
        made = weapon(entity) if entity["type"] == "Weapons" else creature(entity) if entity["type"] == "Creature" else None
        if made:
            entities.append(made)
    library = {
        "name": "The Laundry: Basic Roleplaying weapons and creatures",
        "description": "Modern and historic weapons and horror, alien and modern-people creatures from Basic Roleplaying: Universal Game Engine (Chaosium Inc.), from the Basic Roleplaying ORC Content Document, licensed under the ORC License. Nothing here is from The Laundry's own books. See LICENSE-laundry.md.",
        "url": "/systems/laundry/laundry.json",
        "gamemaster": "",
        "entities": entities,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(len(entities), "items")


main()
