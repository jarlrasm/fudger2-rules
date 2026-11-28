"""Builds the Black Hack 2nd edition library: equipment, spells and prayers.

The Black Hack Second Edition (David Black, 2018) declares "All text and
tables are open game content" under the Open Game License 1.0a; the name
The Black Hack, artwork, logos and layout are Product Identity. There is no
official machine-readable SRD, so the items below were typed in by hand from
the equipment lists (rarity, Usage Die, Armour Value) and the spell and
prayer lists (level and effect) of the second edition's rules summary, the
"Black Booklet". Effects are shortened and reworded for play; game terms
(Nearby, Usage Die, Out of Action) are kept.

    python3 -I tools/blackhack_import.py systems/blackhack/blackhack.json
"""

import json
import sys

SYSTEM = "The Black Hack 2e"
OUT = sys.argv[1]

COST = {"Common": "1d8 coins", "Rare": "2d8 x 5 coins", "Exotic": "4d8 x 10 coins"}

# name, kind, rarity, usage die, AV, armour type, ranged, large, description
ITEMS = [
    ("One-handed weapon", "Weapon", "Common", "", 0, "", False, False, "A sword, axe, mace, spear or similar. Damage comes from the wielder's class."),
    ("Dagger", "Weapon", "Common", "", 0, "", False, False, "A short blade. Thieves, Wizards and Warriors can use it."),
    ("Staff", "Weapon", "Common", "", 0, "", False, False, "A wooden staff, the Wizard's weapon."),
    ("Light bow", "Weapon", "Common", "", 0, "", True, False, "A short bow; track its arrows with a Usage Die."),
    ("Custom or exotic weapon", "Weapon", "Rare", "", 0, "", False, False, "A finely made or unusual weapon."),
    ("Two-handed weapon", "Weapon", "Rare", "", 0, "", False, True, "A great sword, polearm or war hammer: add d4 to attack and defend tests and to damage."),
    ("Heavy bow", "Weapon", "Rare", "", 0, "", True, True, "A long or war bow: add d4 to attack and defend tests and to damage."),
    ("Crossbow", "Weapon", "Rare", "", 0, "", True, False, "Track its bolts with a Usage Die. A heavy crossbow counts as large."),
    ("Arrows or ammunition", "Ammunition", "Common", "d8", 0, "", False, False, "Roll the Usage Die after the fight is over."),
    ("Cloth armour", "Armour", "Common", "", 1, "Cloth", False, False, "Robes, a padded gambeson or improvised armour: AV 1."),
    ("Leather armour", "Armour", "Rare", "", 2, "Leather", False, False, "AV 2. Its price is rolled twice."),
    ("Chain mail", "Armour", "Exotic", "", 3, "Chain", False, False, "AV 3. Its price is rolled three times."),
    ("Plate armour", "Armour", "Exotic", "", 4, "Plate", False, False, "Plate and mail, AV 4. Its price is rolled four times."),
    ("Shield", "Shield", "Common", "", 0, "", False, False, "Adds one Armour Die. A Warrior who defends in melee with a shield and rolls 1 to 5 deals their level in damage to the attacker."),
    ("Helmet", "Helmet", "Common", "", 0, "", False, False, "Adds one Armour Die."),
    ("Backpack or sack", "Gear", "Common", "", 0, "", False, False, "Carries your gear."),
    ("Candles", "Light", "Common", "d4", 0, "", False, False, "Dim light; roll the Usage Die each Minute."),
    ("Torches", "Light", "Common", "d6", 0, "", False, False, "Light for the party; roll the Usage Die each Minute."),
    ("Jug of oil", "Light", "Common", "d6", 0, "", False, False, "For lanterns, or to set something alight."),
    ("Chalk", "Tool", "Common", "d6", 0, "", False, False, "For marking the way."),
    ("Ink and quill", "Tool", "Common", "d6", 0, "", False, False, "For maps and notes."),
    ("Wax", "Tool", "Common", "d4", 0, "", False, False, "For seals, earplugs and impressions."),
    ("Iron spikes", "Tool", "Common", "d6", 0, "", False, False, "To wedge doors and hold ropes."),
    ("Garlic or herbs", "Food", "Common", "d6", 0, "", False, False, "Cooking, remedies and warding."),
    ("Dried rations", "Food", "Common", "d8", 0, "", False, False, "Food for the road. An encounter roll of 6 makes everyone eat or lose HP equal to their level."),
    ("Canvas or cloth", "Gear", "Common", "", 0, "", False, False, "A length of sturdy fabric."),
    ("Chain, 10 ft", "Gear", "Common", "", 0, "", False, False, "Ten feet of iron chain."),
    ("Commoner's garb", "Gear", "Common", "", 0, "", False, False, "Plain clothes that draw no looks."),
    ("Crowbar and labourer's tools", "Tool", "Common", "", 0, "", False, False, "For prying, digging and breaking."),
    ("Flask or wineskin", "Gear", "Common", "", 0, "", False, False, "Holds water, wine or oil."),
    ("Grappling hook", "Tool", "Common", "", 0, "", False, False, "Tie it to a rope."),
    ("Climbing gear", "Tool", "Common", "", 0, "", False, False, "Pitons, harness and hammer."),
    ("Flint and steel", "Tool", "Common", "", 0, "", False, False, "To light torches and fires."),
    ("Parchment", "Gear", "Common", "", 0, "", False, False, "A few sheets to write on."),
    ("Pole, 10 ft", "Tool", "Common", "", 0, "", False, False, "For prodding the floor ahead."),
    ("Pots and cooking utensils", "Gear", "Common", "", 0, "", False, False, "For hot meals in camp."),
    ("Rope, 50 ft", "Gear", "Common", "", 0, "", False, False, "Fifty feet of hemp rope."),
    ("Whistle", "Gear", "Common", "", 0, "", False, False, "Heard from Faraway."),
    ("Small tent", "Gear", "Common", "", 0, "", False, False, "Shelter for two."),
    ("Caltrops", "Tool", "Rare", "d6", 0, "", False, False, "Scattered to slow pursuers."),
    ("Disguise", "Gear", "Rare", "", 0, "", False, False, "Clothes, wig and paint to pass as someone else."),
    ("Well-made clothing", "Gear", "Rare", "", 0, "", False, False, "Fit to be seen at court."),
    ("Holy symbol", "Gear", "Rare", "", 0, "", False, False, "A sign of a god or faith."),
    ("Holy water", "Gear", "Rare", "d6", 0, "", False, False, "Blessed water, bane of the undead."),
    ("Lock", "Tool", "Rare", "", 0, "", False, False, "With its key."),
    ("Musical instrument", "Gear", "Rare", "", 0, "", False, False, "A lute, drum, pipe or horn."),
    ("Thieves' toolkit", "Tool", "Rare", "", 0, "", False, False, "Picks, files and wire for locks and traps."),
    ("Fine jewellery", "Treasure", "Exotic", "", 0, "", False, False, "Rings, chains and gems."),
    ("Alchemical ingredients", "Tool", "Exotic", "d4", 0, "", False, False, "Rare reagents."),
    ("Poison", "Tool", "Exotic", "d6", 0, "", False, False, "A dose on a blade or in a cup."),
    ("Sextant and navigation tools", "Tool", "Exotic", "", 0, "", False, False, "To find the way at sea or in the wild."),
    ("Accurate map", "Gear", "Exotic", "", 0, "", False, False, "A map that is actually right."),
    ("Materials for alchemy and magic", "Tool", "Exotic", "", 0, "", False, False, "A workshop's worth of supplies."),
]

# name, kind, level, duration, effect
SPELLS = [
    ("Charm", "Spell", 1, "", "A Nearby NPC or monster obeys one simple command."),
    ("Magic Missile", "Spell", 1, "", "A Faraway or Distant target takes 1d6 damage per caster level."),
    ("Light", "Spell", 1, "Ud8 Minutes", "Dim light shines from a Nearby spot or object."),
    ("Shield", "Spell", 1, "", "The caster gains Arcane Mail, AV 2. Its Armour Dice are lost for good when broken."),
    ("Sleep", "Spell", 2, "Ud6 Minutes", "Roll the caster's Hit Dice: Nearby creatures with fewer HP than the roll fall asleep."),
    ("Detect Magic", "Spell", 2, "Ud6 Minutes", "Everything magical Nearby glows."),
    ("Knock/Lock", "Spell", 2, "", "Opens or locks a Nearby door or lock."),
    ("Web", "Spell", 2, "Ud6 Minutes", "Webs fill a Nearby area and stop movement."),
    ("Darkness", "Spell", 3, "Ud6 Minutes", "Total darkness covers a Nearby area and blocks every kind of sight."),
    ("Dispel Magic", "Spell", 3, "", "Ends or reverses a Nearby arcane spell."),
    ("Magic Mouth", "Spell", 3, "", "An illusory mouth repeats a phrase to everyone Nearby."),
    ("Read Languages/Magic", "Spell", 3, "Ud12 Minutes", "Read every language and magical writing."),
    ("Invisibility", "Spell", 4, "", "A Nearby creature turns invisible until it attacks or the spell is dispelled."),
    ("Fireball", "Spell", 4, "", "1d4 Nearby creatures take 1d6 damage per caster level."),
    ("Darkvision", "Spell", 4, "Ud6 Minutes", "A Nearby creature sees in total darkness."),
    ("Confusion", "Spell", 4, "", "2d6 Nearby targets roll on the reactions table at once."),
    ("Telekinesis", "Spell", 5, "Ud10 Minutes", "As an action, move a Nearby object."),
    ("Polymorph Self/Other", "Spell", 5, "A Day", "A Nearby creature takes on the look of another."),
    ("Remove Curse", "Spell", 5, "", "Lifts a curse from a Nearby target."),
    ("Elemental Wall", "Spell", 5, "", "A wall of air, earth, fire or water covers a Nearby area; whoever comes Close takes damage equal to their HD."),
    ("Dimension Door", "Spell", 6, "", "Sends a target to a Distant place."),
    ("Animate Dead", "Spell", 6, "", "2d4 Nearby corpses rise with half the caster's HD, as if charmed."),
    ("Flesh to Stone", "Spell", 6, "", "Turns a Nearby creature to stone, or back."),
    ("Feebleminded", "Spell", 6, "Ud6 Moments", "A Nearby target's INT drops to 4."),
    ("Elemental", "Spell", 7, "", "Calls up an elemental of 1d6 HD, as if charmed."),
    ("Invisible Stalker", "Spell", 7, "", "Summons an unseen otherworldly hunter of 1d6 HD to carry out a complex task."),
    ("Cloudkill", "Spell", 7, "Ud4 Moments", "A cloud forms Nearby; creatures it touches are taken Out of Action."),
    ("Teleport", "Spell", 7, "", "Sends a Nearby target to any place the caster knows."),
    ("Anti-Magic Shell", "Spell", 8, "Ud6 Moments", "Arcane magic Nearby the caster stops working."),
    ("Death Spell", "Spell", 8, "", "2d4 Nearby targets of 7 HD or fewer are taken Out of Action."),
    ("Contact Higher Plane", "Spell", 8, "", "Ask the outer gods three questions and get true answers."),
    ("Meteor Swarm", "Spell", 9, "", "Nearby creatures take 8d6 damage."),
    ("Conjuration of Daemons", "Spell", 9, "", "Summons a daemon of 1d8 HD, as if charmed; an INT test keeps the charm."),
    ("Disintegrate", "Spell", 9, "", "A Nearby creature of lower level than the caster turns to dust."),
    ("Power Word, Kill", "Spell", 10, "", "A Nearby creature with 50 HP or less dies and can't be brought back."),
    ("Level Drain", "Spell", 10, "", "A Nearby creature tests CON or loses a level and all it brings."),
    ("Time Stop", "Spell", 10, "Ud4 Moments", "Time stops in a Nearby area."),
    ("Limited Wish", "Spell", 10, "", "Changes reality in a small, limited way, as the GM allows."),
    ("Cure Light Wounds", "Prayer", 1, "", "A Nearby target heals 1d8 HP."),
    ("Detect Evil", "Prayer", 1, "Ud6 Minutes", "Everything evil Nearby glows."),
    ("Light", "Prayer", 1, "Ud8 Minutes", "Dim light shines from a Nearby spot or object."),
    ("Protection from Evil", "Prayer", 1, "Ud8 Minutes", "Advantage on tests against harm from an evil source."),
    ("Purify Food and Drink", "Prayer", 2, "", "Cleans all the food and drink Nearby."),
    ("Bless", "Prayer", 2, "Ud8 Minutes", "Nearby allies get +1 to their stats for attacks and saves."),
    ("Find Traps", "Prayer", 2, "Ud6 Minutes", "Reveals every trap Nearby."),
    ("Hold Person", "Prayer", 2, "", "Paralyses 1d4 Nearby targets; test WIS each turn to keep it going."),
    ("Silence", "Prayer", 3, "Ud8 Minutes", "Magical silence around a target and everything Nearby it."),
    ("Speak with Animals", "Prayer", 3, "Ud8 Minutes", "Understand and talk with animals."),
    ("Daylight", "Prayer", 3, "Ud8 Minutes", "Sunlight fills a Nearby area."),
    ("Cure Disease", "Prayer", 3, "", "Cures a Nearby target of every disease."),
    ("Locate Object", "Prayer", 4, "Ud6 Minutes", "Sense which way a known object lies."),
    ("Prayer", "Prayer", 4, "Ud4 Moments", "Nearby allies defend with advantage."),
    ("Remove Curse", "Prayer", 4, "", "Lifts a curse from a Nearby target."),
    ("Speak with the Dead", "Prayer", 4, "", "Ask a Nearby corpse three questions."),
    ("Create Food/Water", "Prayer", 5, "", "Enough food or water for a day for every creature Close by."),
    ("Cure Serious Wounds", "Prayer", 5, "", "A Nearby target heals 3d8+3 HP."),
    ("Neutralise Poison", "Prayer", 5, "", "Removes a poison from a Nearby target, or makes them immune to it."),
    ("Protect", "Prayer", 5, "", "Nearby characters gain an Aura of AV 2. Its Armour Dice are lost for good when broken."),
    ("Commune", "Prayer", 6, "", "The Cleric's god truly answers three questions."),
    ("Dispel Evil", "Prayer", 6, "", "Ends a Nearby evil spell."),
    ("Finger of Death", "Prayer", 6, "", "Pick a Nearby evil monster and test WIS: on a success it is taken Out of Action."),
    ("Plague", "Prayer", 6, "", "Test WIS: on a success 1d12 Nearby targets lose 2d8 HP and take Ongoing Damage."),
    ("Quest", "Prayer", 7, "", "A Nearby creature must obey a series of up to 2d4 orders."),
    ("Raise Dead", "Prayer", 7, "", "Brings back a willing Nearby target who died in the last seven days."),
    ("Animate Object", "Prayer", 7, "", "A Nearby object moves and gains a simple mind."),
    ("Blade Barrier", "Prayer", 7, "", "Blades fill a Nearby area; whoever comes Close takes damage equal to their HD."),
    ("Conjure Elemental", "Prayer", 8, "Ud12 Minutes", "Calls up an elemental with HD equal to the caster's level."),
    ("Find Path", "Prayer", 8, "Ud10 Minutes", "Shows the way to a chosen place."),
    ("Word of Recall", "Prayer", 8, "", "The caster can later teleport back to where the prayer was said."),
    ("Astral Spell", "Prayer", 9, "Ud8 Minutes", "Sends an image of the caster to a chosen place."),
    ("Control Weather", "Prayer", 9, "Ud6 Minutes", "Bends the Nearby weather to any extreme."),
    ("Earthquake", "Prayer", 9, "", "Test WIS for each Nearby creature; on a success it is taken Out of Action."),
    ("Holy Word", "Prayer", 10, "", "Nearby creatures of 5 HD or less die, 6 to 8 HD are paralysed, 9 to 10 HD can't act for 1d6 Minutes."),
    ("Wind Walk", "Prayer", 10, "The session", "The caster can turn to mist and back at will."),
    ("Restoration", "Prayer", 10, "", "Gives back every level the caster or a Nearby creature lost to level drain."),
]


def entity(kind, name, description, ruleset, stats):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: {"Stats": stats}}}],
    }


def item(row):
    name, kind, rarity, usage, av, armour, ranged, large, description = row
    stats = {"Kind": kind, "Rarity": rarity, "Cost": COST[rarity], "Usage die": usage, "AV": av,
             "Armour type": armour or "Cloth", "Ranged": ranged, "Large": large}
    return entity("Items", name, description, "bhItem", stats)


def spell(row):
    name, kind, level, duration, effect = row
    stats = {"Kind": kind, "Level": level, "Duration": duration}
    title = name if kind == "Spell" else name + " (prayer)" if name in {"Light", "Remove Curse"} else name
    return entity("Spells", title, effect, "bhSpell", stats)


library = {
    "name": "Black Hack 2e open content",
    "description": "Equipment, arcane spells and clerical prayers from The Black Hack Second Edition by David Black (2018), whose text and tables are Open Game Content under the Open Game License 1.0a (see LICENSE-blackhack.md). Effects are shortened and reworded. The name The Black Hack is Product Identity and is not licensed here.",
    "url": "/systems/blackhack/blackhack.json",
    "gamemaster": "",
    "entities": [item(row) for row in ITEMS] + [spell(row) for row in SPELLS],
}

with open(OUT, "w", encoding="utf-8") as out:
    json.dump(library, out, indent=1, ensure_ascii=False)
    out.write("\n")
print(len(library["entities"]), "items")
