#!/usr/bin/env python3
"""Write systems/fearitself/fearitself-gumshoe-srd.json, the Fear Itself system's built-in library.

It holds only rules from the GUMSHOE SRD (Pelgrane Press, CC BY 3.0, version 3): the weapon damage
modifiers (SRD p. 58) and range limits (p. 62), the body armour (p. 61), the mental illnesses
(p. 74) and the monster special abilities with their point costs (pp. 81-82), here paid from
Aberrance instead of Tempus. Descriptions are in our own words. Nothing from the Fear Itself books
is included. See systems/fearitself/LICENSE-fearitself.md.
"""
import json
import pathlib

SYSTEM = "FearItself"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "fearitself" / "fearitself-gumshoe-srd.json"

WEAPONS = [
    ("Fist or kick", "Scuffling", -2, 0, "A bare-handed blow."),
    ("Knife", "Scuffling", -1, 0, "A blade small enough to hide."),
    ("Police baton", "Scuffling", -1, 0, "A nightstick or a telescoping baton."),
    ("Small improvised weapon", "Scuffling", -1, 0, "A bottle, a hammer, a lamp, whatever is to hand."),
    ("Heavy club", "Scuffling", 0, 0, "A baseball bat, a crowbar or a fire axe handle."),
    ("Machete", "Scuffling", 0, 0, "A long chopping blade."),
    ("Sword", "Scuffling", 1, 0, "A real blade, not a wall decoration."),
    ("Light firearm", "Shooting", 0, 50, "A pistol, revolver or shotgun. Accurate out to about fifty metres; 2 more damage at point blank."),
    ("Heavy firearm", "Shooting", 1, 100, "A hunting rifle or other big gun. Accurate out to about a hundred metres; 2 more damage at point blank."),
]

ARMOUR = [
    ("Light body armour", 2, 1, "A police-style protective vest: heavy, hot and conspicuous."),
    ("Military body armour", 3, 0, "Military-grade protection against bullets, even heavier and more conspicuous. The SRD gives only its value against bullets."),
]

ILLNESSES = [
    ("Post-traumatic stress", "Mundane", "Nightmares and constant alertness after an ordinary horror. Anything that recalls it calls for a Stability test against 4; a failure freezes you for a quarter of an hour and leaves you shaken for a day.", "Shrink treatment at the start of each scenario; three successes in a row, with three scenarios spent above 0 Stability, cure it."),
    ("Delusion", "Supernatural", "Some ordinary thing in the world no longer exists, and never did, as far as everyone else is concerned. The other players and the GM choose it.", "A Shrink test suppresses it until the next Stability loss; long treatment cures it."),
    ("Homicidal mania", "Supernatural", "You become certain that one of your companions is one of the things, and you know how to kill it.", "A Shrink test suppresses it until the next Stability loss; long treatment cures it."),
    ("Megalomania", "Supernatural", "You believe you succeed when you do not: the GM tells you one outcome and the table another.", "A Shrink test suppresses it until the next Stability loss; long treatment cures it."),
    ("Multiple personality", "Supernatural", "Under stress another player takes over the character as a different person.", "A Shrink test suppresses it until the next Stability loss; long treatment cures it."),
    ("Paranoia", "Supernatural", "The others seem to share secrets, signals and code words that you are not in on.", "A Shrink test suppresses it until the next Stability loss; long treatment cures it."),
    ("Selective amnesia", "Supernatural", "Something real happened that you cannot remember, and everyone keeps reminding you of it.", "A Shrink test suppresses it until the next Stability loss; long treatment cures it."),
]

POWERS = [
    ("Armour", 3, "Hide, bone or something stranger takes points off each instance of damage. Free when it is simply part of the body."),
    ("Awareness", 0, "Uncanny senses: hiding from it is harder."),
    ("Disguise", 1, "Looks like a different person for a while."),
    ("Distortion", 3, "Hard to pin down: its Hit Threshold goes up."),
    ("Electronic interference", 2, "Phones, cars and lights near it stop working."),
    ("Extra action", 2, "Acts twice this round."),
    ("Flight", 2, "Rises, hovers or flies. Free for a winged thing."),
    ("Fluid", 3, "Flows around blows and bullets; most physical attacks barely touch it."),
    ("Immaterial", 2, "Slips out of phase with the world and passes through walls."),
    ("Impersonation", 2, "Takes on the exact look and voice of someone the victims know."),
    ("Infection", 0, "Its touch or bite spreads a sickness."),
    ("Invisibility", 3, "Cannot be seen: its Hit Threshold and Stealth Modifier go up."),
    ("Lightning speed", 2, "Moves faster than anyone can follow."),
    ("Mental attack", 3, "Reaches into a mind; the victim tests Stability to resist being controlled or possessed. Cost varies with the hold it takes."),
    ("Regenerate", 2, "Knits its wounds and regains Health."),
    ("Shape-shift", 2, "Reshapes its body into something not human."),
    ("Spider climb", 1, "Walks on walls and ceilings."),
    ("Stealth", 0, "Hard to notice: Sense Trouble against it is harder."),
    ("Strength", 2, "Lifts, throws and breaks far beyond any person."),
    ("Summoning", 3, "Calls lesser things to its side."),
    ("Teleport", 2, "Vanishes and appears somewhere else nearby."),
    ("Unfeeling", 0, "Never hurt: it ignores the effects of low Health and always stays conscious."),
    ("Universal attack", 2, "Strikes everyone it wants to within reach; pays per target."),
    ("Venom", 2, "Its attack also poisons."),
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
        [item("Weapons", n, t, ruleset("fearitselfWeaponStats", {"Ability": a, "Damage": d, "Range": r}), 58) for n, a, d, r, t in WEAPONS]
        + [item("Armour", n, t, ruleset("fearitselfArmourStats", {"Against Bullets": b, "Against Blades": c}), 61) for n, b, c, t in ARMOUR]
        + [item("Mental Illnesses", n, t, ruleset("fearitselfIllnessStats", {"Cause": c, "Treatment": cure}), 74) for n, c, t, cure in ILLNESSES]
        + [item("Creature Powers", n, t, ruleset("fearitselfPowerStats", {"Cost": c, "Effect": t}), 81) for n, c, t in POWERS]
    )
    library = {
        "name": "GUMSHOE SRD for horror",
        "description": "Weapon damage modifiers, body armour, mental illnesses and monster special abilities (with costs paid from Aberrance) from the GUMSHOE SRD by Pelgrane Press (https://pelgranepress.com/2013/10/24/the-gumshoe-system-reference-document/), developed, written and edited by Robin D. Laws with additional material by Kenneth Hite and Kevin Kulp, licensed under CC BY 3.0. Descriptions are our own words. The SRD PDF is the one shipped with the Trail of Cthulhu system. No Fear Itself text is included.",
        "url": "/systems/fearitself/fearitself-gumshoe-srd.json",
        "gamemaster": "",
        "documents": [{"key": "gsrd", "name": "GUMSHOE SRD", "url": "/systems/trailcthulhu/gumshoe-srd.pdf", "public": True}],
        "entities": entities,
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
