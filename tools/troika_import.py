"""Writes systems/troika/troika.json, the built-in Troika! library.

The data is typed in here, not converted from a file. Numbers (damage charts,
spell costs, enemy Skill, Stamina, Initiative and Armour, background skill
ranks) were read from the free Troika! Quickstart Rules and, for the weapons
the quickstart does not chart (Longsword, Greatsword, Maul, Staff, Crossbow),
from the core book's background gear as listed by the Technical Grimoire
Troika generator. Every description is our own short summary: no book text
is copied. See systems/troika/LICENSE-troika.md.

    python3 tools/troika_import.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "systems" / "troika" / "troika.json"
SYSTEM = "Troika"

WEAPONS = [
    ("Sword", "Sword", False, "A blade for one hand: steady damage whatever the roll."),
    ("Longsword", "Longsword", False, "A longer blade that rewards a good roll."),
    ("Greatsword", "Greatsword", True, "A huge two-handed blade, poor on low rolls and brutal on high ones."),
    ("Axe", "Axe", False, "A hand axe or hatchet."),
    ("Knife", "Knife", False, "Small, quick and easy to hide. Every new character carries one."),
    ("Spear", "Spear", False, "A spear or lance: reliable reach."),
    ("Mace", "Mace", False, "A flanged club that cracks armour: ignores one point of it."),
    ("Polearm", "Polearm", True, "A glaive, halberd or bill. Needs both hands and ignores one point of armour."),
    ("Maul", "Maul", True, "A sledgehammer or great maul: weak glancing blows, terrible full ones."),
    ("Club", "Club", False, "A cudgel, bottle or table leg."),
    ("Staff", "Staff", True, "A walking staff swung in both hands."),
    ("Shield", "Shield", False, "Bashing with a shield. Carried, it also takes one point off damage rolls against you."),
    ("Bow", "Bow", True, "A bow and a quiver of arrows; pack the arrows near the top."),
    ("Crossbow", "Crossbow", True, "Slow to load, hard to stop."),
    ("Fusil", "Fusil", True, "A long plasmic rifle, also handy as a club. Six charges to a core; ignores one point of armour."),
    ("Pistolet", "Pistolet", False, "A hand-held energy weapon with eight shots to a core; ignores one point of armour."),
]

RANGED = {"Bow", "Crossbow", "Fusil", "Pistolet"}
IGNORES = {"Mace", "Polearm", "Fusil", "Pistolet"}

ARMOUR = [
    ("Light armour", 1, False, "Padding, leather or a coat of keys. Takes two slots."),
    ("Modest armour", 2, False, "Mail, scale or thick hide. Takes four slots."),
    ("Heavy armour", 3, False, "Plate and helm. Takes six slots."),
    ("Shield", 1, True, "Takes one point off damage rolls against the bearer, never below one. One slot."),
]

SPELLS = [
    ("Affix", "3", "Holds a living subject utterly still and unharmable for three minutes."),
    ("Amity", "4", "The target Tests their Luck or treats the wizard as an old friend."),
    ("Animate", "2", "A small object comes to life and obeys until the spell ends."),
    ("Assume Shape", "4", "The wizard becomes an object somewhere between a cup and a piano."),
    ("Babble", "2", "Muttered nonsense tangles the target's words."),
    ("Breach", "2", "Fire, stone, fog or goo can be shaped like clay for nine minutes."),
    ("Brittle Twigs", "2", "Snap a twig: the target Tests their Luck or a bone breaks."),
    ("Callous Strike", "1", "Attack a foe in clear sight from afar with a melee weapon, rolling versus as usual."),
    ("Cockroach", "5", "The target Tests their Luck or becomes a small creature, for good."),
    ("Cone of Air", "2", "The touched subject breathes fresh air anywhere for twelve minutes."),
    ("Darkness", "3", "A five-metre sphere of darkness for up to three minutes."),
    ("Diminish", "2", "Something Tests its Luck or shrinks to half its size for three minutes."),
    ("Drown", "4", "The target Tests their Luck or starts drowning on dry land, testing again each turn."),
    ("Earthquake", "5", "Everything within thirty metres Tests its Luck or falls into the cracks."),
    ("Ember", "2", "A bonfire's worth of flame appears within twelve metres, with a mind of its own."),
    ("Farseeing", "2", "Eyes that see for miles but nothing close, until the spell ends."),
    ("Fear", "1", "One target sees the wizard as a nightmare and flees or cowers unless it Tests its Luck."),
    ("Flash", "3", "Everyone within twenty metres Tests their Luck or is blinded for 1d6 minutes."),
    ("Gills", "3", "A touched subject who fails a Luck test breathes water instead of air."),
    ("Grow", "2", "An item Tests its Luck or grows by half for three minutes."),
    ("Helping Hands", "1", "Hands sprout from a surface and do the wizard's chores on the spot."),
    ("Invisibility", "3", "The wizard turns to clear crystal for three minutes, faintly clinking."),
    ("Levitate", "2", "The wizard or another floats for three minutes."),
    ("Light", "1", "A floating light like a torch, for six hours."),
    ("Lock", "1", "Seals anything that closes until it is undone."),
    ("Natter", "1", "Throws a short sentence into the mouth of someone in sight."),
    ("Open", "1", "Opens a mundane lock, or breaks a Lock spell."),
    ("Peace", "2", "Two foes Test their Luck or stop fighting each other."),
    ("Protection from Rain", "1", "Stays dry for one shower."),
    ("Quench", "1", "Snuffs out a small flame."),
    ("Read Entrails", "1", "One answer from a slaughtered beast; bigger beasts know more."),
    ("Read Stars", "1", "A true sense of direction, whatever hides the sky."),
    ("See Through", "1", "Makes up to thirty centimetres of a surface see-through; not lead or silver."),
    ("Shatter", "3", "A brittle object up to umbrella size bursts; living targets Test their Luck."),
    ("Sleep", "2", "The target Tests their Luck or sleeps until woken."),
    ("Starry Orb", "4", "Thinking beings who look at the orb Test their Luck or stare for three minutes."),
    ("Thunder", "2", "Everyone within twenty-four metres Tests their Luck or is deafened."),
    ("Tongue Twister", "2", "The target Tests their Luck or their tongue ties itself in knots."),
    ("True Seeing", "3", "See through illusions for ten minutes."),
    ("Undo", "Double", "Unpicks another spell: roll versus its casting. Costs twice that spell's cost."),
    ("Ward", "1", "Cast when shot at, to turn the missile aside."),
    ("Wall of Power", "2", "A shimmering dome for twelve minutes that burns 1d6 on touch and lets nothing through without leave."),
    ("Web", "2", "A twelve-metre cone of snot-web; those caught Test their Luck to get free."),
    ("Zed", "?", "Nobody knows. Everyone who casts it vanishes."),
]

BACKGROUNDS = [
    ("Claviger", "A wandering scholar of locks, doors and every other kind of barrier.",
     ["4 Locks", "3 Strength", "3 Trapping", "2 Spell - Open", "1 Spell - See Through", "1 Maul Fighting", "1 Spell - Lock"],
     ["A coat of keys (modest armour)", "A fine sledgehammer (damage as maul)", "Lock picks and fine tools"], ""),
    ("Monkeymonger", "A herder of edible monkeys from the villages on the edge of the world.",
     ["4 Climb", "2 Trapping", "1 Club Fighting", "1 Knife Fighting"],
     ["A monkey club", "A butcher's knife", "A pocket of monkey treats", "1d6 small, disobedient monkeys"], ""),
    ("Parchment Witch", "A long-dead sorcerer hiding bones under a painted paper skin.",
     ["3 Spell - Protection from Rain", "2 Spell - Callous Strike", "2 Spell - Quench", "2 Spell - True Seeing", "2 Disguise", "2 Second Sight", "1 Healing", "1 Spell - Undo"],
     ["1d6 rolls of parchment", "Pigments, powders and brushes", "A sword cane"],
     "Undead: no breath or blood. Double damage from silver, half Stamina from every kind of healing. Test your Luck when wet, near open flame or badly hurt; failing ruins the paper skin."),
    ("Rhino-Man", "One of a rare, rebellious breed of horned guards for hire.",
     ["3 Spear Fighting", "2 Run", "2 Strength", "1 Gambling"],
     ["A horn (damage as knife)", "Thick skin (modest armour)", "A spear too small for them", "A tiny helmet", "Knuckle dice", "Half a firkin of rhino-beer (twenty provisions)"], ""),
    ("Thinking Engine", "A broken automaton of ivory and wood, with no memory of its maker.",
     ["3 Golden Barge Pilot", "2 Astrology", "2 Pistolet Fighting", "2 Healing", "1 Run", "1 Strength", "1 Cooking"],
     ["A soldering iron", "One of: detachable hands, a centaur body (+4 Run), a particle detector (+4 Second Sight) or a random spell at rank 3"],
     "Heals 3 Stamina per hour of rest with tools instead of the usual way. Can recharge plasmic devices with its own fluids: 1 Stamina and six minutes per charge. Always at least lightly armoured."),
    ("Zoanthrop", "Once a person, now a contented beast with its forebrain removed.",
     ["3 Climb", "3 Run", "2 Strength", "2 Fist Fighting", "2 Club Fighting", "2 Wrestling"],
     ["Nothing at all"],
     "Immune to mind-altering effects. Can speak but rarely bothers. Must roll twice and pass both to improve abstract skills such as spells or astrology."),
]

# What the creation wizard adds for each background: weapons, armour and
# spells by library name, possessions as (item, slots), natural armour.
KITS = {
    "Claviger": (["Maul"], ["Modest armour"], ["Open", "See Through", "Lock"],
                 [("Lock picks and fine tools", 1)], 0),
    "Monkeymonger": (["Club"], [], [],
                     [("Butcher's knife (fights as a knife)", 1), ("Pocket of monkey treats", 1), ("1d6 small, disobedient monkeys", 0)], 0),
    "Parchment Witch": (["Sword"], [], ["Protection from Rain", "Callous Strike", "Quench", "True Seeing", "Undo"],
                        [("1d6 rolls of parchment", 1), ("Pigments, powders and brushes", 1)], 0),
    "Rhino-Man": (["Spear"], [], [],
                  [("Horn (damage as a knife)", 0), ("Tiny helmet", 1), ("Knuckle dice", 1), ("Half a firkin of rhino-beer (twenty provisions)", 1)], 2),
    "Thinking Engine": ([], [], [],
                        [("Soldering iron", 1), ("One of: detachable hands, a centaur body, a particle detector or a random spell at rank 3", 0)], 1),
    "Zoanthrop": ([], [], [], [], 0),
}

SPELL_PREFIX = "Spell - "


def skill_row(text):
    rank, name = text.split(" ", 1)
    cost = 0
    if name.startswith(SPELL_PREFIX):
        spell = name[len(SPELL_PREFIX):]
        found = [c for n, c, _ in SPELLS if n == spell]
        if found and found[0].isdigit():
            cost = int(found[0])
    return {"Name": name, "Rank": int(rank), "Cost": cost}


ENEMIES = [
    ("Alzabo", 10, 21, 4, 1, "Large Beast", "A horse-tall red ghoul-bear that calls its prey in the voices of those it has eaten.", "", "1. Hungry\n2. Confused\n3. Protective\n4. Patient\n5. Watchful\n6. Evasive"),
    ("Boggart", 6, 9, 2, 0, "Modest Beast", "A bristly, proud and dim creature that sprang out of a hole and guards the land around it.", "Fights with a weapon or as a modest beast.", ""),
    ("Bonshad", 12, 20, 3, 2, "Large Beast", "A hook-beaked, tentacled fiend from the Demon Sea, summoned by careless incantations.", "The book gives it the gigantic beast chart, which is not shipped here; large beast stands in.", ""),
    ("Cyclops", 9, 14, 3, 2, "Large Beast", "One-eyed folk who traded an eye for the knowledge of their own deaths.", "When it holds the initiative it may look at the next three tokens. It knows whether this fight is the one that kills it.", ""),
    ("Ekodat", 8, 43, 3, 2, "Spear", "A crystal core whose spurs grow through the air like roots.", "Whoever it injures is attacked again at once by new spurs.", ""),
    ("Goblin", 5, 6, 1, 1, "Unarmed", "Builder of endless labyrinths, first out of every new Sphere.", "Fights with a weapon: set Damage as to the weapon it carries.", ""),
    ("Gremlin", 3, 4, 3, 0, "Small Beast", "Vicious little sack-clad pests; where there is one there are a hundred.", "", ""),
    ("Knight of the Road", 7, 7, 2, 1, "Sword", "A highway robber who thinks it honest work.", "Fights with a weapon.", ""),
    ("Living Dead", 6, 12, 1, 0, "Modest Beast", "The walking dead, whose vitality is a matter of opinion.", "Double damage from silver weapons. Fights with a weapon or as a modest beast.", ""),
    ("Man-Beast", 8, 11, 2, 1, "Fusil", "A loyal chimaera bred to guard the old Autarchs' caches.", "Fights with a fusil or as a modest beast.", ""),
    ("Manticore", 12, 18, 5, 3, "Large Beast", "A cultured kidnapper in a mountain manse, hungry for new books.", "If it strikes the same person twice in a round its tail hits too: Test your Luck or be paralysed for 2d6 minutes.", ""),
    ("Owl", 4, 4, 1, 0, "Small Beast", "Rooftop owls that mob anything small that moves.", "", ""),
    ("Piscean", 3, 6, 2, 0, "Modest Beast", "Fish-tailed granary raiders with the legs of a man.", "When one drops a character, nearby pisceans eat that character's provisions, one each per turn.", ""),
    ("Tiger", 8, 12, 2, 0, "Large Beast", "Lost, angry exiles from the Palace of Tigers.", "", ""),
    ("Tower Wizard", 10, 12, 3, 0, "Knife", "A feral academic in a lonely tower, working on something unpleasant.", "Knows Ember and four other spells. Fights with a weapon. Enemy spells cost no Stamina.", ""),
    ("Troll", 7, 12, 1, 2, "Polearm", "An ill-tempered town guard leaning on a pike.", "Regains 1 Stamina each time it holds the initiative, and comes back from 0 unless burnt or beheaded. Fights with a weapon.", ""),
]


def item(type_, name, description, implementation):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def main():
    entities = []
    for name, chart, two, text in WEAPONS:
        entities.append(item("Weapons", name, text, {"trWeapon": {"Stats": {
            "Damage as": chart, "Chart": "", "Fighting": name + " Fighting", "Two handed": two,
            "Ignores armour": chart in IGNORES, "Ranged": chart in RANGED}}}))
    for name, points, shield, text in ARMOUR:
        entities.append(item("Armour", name, text, {"trArmour": {"Stats": {"Armour": points, "Shield": shield}}}))
    for name, cost, text in SPELLS:
        entities.append(item("Spells", name, text, {"trSpell": {"Stats": {"Cost": cost}}}))
    for name, text, skills, gear, special in BACKGROUNDS:
        weapons, armour, spells, possessions, natural = KITS[name]
        entities.append(item("Backgrounds", name, text, {"trBackground": {
            "Stats": {"Source": "Quickstart", "Advanced Skills": "\n".join(skills), "Possessions": "\n".join(gear), "Special": special},
            "Starting skills": [skill_row(s) for s in skills],
            "Starting possessions": [{"Item": i, "Slots": n} for i, n in possessions],
            "Kit": {"Weapons": weapons, "Armour": armour, "Spells": spells, "Natural armour": natural}}}))
    for name, skill, stamina, tokens, armour, chart, text, special, mien in ENEMIES:
        entities.append(item("Creature", name, text, {"creatureTable": {
            "Enemy": {"Skill": skill, "Stamina": stamina, "Max Stamina": stamina, "Armour": armour, "Initiative tokens": tokens,
                      "Damage as": chart, "Own chart": "", "Mien": ""},
            "Notes": {"Mien table": mien, "Special": special}}}))
    library = {
        "name": "Troika!",
        "description": "Weapons with their damage charts, armour, the quickstart spells, backgrounds and enemies for Troika! by Daniel Sell (Melsonian Arts Council). Numbers from the free Troika! Quickstart Rules; every description is a summary in our own words. An independent production, not affiliated with the Melsonian Arts Council.",
        "url": "/systems/troika/troika.json",
        "gamemaster": "",
        "entities": entities,
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(entities)} items written to {OUT}")


if __name__ == "__main__":
    main()
