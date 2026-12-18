#!/usr/bin/env python3
"""Write systems/nba/nba-gumshoe-srd.json, the Night's Black Agents system's built-in library.

It holds only rules from the GUMSHOE SRD (Pelgrane Press, CC BY 3.0): the weapon damage
modifiers (SRD p. 58) and range limits (p. 62), the body armour (p. 61), the example combat
options (Called Shots p. 63, Mook Shield p. 64, Martial Arts p. 64) and the example cherry
(p. 45), as library items with short descriptions in our own words. The SRD PDF already
shipped with the Trail of Cthulhu system is listed as a document. Nothing from the Night's
Black Agents books is included. See systems/nba/LICENSE-nba.md.
"""
import json
import pathlib

SYSTEM = "NightsBlackAgents"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "nba" / "nba-gumshoe-srd.json"

WEAPONS = [
    ("Fist or kick", "Hand to Hand", "Melee", -2, "A bare-handed blow."),
    ("Knife", "Weapons", "Melee", -1, "A blade small enough to hide."),
    ("Police baton", "Weapons", "Melee", -1, "A nightstick, cosh or extendable baton."),
    ("Small improvised weapon", "Weapons", "Melee", -1, "A bottle, an ashtray, whatever is to hand."),
    ("Heavy club", "Weapons", "Melee", 0, "A cudgel, a crowbar or a baseball bat."),
    ("Machete", "Weapons", "Melee", 0, "A long chopping blade."),
    ("Sword", "Weapons", "Melee", 1, "A sabre, a katana or a sword cane."),
    ("Light firearm", "Shooting", "Near", 0, "A small pistol or light shotgun. Accurate out to about fifty metres."),
    ("Heavy firearm", "Shooting", "Long", 1, "A rifle or big-bore gun. Accurate out to about a hundred metres."),
]

ARMOUR = [
    ("Light body armour", 2, 1, "A police-style vest: heavy, hot and conspicuous."),
    ("Military body armour", 3, 0, "Military-grade protection against bullets, even heavier and more conspicuous. The SRD gives only its value against bullets."),
]

OPTIONS = [
    ("Combat Options", "Called shot", "Shooting", 0, "", 63,
     "Aim for a body part or an object. The Director raises the target's Hit Threshold by 1 to 4, from a large carried object (+1) to an eye (+4). A hit to the head, throat or chest of an ordinary person adds 2 damage, the heart 3. A target already hurt can be put to -6 Health for 6 more points from the fighting pool, and one seriously wounded killed for another 6."),
    ("Combat Options", "Mook Shield", "Hand to Hand", 8, "3 Hand-to-Hand (point-blank), or 3 Hand-to-Hand and 2 Athletics (close)", 64,
     "Grab a nearby minion and hold them between you and the guns. Pay the points, then make a Hand-to-Hand attack on the mook. On a hit, shots that miss you hit the mook until your next turn, the mook soaks 4 points of each bullet that hits you, and you count as in full cover. Firing from behind them costs 3 Shooting."),
    ("Combat Options", "Martial arts", "Hand to Hand", 8, "", 64,
     "Name the martial arts you trained in. Once a fight, a short vivid description of your moves refreshes 4 Hand-to-Hand, or 5 for a particularly good one."),
    ("Cherries", "Crackers' crypto", "Digital Intrusion", 8, "", 45,
     "With Digital Intrusion 8 or more you get a free point of Cryptography, and you can encrypt the team's electronic messages against anything short of a national signals agency."),
]


def ruleset(name, stats):
    return [{"system": SYSTEM, "implementation": {name: {"Stats": stats}}}]


BLUNT = {"Fist or kick", "Police baton", "Small improvised weapon", "Heavy club"}


def weapon(name, ability, reach, damage, text):
    stats = {"Ability": ability, "Range": reach, "Damage": damage}
    if name in BLUNT:
        stats["Blunt"] = True
    if ability == "Shooting":
        stats.update({"Point Blank": damage + 2, "Close": damage, "Near": damage, "Long": damage})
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


def option(kind, name, ability, prerequisite, cost, page, text):
    return {
        "type": kind,
        "name": name,
        "description": text,
        "images": {},
        "rulesets": ruleset("optionStats", {"Ability": ability, "Prerequisite": prerequisite, "Cost": cost}),
        "references": [{"document": "gsrd", "page": page}],
    }


def main():
    library = {
        "name": "GUMSHOE SRD for spy thrillers",
        "description": "Weapon damage modifiers, body armour, example combat options and an example cherry from the GUMSHOE SRD by Pelgrane Press (https://pelgranepress.com/2013/10/24/the-gumshoe-system-reference-document/), developed, written and edited by Robin D. Laws with additional material by Kenneth Hite and Kevin Kulp, licensed under CC BY 3.0. Descriptions are our own words. No text from the vampire spy thriller rulebook is included.",
        "url": "/systems/nba/nba-gumshoe-srd.json",
        "gamemaster": "",
        "documents": [{"key": "gsrd", "name": "GUMSHOE SRD", "url": "/systems/trailcthulhu/gumshoe-srd.pdf", "public": True}],
        "entities": [weapon(*w) for w in WEAPONS] + [armour(*a) for a in ARMOUR] + [option(*o) for o in OPTIONS],
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
