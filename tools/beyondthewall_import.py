#!/usr/bin/env python3
"""Write systems/beyondthewall/beyondthewall.json.

Creatures: the stat blocks of the free "Beyond the Cave" (2014) and "Tails and Paws"
(2019) playbook packs from flatlandgames.com/btw/downloads/. Both declare: "All proper
nouns, names, product line, trade dress, and art is Product Identity. Everything else
is open game content." (OGL 1.0a). The numbers and trait rules are used as open game
content; the creatures' names are Product Identity, so each gets a plain descriptive
name of our own, and the descriptions are our own words. Spell names and character
names in the notes are left out. Reynard is left out (a named character).

Weapons and armour: a few common items with the damage dice and armour bonuses the
game uses (leather armour +2 AC is in the Village Bear playbook; the others are from
published play reports of the core book). Numbers only, descriptions our own.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "systems", "beyondthewall", "beyondthewall.json")

SYSTEM = "BeyondTheWall"

# name, hit dice, hp, ac, alignment, xp, [(attack name, bonus, damage, range)], traits, description, source
CREATURES = [
    ("Greater bear, fallen", "5d10", 28, 16, "Chaotic", 275,
     [("Claw", 5, "1d6", 0), ("Bite", 5, "1d8", 0)],
     "Speech: speaks the tongues of men.\nSwift: with enough foes close by it may claw twice and bite once a round, each foe at most once.",
     "A talking bear of the deep woods that has turned on humankind and hunts villagers.",
     "Beyond the Cave"),
    ("Bear spirit", "10d8", 45, 19, "Neutral", 2600,
     [("Claw", 10, "1d8", 0), ("Bite", 10, "1d12", 0)],
     "Incorporeal: has no body; only magic and silver can harm it.\nSwift: may claw twice and bite once a round against enough nearby foes.\nTrue Name: knowing its true name gives power over it.",
     "An old spirit of the wild that guards bear tribes and sometimes guides lost travellers.",
     "Beyond the Cave"),
    ("Greater bear cub", "2d10", 9, 13, "Neutral", 50,
     [("Claw", 2, "1d4", 0), ("Bite", 2, "1d6", 0)],
     "Speech: speaks the tongues of men.\nSwift: may claw twice and bite once a round against enough nearby foes.",
     "A young talking bear living alone in the woods near the village.",
     "Beyond the Cave"),
    ("Bear mystic", "6d8", 27, 15, "Neutral", 520,
     [("Claw", 6, "1d6", 0), ("Bite", 6, "1d8", 0)],
     "Magic: casts six spells a day, favouring entangling plants and fear.\nSpeech: speaks the tongues of men.\nSwift: may claw twice and bite once a round against enough nearby foes.",
     "A wise old she-bear who leads and counsels a tribe of talking bears.",
     "Beyond the Cave"),
    ("Beast hunter", "4d8", 18, 14, "Chaotic", 160,
     [("Longbow", 3, "1d8", 300)],
     "Cruel Traps: sets clever traps, -2 to spot and -4 to escape.",
     "A cruel trapper who hunts talking beasts for sport and doesn't care who else his snares catch.",
     "Beyond the Cave"),
    ("Fox pup", "1d8", 5, 12, "Neutral", 15,
     [("Bite", 0, "1d4", 0)],
     "Magical Affinity: helping with a ritual gives the caster +2 to the roll.",
     "An orphaned fox kit, clever and touched by magic, alone near the village.",
     "Tails and Paws"),
    ("Old fox sage", "6d8", 27, 16, "Neutral", 460,
     [("Bite", 3, "1d6", 0)],
     "Great Knowledge: tells lore of the world; the asker makes a CHA check, and the margin sets how true it is.\nMagical Affinity: helping with a ritual gives the caster +2 to the roll.\nRitual Caster: casts rituals as a level 6 mage, with INT and WIS 12.",
     "A grey fox who has seen much of the world and now distrusts visitors to his burrow.",
     "Tails and Paws"),
    ("Werefox", "4d8", 18, 15, "Chaotic", 220,
     [("Bite", 3, "1d6", 0)],
     "Dangerous Jaws: may bite twice a round.\nShapeshift: may take the shape of an ordinary man or woman.\nSpread Curse: anyone who loses half their hit points to its attacks becomes a werefox unless cured.",
     "A proud and wicked shapeshifter who hunts people for sport; its lands grow dark and cursed.",
     "Tails and Paws"),
]

# name, damage, kind, range (ft), description
WEAPONS = [
    ("Dagger", "1d4", "Thrown", 30, "A long knife; can be thrown."),
    ("Staff", "1d6", "Melee", 0, "A stout walking staff."),
    ("Hammer", "1d6", "Melee", 0, "A smith's or war hammer."),
    ("Longsword", "1d8", "Melee", 0, "A knight's sword."),
    ("Longbow", "1d8", "Ranged", 0, "A tall hunting and war bow."),
]

# name, kind, AC bonus, description
ARMOR = [
    ("Leather armor", "Armor", 2, "Hardened leather."),
    ("Chainmail", "Armor", 4, "A shirt of iron rings."),
    ("Shield", "Shield", 1, "A wooden shield; it guards only against foes in front."),
]


def creature(c):
    name, hd, hp, ac, align, xp, attacks, traits, desc, source = c
    count = int(hd.split("d")[0])
    return {
        "type": "Creature",
        "name": name,
        "description": desc + " (From " + source + ", open game content.)",
        "images": {},
        "rulesets": [{
            "system": SYSTEM,
            "implementation": {
                "creatureTable": {
                    "Monster": {
                        "Hit Dice": hd, "HP": hp, "Max HP": hp, "AC": ac, "Alignment": align,
                        "XP": xp, "Initiative": count, "Saves As": min(20, count),
                    },
                    "Attacks": [{"Name": n, "Attack": b, "Damage": d, "Range": r} for (n, b, d, r) in attacks],
                    "Notes": {"Traits": traits},
                }
            },
        }],
    }


def weapon(w):
    name, damage, kind, rng, desc = w
    return {
        "type": "Weapons", "name": name, "description": desc, "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"btwWeaponStats": {"Stats": {
            "Damage": damage, "Kind": kind, "Range": rng, "Bonus": 0}}}}],
    }


def armor(a):
    name, kind, bonus, desc = a
    return {
        "type": "Armor", "name": name, "description": desc, "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"btwArmorStats": {"Stats": {
            "Kind": kind, "AC Bonus": bonus}}}}],
    }


def main():
    lib = {
        "name": "Beyond the Wall",
        "url": "/systems/beyondthewall/beyondthewall.json",
        "gamemaster": "",
        "description": "Creatures from the free Beyond the Cave and Tails and Paws playbook packs by Flatland Games, "
                       "open game content under the OGL 1.0a (names and descriptions are our own, since names are "
                       "Product Identity), and a few weapons and armours with their numbers. See LICENSE-beyondthewall.md.",
        "entities": [creature(c) for c in CREATURES] + [weapon(w) for w in WEAPONS] + [armor(a) for a in ARMOR],
    }
    with open(OUT, "w") as f:
        json.dump(lib, f, indent=1, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
