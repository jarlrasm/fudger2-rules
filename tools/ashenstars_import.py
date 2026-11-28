#!/usr/bin/env python3
"""Write systems/ashenstars/ashenstars-gumshoe-srd.json, the GUMSHOE space opera system's built-in library.

It holds only rules from the GUMSHOE SRD (Pelgrane Press, CC BY 3.0): the weapon damage
modifiers (SRD p. 58), the sample viroware enhancement (p. 45) and the sample alien creature
stat block (p. 83), as library items with short descriptions in our own words. The SRD PDF
already shipped with the Trail of Cthulhu system is listed as a document. Nothing from the
space opera rulebook itself is included, and the SRD's trademark terms keep its name out of
the library. See systems/ashenstars/LICENSE-ashenstars.md.
"""
import json
import pathlib

SYSTEM = "AshenStars"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "ashenstars" / "ashenstars-gumshoe-srd.json"

WEAPONS = [
    ("Fist or kick", "Scuffling", "Melee", -2, "A bare-handed blow."),
    ("Knife", "Scuffling", "Melee", -1, "A short blade or a shiv."),
    ("Baton", "Scuffling", "Melee", -1, "A security officer's stick."),
    ("Small improvised weapon", "Scuffling", "Melee", -1, "A bottle, a wrench, whatever is to hand."),
    ("Heavy club", "Scuffling", "Melee", 0, "A cudgel or a length of pipe."),
    ("Machete", "Scuffling", "Melee", 0, "A long chopping blade."),
    ("Sword", "Scuffling", "Melee", 1, "A long blade."),
    ("Light sidearm", "Shooting", "Near", 0, "A light personal gun. The SRD's light firearm."),
    ("Heavy gun", "Shooting", "Long", 1, "A rifle or heavy beam gun. The SRD's heavy firearm."),
]


def ruleset(name, values):
    return [{"system": SYSTEM, "implementation": {name: values}}]


def weapon(name, ability, reach, damage, text):
    stats = {"Ability": ability, "Range": reach, "Damage": damage}
    if ability == "Shooting":
        stats.update({"Point Blank": damage + 2, "Close": damage, "Near": damage, "Long": damage})
    return {
        "type": "Weapons",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": ruleset("weaponStats", {"Stats": stats}),
        "references": [{"document": "gsrd", "page": 58}],
    }


def ability(rating):
    return {"Rating": rating, "Pool": rating}


DOMINATOR = {
    "type": "Viroware",
    "name": "Dominator",
    "description": "Engineered pheromones that make people treat you as the one in charge. When a talk with a supporting character goes against you, spend 4 points from Bureaucracy, Cop Talk, Downside, Interrogation or Intimidation, mixed as you like, and the GM plays them as if you had the upper hand. They must be within 4 m when you start.",
    "images": {},
    "rulesets": ruleset("implantStats", {"Stats": {"Upkeep": 1, "Ability": "Bureaucracy, Cop Talk, Downside, Interrogation, Intimidation"}}),
    "references": [{"document": "gsrd", "page": 45}],
}

LIPOVORE = {
    "type": "Creature",
    "name": "Lipovore",
    "description": "A fat-eating alien that passes itself off as one of the crowd with disguise tech.",
    "images": {},
    "rulesets": ruleset("creatureTable", {
        "Profile": {
            "Kind": "Alien",
            "Hit Threshold": 3,
            "Alertness Modifier": 2,
            "Stealth Modifier": 2,
            "Savvy Modifier": 2,
            "Typical Tech": "Disguiser, personal bluffer, tether",
        },
        "Abilities": {
            "Athletics": ability(6),
            "Health": ability(18),
            "Scuffling": ability(12),
            "Shooting": ability(8),
            "Other Abilities": "One shipboard ability at 8 and another at 4",
        },
        "Weapons": [
            {"Name": "Punch", "Ability": "Scuffling", "Damage": 2, "Range": "Melee"},
            {"Name": "Disruption pistol", "Ability": "Shooting", "Damage": 1, "Range": "Near"},
        ],
        "Notes": {"Special": "At -12 Health it falls into a coma deep enough to pass for death."},
    }),
    "references": [{"document": "gsrd", "page": 83}],
}


def main():
    library = {
        "name": "GUMSHOE SRD for space opera",
        "description": "Weapon damage modifiers, a sample viroware enhancement and a sample alien from the GUMSHOE SRD by Pelgrane Press (https://pelgranepress.com/2013/10/24/the-gumshoe-system-reference-document/), developed, written and edited by Robin D. Laws with additional material by Kenneth Hite and Kevin Kulp, licensed under CC BY 3.0. Descriptions are our own words. No text from the space opera rulebook is included.",
        "url": "/systems/ashenstars/ashenstars-gumshoe-srd.json",
        "gamemaster": "",
        "documents": [{"key": "gsrd", "name": "GUMSHOE SRD", "url": "/systems/trailcthulhu/gumshoe-srd.pdf", "public": True}],
        "entities": [weapon(*w) for w in WEAPONS] + [DOMINATOR, LIPOVORE],
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
