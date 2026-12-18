"""Build systems/iconsrpg/iconsrpg.json, the ICONS powers library.

The power names and their types are read from the Open Game Content of
ICONS (2010), as kept in https://github.com/open-ttrpg-library/icons-adoc
(chapters/powers.adoc). The descriptions are short summaries written for
this project, and the stats (attack, damage resistance, how many powers it
counts as) are this project's reading of the rules.

    python3 -I tools/iconsrpg_import.py <icons-adoc checkout> systems/iconsrpg
"""

import json
import re
import sys

SYSTEM = "ICONS Superpowered Roleplaying"
URL = "/systems/iconsrpg/iconsrpg.json"

TYPES = {
    "Alteration Powers": "Alteration",
    "Control Powers": "Control",
    "Defensive Powers": "Defensive",
    "Mental Powers": "Mental",
    "Movement Powers": "Movement",
    "Offensive Powers": "Offensive",
    "Sensory Powers": "Sensory",
}

# name: (attack, range, defence, summary)
POWERS = {
    "Ability Boost": ("None", "Personal", "None", "A group of six powers, one per ability. Once a scene, raise that ability to the power level for as many pages as the new level, then it drops one below normal for as long while you recover."),
    "Ability Increase": ("None", "Personal", "None", "Raise one ability by 2 for good, to at most 10. It counts as a power only through the raised ability, if that ends at 7 or more."),
    "Alter-Ego": ("None", "Personal", "None", "Change into a second, different character with one power fewer than this one."),
    "Alternate Form": ("None", "Personal", "None", "A group of powers: turn your body into energy, gas, liquid, stone, shadow or another substance, with the strengths and weaknesses that form brings."),
    "Aquatic": ("None", "Personal", "None", "Breathe and act underwater, and swim at a speed set by the level."),
    "Chameleon": ("None", "Personal", "None", "Blend into your surroundings; the level is added to tests to stay unseen while you hold still."),
    "Density": ("None", "Personal", "None", "Become denser to gain Strength and resist damage, or lighter to float and pass through small gaps, up to the level."),
    "Duplication": ("None", "Personal", "None", "Split into copies of yourself, more of them the higher the level; harm to a copy can come back to you."),
    "Extra Body Parts": ("None", "Personal", "None", "A group of powers: extra arms, a tail, wings, gills and the like, each giving its own advantage."),
    "Growth": ("None", "Personal", "None", "Grow larger, gaining Strength and resistance to damage as you grow, but becoming easier to hit."),
    "Invisibility": ("None", "Personal", "None", "Fade from sight; others need a test against the level to notice you, and you get the bonus of surprise."),
    "Phasing": ("None", "Personal", "None", "Pass through solid matter and let physical attacks pass through you while phased."),
    "Material Duplication": ("None", "Close", "None", "Make copies of objects you touch, larger or more complex ones at higher levels."),
    "Power Duplication": ("None", "Close", "None", "Copy another character's power at your power level for a time, after touching them."),
    "Power Theft": ("Touch", "Close", "None", "Take another character's power by touch, using it yourself while they lose it for a while."),
    "Shrinking": ("None", "Personal", "None", "Become smaller, harder to see and to hit, down to tiny sizes at high levels."),
    "Stretching": ("None", "Personal", "None", "Stretch your body to reach, wrap and squeeze, with reach and flexibility set by the level."),
    "Transformation": ("None", "Personal", "None", "Change into other shapes, from people to animals and objects, taking on their abilities up to the level."),
    "Alteration Ray": ("Ranged effect", "Visual", "None", "A group of powers: a ray that gives a target another power's effect, such as shrinking or turning to stone, on a hit."),
    "Animation": ("None", "Visual", "None", "Bring objects to life to act for you, with abilities up to the power level."),
    "Elemental Control": ("Blasting", "Visual", "None", "A group of powers: shape one element or energy, such as fire, ice, electricity or magnetism, for blasts, walls and other effects at the power level."),
    "Healing": ("None", "Close", "None", "Restore lost Stamina to another by touch, and help them recover from dying or lost Strength."),
    "Plant Control": ("None", "Visual", "None", "Make plants grow, move and grab at the power level, binding or striking targets."),
    "Power Nullification": ("Ranged effect", "Visual", "None", "Shut off another character's powers with a test of the level against their power level."),
    "Probability Control": ("None", "Visual", "None", "Bend chance, making unlikely things happen for good or ill; a source of lucky and unlucky breaks."),
    "Telekinesis": ("Blasting", "Visual", "None", "Move objects with your mind as if with Strength equal to the level, and strike or grab with that force."),
    "Time Control": ("None", "Visual", "None", "Speed up, slow down or stop time around you or a target, at the power level."),
    "Transmutation": ("None", "Visual", "None", "Change one substance into another, more of it and more exotic ones the higher the level."),
    "Wizardry": ("Blasting", "Visual", "None", "Cast spells: use other powers at the Wizardry level, one at a time, through magic and rituals."),
    "Absorption": ("None", "Personal", "None", "Soak up a kind of energy or force aimed at you and turn it into Stamina or a boost to an ability or power."),
    "Force Field": ("None", "Personal", "Damage resistance", "A personal field that takes the level off the damage of each attack. While you are stunned it can fail unless you hold it with Willpower."),
    "Immortality": ("None", "Personal", "None", "You come back from death after a while, sooner the higher the level."),
    "Immunity": ("None", "Personal", "None", "A group of powers: you are not affected by one thing, such as disease, poison, heat or cold."),
    "Invulnerability": ("None", "Personal", "Damage resistance", "Tough skin, armour or plating that takes the level off the damage of each attack; a hit cut below 0 has no effect."),
    "Life Support": ("None", "Personal", "None", "Go without air, food or sleep, and survive cold, heat, pressure or space, more of them at higher levels."),
    "Reflection": ("None", "Personal", "None", "Turn attacks of one kind back on the attacker, with a test of the level."),
    "Regeneration": ("None", "Personal", "None", "Heal quickly: regain Stamina each page and recover lost Strength far faster than normal."),
    "Resistance": ("None", "Personal", "None", "A group of powers: take the level off the effect of one kind of attack, such as fire, mental attacks or magic."),
    "Animal Control": ("Mental effect", "Visual", "None", "Speak with and command animals, with tests of the level against their Willpower."),
    "Astral Projection": ("None", "Personal", "None", "Leave your body as a spirit that travels fast and unseen, while your body lies helpless."),
    "Emotion Control": ("Mental effect", "Visual", "None", "Make targets feel an emotion such as fear, anger or calm, with a test of the level against their Willpower."),
    "Illusion": ("None", "Visual", "None", "Create false images and sounds that seem real; the target sees through them with a Willpower test against the level."),
    "Mental Blast": ("Mental", "Visual", "None", "A mental attack: test Willpower against the target's Willpower. It does the level in damage, ignores damage resistance, and can stun but not slam."),
    "Mind Control": ("Mental effect", "Visual", "None", "Take over a target's actions with a test of the level against their Willpower; a stronger success holds them longer."),
    "Mind Shield": ("None", "Personal", "None", "Your mind resists mental powers; the level is added to your defence against them."),
    "Possession": ("Mental effect", "Close", "None", "Enter and control another body, with a test of the level against the target's Willpower."),
    "Telepathy": ("Mental effect", "Visual", "None", "Read thoughts and speak mind to mind; reading an unwilling mind is a test of the level against their Willpower."),
    "Burrowing": ("None", "Personal", "None", "Dig through earth and rock at a speed set by the level, leaving a tunnel or not."),
    "Dimension Travel": ("None", "Personal", "None", "Travel to other dimensions and back, taking others along at higher levels."),
    "Flight": ("None", "Personal", "None", "Fly at a speed set by the level, from rooftop height to faster than sound."),
    "Leaping": ("None", "Personal", "None", "Jump great distances, set by the level."),
    "Super-Speed": ("None", "Personal", "None", "Move and act at great speed: run fast, add to initiative and dodge, and do several routine things in a panel."),
    "Swinging": ("None", "Personal", "None", "Swing from lines or webs between buildings at a speed set by the level."),
    "Teleportation": ("None", "Personal", "None", "Vanish and appear elsewhere, further and with more passengers the higher the level."),
    "Wall-Crawling": ("None", "Personal", "None", "Cling to walls and ceilings and move across them as easily as on the ground."),
    "Affliction": ("Touch", "Close", "None", "Give a target a fast-acting illness or poison by touch; each page test the level against their Strength, doing the level in damage on a success."),
    "Aura": ("None", "Personal", "None", "A damaging field around you: anyone touching you, or touched by you, takes the level in damage."),
    "Binding": ("Binding", "Visual", "None", "Trap a target in glue, ice, webbing or the like: test Coordination against their Coordination, read like wrestling; the binding has Strength equal to the level."),
    "Blast": ("Blasting", "Visual", "None", "Project a damaging blast: test Coordination against the target's Coordination and do the level in damage, as a blasting or shooting attack."),
    "Blinding": ("Ranged effect", "Visual", "None", "Blind a target with light, spray or the like: test Coordination against their Coordination; a moderate success blinds for a page, a major one for a page per level."),
    "Fast Attack": ("None", "Personal", "None", "Attack more than once in a panel: two attacks at levels 1 to 5, three at 6 and 7, four at 8 and up."),
    "Life Drain": ("Touch", "Close", "None", "Drain life by touch: take the level from the target's Stamina and add it to yours."),
    "Paralysis": ("Touch", "Close", "None", "Paralyse by touch: test the level against the target's Strength; a moderate success holds them a page, a major one a page per level."),
    "Strike": ("Bashing", "Close", "None", "A close combat attack such as claws or a weapon: test Prowess against the target. Slashing does the level in damage; bashing the level or Strength plus 1, whichever is more."),
    "Danger Sense": ("None", "Personal", "None", "Sense danger before it strikes; you are not surprised, with a test of the level for hidden threats."),
    "Detection": ("None", "Personal", "None", "A group of powers: sense one thing, such as magic, life, radiation or mutants, at a distance."),
    "ESP": ("None", "Visual", "None", "See and hear distant places as if you were there, further at higher levels."),
    "Interface": ("None", "Close", "None", "Talk to machines and computers with your mind, using and controlling them."),
    "Postcognition": ("None", "Personal", "None", "See the past of a place or object, further back at higher levels."),
    "Precognition": ("None", "Personal", "None", "Glimpse the future in visions; the GM gives hints of what may come."),
    "Supersenses": ("None", "Personal", "None", "A group of powers: senses beyond human ones, such as x-ray vision, infravision, radar or a keen sense of smell."),
}

COUNTS = {"Ability Increase": 0}


def read_powers(path):
    kind = None
    found = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip()
        if line.startswith("== "):
            kind = TYPES.get(line[3:].strip())
        elif line.startswith("=== ") and kind:
            title = line[4:]
            double = "(x2)" in title
            name = re.sub(r"\(x2\)|★", "", title).strip()
            found.append((name, kind, double, "★" in title))
    return found


def entity(name, kind, double, group):
    attack, range_, defence, summary = POWERS[name]
    counts = COUNTS.get(name, 2 if double else 1)
    return {
        "type": "Powers",
        "name": name,
        "description": summary + (" A power group: pick one power within it." if group and "group" not in summary else ""),
        "images": {},
        "rulesets": [
            {
                "system": SYSTEM,
                "implementation": {
                    "iconsPower": {
                        "Stats": {
                            "Type": kind,
                            "Attack": attack,
                            "Range": range_,
                            "Protection": defence,
                            "Counts as": counts,
                        }
                    }
                },
            }
        ],
    }


def main():
    source, out = sys.argv[1], sys.argv[2]
    powers = read_powers(f"{source}/chapters/powers.adoc")
    missing = [p[0] for p in powers if p[0] not in POWERS]
    unused = sorted(set(POWERS) - {p[0] for p in powers})
    if missing or unused:
        sys.exit(f"Summaries missing for {missing}, unused {unused}")
    library = {
        "name": "ICONS powers",
        "description": "The powers of ICONS Superpowered Roleplaying by type, named as in the Open Game Content of ICONS (2010, Steve Kenson), used under the Open Game License 1.0a (see LICENSE-iconsrpg.md) and summarised in short for this project. Set the level on each hero. ICONS is a trademark of Steve Kenson and Ad Infinitum Adventures; this library is not affiliated with them.",
        "url": URL,
        "gamemaster": "",
        "entities": [entity(*p) for p in powers],
    }
    with open(f"{out}/iconsrpg.json", "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{len(powers)} powers")


main()
