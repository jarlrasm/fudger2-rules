#!/usr/bin/env python3
"""Write systems/mutantcityblues/mutantcityblues-gumshoe-srd.json, the Mutant City Blues system's built-in library.

It holds only rules from the GUMSHOE SRD (Pelgrane Press, CC BY 3.0, version 3): the weapon damage
modifiers (SRD p. 58), range limits (p. 62), which weapons cut or stab (p. 61, for armour) and the body armour (p. 61). Descriptions are in our
own words. Nothing from the Mutant City Blues books is included.
See systems/mutantcityblues/LICENSE-mutantcityblues.md.
"""
import json
import pathlib

SYSTEM = "Mutant City Blues"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "mutantcityblues" / "mutantcityblues-gumshoe-srd.json"

WEAPONS = [
    ("Fist or kick", "Scuffling", -2, 0, False, "A bare-handed blow."),
    ("Knife", "Scuffling", -1, 0, True, "A blade small enough to hide."),
    ("Police baton", "Scuffling", -1, 0, False, "A nightstick or a telescoping baton."),
    ("Small improvised weapon", "Scuffling", -1, 0, False, "A bottle, a hammer, a lamp, whatever is to hand."),
    ("Heavy club", "Scuffling", 0, 0, False, "A baseball bat, a crowbar or a fire axe handle."),
    ("Machete", "Scuffling", 0, 0, True, "A long chopping blade."),
    ("Sword", "Scuffling", 1, 0, True, "A real blade, not a wall decoration."),
    ("Light firearm", "Shooting", 0, 50, False, "A pistol, revolver or shotgun. Accurate out to about fifty metres; 2 more damage at point blank."),
    ("Heavy firearm", "Shooting", 1, 100, False, "A hunting rifle or other big gun. Accurate out to about a hundred metres; 2 more damage at point blank."),
]

ARMOUR = [
    ("Light body armour", 2, 1, "A police-style protective vest: heavy, hot and conspicuous."),
    ("Military body armour", 3, 0, "Military-grade protection against bullets, even heavier and more conspicuous. The SRD gives only its value against bullets."),
]


def ruleset(name, stats):
    return [{"system": SYSTEM, "implementation": {name: {"Stats": stats}}}]


def item(kind, name, text, rules, page):
    return {
        "type": kind,
        "name": name,
        "description": text,
        "images": {},
        "rulesets": rules,
        "references": [{"document": "gsrd", "page": page}],
    }


def main():
    entities = (
        [item("Weapons", n, t, ruleset("mcbWeaponStats", {"Ability": a, "Damage": d, "Range": r, "Edged": e}), 58) for n, a, d, r, e, t in WEAPONS]
        + [item("Armour", n, t, ruleset("mcbArmourStats", {"Against Bullets": b, "Against Blades": c}), 61) for n, b, c, t in ARMOUR]
    )
    library = {
        "name": "GUMSHOE SRD for the HCIU",
        "description": "Weapon damage modifiers and body armour from the GUMSHOE SRD by Pelgrane Press (https://pelgranepress.com/2013/10/24/the-gumshoe-system-reference-document/), developed, written and edited by Robin D. Laws with additional material by Kenneth Hite and Kevin Kulp, licensed under CC BY 3.0. Descriptions are our own words. The SRD PDF is the one shipped with the Trail of Cthulhu system. No text from Mutant City Blues is included.",
        "url": "/systems/mutantcityblues/mutantcityblues-gumshoe-srd.json",
        "gamemaster": "",
        "documents": [{"key": "gsrd", "name": "GUMSHOE SRD", "url": "/systems/trailcthulhu/gumshoe-srd.pdf", "public": True}],
        "entities": entities,
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
