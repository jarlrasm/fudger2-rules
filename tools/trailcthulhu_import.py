#!/usr/bin/env python3
"""Write systems/trailcthulhu/gumshoe-srd.json, the Trail of Cthulhu system's built-in library.

It holds only rules from the GUMSHOE SRD (Pelgrane Press, CC BY 3.0): the weapon damage
modifiers of the Fighting section (SRD p. 58) and the body armour of the Armor section (p. 61),
as library items with short descriptions in our own words, plus the SRD itself as a document.
Nothing from the Trail of Cthulhu books is included. See systems/trailcthulhu/LICENSE-trailcthulhu.md.
"""
import json
import pathlib

SYSTEM = "TrailOfCthulhu"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "trailcthulhu" / "gumshoe-srd.json"

WEAPONS = [
    ("Fist or kick", "Scuffling", "Melee", -2, "A bare-handed blow."),
    ("Knife", "Weapons", "Melee", -1, "A blade small enough to hide."),
    ("Police baton", "Weapons", "Melee", -1, "A nightstick or cosh."),
    ("Small improvised weapon", "Weapons", "Melee", -1, "A bottle, a candlestick, whatever is to hand."),
    ("Heavy club", "Weapons", "Melee", 0, "A cudgel, a fireplace poker or a cricket bat."),
    ("Machete", "Weapons", "Melee", 0, "A long chopping blade."),
    ("Sword", "Weapons", "Melee", 1, "A sabre, a sword cane or an old cavalry blade."),
    ("Light firearm", "Firearms", "Near", 0, "A pistol, revolver or small shotgun. Accurate out to about fifty metres."),
    ("Heavy firearm", "Firearms", "Long", 1, "A rifle or big-bore gun. Accurate out to about a hundred metres."),
]

ARMOUR = [
    ("Light body armour", 2, 1, "A police-style protective vest: heavy, hot and conspicuous."),
    ("Military body armour", 3, 0, "Military-grade protection against bullets, even heavier and more conspicuous. The SRD gives only its value against bullets."),
]


def ruleset(name, stats):
    return [{"system": SYSTEM, "implementation": {name: {"Stats": stats}}}]


BLUNT = {"Fist or kick", "Police baton", "Small improvised weapon", "Heavy club"}


def weapon(name, ability, reach, damage, text):
    stats = {"Ability": ability, "Range": reach, "Damage": damage}
    if name in BLUNT:
        stats["Blunt"] = True
    if ability == "Firearms":
        stats.update({"Point Blank": damage + 2, "Near": damage, "Long": damage})
    return {
        "type": "Weapons",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": ruleset("weaponStats", stats),
        "references": [{"document": "gsrd", "page": 58}],
    }


def armour(name, bullets, blades, text):
    return {
        "type": "Armour",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": ruleset("armourStats", {"Against Bullets": bullets, "Against Blades": blades}),
        "references": [{"document": "gsrd", "page": 61}],
    }


def main():
    library = {
        "name": "GUMSHOE SRD",
        "description": "Weapon damage modifiers and body armour from the GUMSHOE SRD by Pelgrane Press (https://pelgranepress.com/2013/10/24/the-gumshoe-system-reference-document/), developed, written and edited by Robin D. Laws with additional material by Kenneth Hite and Kevin Kulp, licensed under CC BY 3.0. The SRD itself is included as a PDF with its one image removed. No Trail of Cthulhu text is included.",
        "url": "/systems/trailcthulhu/gumshoe-srd.json",
        "gamemaster": "",
        "documents": [{"key": "gsrd", "name": "GUMSHOE SRD", "url": "/systems/trailcthulhu/gumshoe-srd.pdf", "public": True}],
        "entities": [weapon(*w) for w in WEAPONS] + [armour(*a) for a in ARMOUR],
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
