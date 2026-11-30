"""Builds the Brancalonia library from the D&D SRD 5.2 library Fudger already ships.

Brancalonia (Acchiappasogni / Two Little Mice, English edition Acheron Books)
is a 5e setting. Its OGL 1.0a notice designates only the SRD as Open Game
Content and nothing of Brancalonia's own, so this library holds 5e SRD material
only: weapons, armor, gear, spells up to 3rd level (knaves stop at 6th level)
and creatures up to CR 8. It reads systems/DND/dndsrd2024.json (SRD 5.2,
CC BY 4.0, converted from Open5e), keeps the text, drops the 2024 weapon
mastery lines, and writes prices in silver, as Brancalonia uses silver where
the SRD uses gold (gold to silver, silver to copper). For the character
wizards it adds the twelve classes with their SRD 5.1 numbers up to 6th level,
and Brancalonia's races and backgrounds as names with the rules facts the
wizards need, in our own words.

    python3 -I tools/brancalonia_import.py systems/DND/dndsrd2024.json systems/brancalonia
"""

import json
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
SYSTEM = "Brancalonia"
ABILITIES = ["STR", "DEX", "CON", "INT", "WIS", "CHA"]
SOURCE_ABILITIES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]
SAVES = {"Strength": "STR", "Dexterity": "DEX", "Constitution": "CON", "Intelligence": "INT", "Wisdom": "WIS", "Charisma": "CHA", "Several": "Several"}
SKILL_ABILITY = {
    "Athletics": "Str", "Acrobatics": "Dex", "Sleight of Hand": "Dex", "Stealth": "Dex",
    "Arcana": "Int", "History": "Int", "Investigation": "Int", "Nature": "Int", "Religion": "Int",
    "Animal Handling": "Wis", "Insight": "Wis", "Medicine": "Wis", "Perception": "Wis", "Survival": "Wis",
    "Deception": "Cha", "Intimidation": "Cha", "Performance": "Cha", "Persuasion": "Cha",
}
GEAR = {"Adventuring Gear", "Tools", "Equipment Pack", "Mount", "Ammunition", "Spellcasting Focus", "Land Vehicle", "Waterborne Vehicle"}
MAX_CR_EIGHTHS = 64


# Class data for the wizards, from the SRD 5.1 class tables (CC BY 4.0), the
# 2014 rules Brancalonia was written for, up to 6th level. The subclass names
# are Brancalonia's and the SRD's, names only. Starting equipment lists library
# item names separated by "; " (library names hold commas).
CLASSES = {
    "Barbarian": dict(die=12, saves="STR, CON", casting="", caster="", skills=2,
        options="Animal Handling, Athletics, Intimidation, Nature, Perception, Survival",
        armor="Light armor, medium armor, shields. Simple weapons, martial weapons", tools="",
        sub=3, subclasses="Path of the Berserker, Pagan, Mountaineer", cantrips="", known="", levels="", asi="4",
        a="Greataxe; Handaxe; Explorer's Pack; Javelin", atext="A greataxe, two handaxes, an explorer's pack and four javelins",
        b="Explorer's Pack; Javelin", btext="A martial melee weapon and a simple weapon of your choice, an explorer's pack and four javelins"),
    "Bard": dict(die=8, saves="DEX, CHA", casting="CHA", caster="Known", skills=3, options="",
        armor="Light armor. Simple weapons, hand crossbows, longswords, rapiers, shortswords", tools="Three musical instruments",
        sub=3, subclasses="College of Lore, Harlequin, Guappo", cantrips="1:2, 4:3", known="1:4, 2:5, 3:6, 4:7, 5:8, 6:9", levels="1:1, 3:2, 5:3", asi="4",
        a="Rapier; Diplomat's Pack; Musical Instrument, Lute; Leather Armor; Dagger", atext="A rapier, a diplomat's pack, a lute, leather armor and a dagger",
        b="Longsword; Entertainer's Pack; Musical Instrument, Lute; Leather Armor; Dagger", btext="A longsword, an entertainer's pack, a lute, leather armor and a dagger"),
    "Cleric": dict(die=8, saves="WIS, CHA", casting="WIS", caster="Prepared", skills=2,
        options="History, Insight, Medicine, Persuasion, Religion",
        armor="Light armor, medium armor, shields. Simple weapons", tools="",
        sub=1, subclasses="Life Domain, Miraculist, Exorcist", cantrips="1:3, 4:4", known="", levels="1:1, 3:2, 5:3", asi="4",
        a="Mace; Scale Mail; Light Crossbow; Bolts (20); Priest's Pack; Shield; Holy Symbol, Amulet", atext="A mace, scale mail, a light crossbow and 20 bolts, a priest's pack, a shield and a holy symbol",
        b="Mace; Leather Armor; Explorer's Pack; Shield; Holy Symbol, Emblem", btext="A mace, leather armor, a simple weapon of your choice, an explorer's pack, a shield and a holy symbol"),
    "Druid": dict(die=8, saves="INT, WIS", casting="WIS", caster="Prepared", skills=2,
        options="Arcana, Animal Handling, Insight, Medicine, Nature, Perception, Religion, Survival",
        armor="Light armor, medium armor, shields (no metal). Clubs, daggers, darts, javelins, maces, quarterstaffs, scimitars, sickles, slings, spears", tools="Herbalism kit",
        sub=2, subclasses="Circle of the Land, Benandante", cantrips="1:2, 4:3", known="", levels="1:1, 3:2, 5:3", asi="4",
        a="Shield; Scimitar; Leather Armor; Explorer's Pack; Druidic Focus, Sprig of Mistletoe", atext="A wooden shield, a scimitar, leather armor, an explorer's pack and a druidic focus",
        b="Leather Armor; Explorer's Pack; Druidic Focus, Wooden Staff", btext="A simple weapon and a simple melee weapon of your choice, leather armor, an explorer's pack and a druidic focus"),
    "Fighter": dict(die=10, saves="STR, CON", casting="", caster="", skills=2,
        options="Acrobatics, Animal Handling, Athletics, History, Insight, Intimidation, Perception, Survival",
        armor="All armor, shields. Simple weapons, martial weapons", tools="",
        sub=3, subclasses="Champion, Swordfighter, Bravo", cantrips="", known="", levels="", asi="4, 6",
        a="Chain Mail; Longsword; Shield; Light Crossbow; Bolts (20); Dungeoneer's Pack", atext="Chain mail, a longsword and a shield, a light crossbow and 20 bolts, and a dungeoneer's pack",
        b="Leather Armor; Longbow; Arrows (20); Handaxe; Explorer's Pack", btext="Leather armor, a longbow and 20 arrows, two martial weapons of your choice, two handaxes and an explorer's pack"),
    "Monk": dict(die=8, saves="STR, DEX", casting="", caster="", skills=2,
        options="Acrobatics, Athletics, History, Insight, Religion, Stealth",
        armor="Simple weapons, shortswords", tools="One artisan's tool or musical instrument",
        sub=3, subclasses="Way of the Open Hand, Friar, Svanzic Guard", cantrips="", known="", levels="", asi="4",
        a="Shortsword; Dungeoneer's Pack; Dart", atext="A shortsword, a dungeoneer's pack and 10 darts",
        b="Explorer's Pack; Dart", btext="A simple weapon of your choice, an explorer's pack and 10 darts"),
    "Paladin": dict(die=10, saves="WIS, CHA", casting="CHA", caster="Half prepared", skills=2,
        options="Athletics, Insight, Intimidation, Medicine, Persuasion, Religion",
        armor="All armor, shields. Simple weapons, martial weapons", tools="",
        sub=3, subclasses="Oath of Devotion, Knight Errant, Gallant Knight", cantrips="", known="", levels="2:1, 5:2", asi="4",
        a="Longsword; Shield; Javelin; Priest's Pack; Chain Mail; Holy Symbol, Emblem", atext="A longsword and a shield, five javelins, a priest's pack, chain mail and a holy symbol",
        b="Explorer's Pack; Chain Mail; Holy Symbol, Amulet", btext="Two martial weapons and a simple melee weapon of your choice, an explorer's pack, chain mail and a holy symbol"),
    "Ranger": dict(die=10, saves="STR, DEX", casting="WIS", caster="Known", skills=3,
        options="Animal Handling, Athletics, Insight, Investigation, Nature, Perception, Stealth, Survival",
        armor="Light armor, medium armor, shields. Simple weapons, martial weapons", tools="",
        sub=3, subclasses="Hunter, Matador, Rat Catcher", cantrips="", known="2:2, 3:3, 5:4", levels="2:1, 5:2", asi="4",
        a="Scale Mail; Shortsword; Dungeoneer's Pack; Longbow; Arrows (20)", atext="Scale mail, two shortswords, a dungeoneer's pack, a longbow and 20 arrows",
        b="Leather Armor; Explorer's Pack; Longbow; Arrows (20)", btext="Leather armor, two simple melee weapons of your choice, an explorer's pack, a longbow and 20 arrows"),
    "Rogue": dict(die=8, saves="DEX, INT", casting="", caster="", skills=4,
        options="Acrobatics, Athletics, Deception, Insight, Intimidation, Investigation, Perception, Performance, Persuasion, Sleight of Hand, Stealth",
        armor="Light armor. Simple weapons, hand crossbows, longswords, rapiers, shortswords", tools="Thieves' tools",
        sub=3, subclasses="Thief, Brigand, Gadgeteer", cantrips="", known="", levels="", asi="4",
        a="Rapier; Shortbow; Quiver; Arrows (20); Burglar's Pack; Leather Armor; Dagger; Thieves' Tools", atext="A rapier, a shortbow with a quiver of 20 arrows, a burglar's pack, leather armor, two daggers and thieves' tools",
        b="Shortsword; Dungeoneer's Pack; Leather Armor; Dagger; Thieves' Tools", btext="Two shortswords, a dungeoneer's pack, leather armor, two daggers and thieves' tools"),
    "Sorcerer": dict(die=6, saves="CON, CHA", casting="CHA", caster="Known", skills=2,
        options="Arcana, Deception, Insight, Intimidation, Persuasion, Religion",
        armor="Daggers, darts, slings, quarterstaffs, light crossbows", tools="",
        sub=1, subclasses="Draconic Bloodline, Superstitioner, Heresiarch", cantrips="1:4, 4:5", known="1:2, 2:3, 3:4, 4:5, 5:6, 6:7", levels="1:1, 3:2, 5:3", asi="4",
        a="Light Crossbow; Bolts (20); Component Pouch; Dungeoneer's Pack; Dagger", atext="A light crossbow and 20 bolts, a component pouch, a dungeoneer's pack and two daggers",
        b="Explorer's Pack; Dagger", btext="A simple weapon of your choice, an arcane focus, an explorer's pack and two daggers"),
    "Warlock": dict(die=8, saves="WIS, CHA", casting="CHA", caster="Pact", skills=2,
        options="Arcana, Deception, History, Intimidation, Investigation, Nature, Religion",
        armor="Light armor. Simple weapons", tools="",
        sub=1, subclasses="The Fiend, Jinx, Talismancer", cantrips="1:2, 4:3", known="1:2, 2:3, 3:4, 4:5, 5:6, 6:7", levels="1:1, 3:2, 5:3", asi="4",
        a="Light Crossbow; Bolts (20); Component Pouch; Scholar's Pack; Leather Armor; Dagger", atext="A light crossbow and 20 bolts, a component pouch, a scholar's pack, leather armor, a simple weapon of your choice and two daggers",
        b="Dungeoneer's Pack; Leather Armor; Dagger", btext="Two simple weapons of your choice, an arcane focus, a dungeoneer's pack, leather armor and two daggers"),
    "Wizard": dict(die=6, saves="INT, WIS", casting="INT", caster="Spellbook", skills=2,
        options="Arcana, History, Insight, Investigation, Medicine, Religion",
        armor="Daggers, darts, slings, quarterstaffs, light crossbows", tools="",
        sub=2, subclasses="School of Evocation, Guiscard", cantrips="1:3, 4:4", known="", levels="1:1, 3:2, 5:3", asi="4",
        a="Quarterstaff; Component Pouch; Scholar's Pack", atext="A quarterstaff, a component pouch, a scholar's pack and a spellbook",
        b="Dagger; Explorer's Pack", btext="A dagger, an arcane focus, an explorer's pack and a spellbook"),
}

CASTER_WORDS = {"Known": "knows a set number of spells", "Prepared": "prepares spells each day", "Half prepared": "prepares spells from 2nd level",
                "Spellbook": "keeps a spellbook", "Pact": "casts with pact slots that come back on a short rest"}

# Races and backgrounds: Brancalonia's own, not open content. Only their names
# and the rules facts the wizard needs are given, in our own words.
RACES = [
    ("Human", "Medium", 30, 0, {}, 2, "", 1, 1, 0, 1, "Plus 1 to two abilities, one skill of your choice and one feat. Brawl: one extra move slot."),
    ("Gifted", "Medium", 30, 0, {}, 2, "", 0, 0, 0, 0, "Plus 1 to two abilities. A cantrip and a 1st level spell from one school of magic, the spell once per long rest, and a 1st level slot back on a short rest. Brawl: may learn magic moves."),
    ("Malebranche", "Medium", 30, 60, {"CHA": 2, "CON": 1}, 0, "", 0, 0, 0, 0, "CHA plus 2, CON plus 1, darkvision 60 ft. Two hellish traits of your choice. Brawl: advantage on saves during a brawl."),
    ("Marionette", "Small", 25, 0, {"DEX": 1, "CON": 1}, 0, "", 0, 0, 0, 0, "DEX plus 1, CON plus 1, Small, speed 25 ft. A wooden body that needs no food, drink or air and shrugs off poison, but burns easily. Brawl: pull off a limb to use as a prop."),
    ("Morgant", "Medium", 30, 0, {"STR": 2, "CON": 2}, 0, "", 0, 0, 1, 0, "STR plus 2, CON plus 2. Carries as one size larger, 1 extra hit point per level. Brawl: picks up an epic prop as a bonus action."),
    ("Sylvan", "Medium", 30, 0, {"CON": 2, "WIS": 1}, 1, "Perception, Survival", 0, 0, 0, 0, "CON plus 2, WIS plus 1 and 1 more to another ability. Trained in Perception and Survival, hides in natural cover. Brawl: the first two Whacks have no effect."),
    ("Pantegan", "Small", 25, 60, {"DEX": 2, "CON": 1}, 0, "Perception, Stealth", 0, 0, 0, 0, "DEX plus 2, CON plus 1, Small, speed 25 ft, darkvision 60 ft. Trained in Stealth and Perception. Brawl: once per brawl, play dead."),
    ("Wolfcat", "Small", 30, 0, {"DEX": 2, "CHA": 1}, 0, "Deception, Perception", 0, 0, 0, 0, "DEX plus 2, CHA plus 1, Small. Trained in Deception and Perception."),
    ("Nonexistent", "Medium", 30, 0, {"CON": 2}, 1, "", 0, 0, 0, 0, "CON plus 2 and 1 more to another ability."),
]

BACKGROUNDS = [
    ("Ambulant", "History, Performance", 0, "One kind of artisan's tools", 0, 0, "A wandering trader or showman."),
    ("Brawler", "Insight, Performance", 0, "Two gaming sets", 1, 0, "A tavern fighter. One extra brawl move slot."),
    ("Finagler", "Investigation, Persuasion", 0, "Forgery kit", 0, 0, "A swindler and forger. Can make one misdeed vanish before it is recorded."),
    ("Fugitive", "Stealth, Survival", 0, "", 0, 100, "On the run. Starts with 100 more bounty."),
    ("Rover", "Animal Handling, Athletics", 0, "Herbalism kit", 0, 0, "A drifter of the wilds. Wild beasts tend to leave you and your companions alone."),
    ("Tough", "Athletics, Intimidation", 0, "One gaming set", 0, 0, "A thug. Your Notoriety counts one level higher."),
    ("Crosser", "", 2, "", 0, 0, "From the Macaronicon: mark the skills and tools your book gives."),
    ("Dispatch Rider", "", 2, "", 0, 0, "From the Macaronicon: mark the skills and tools your book gives."),
    ("Enamored", "", 2, "", 0, 0, "From the Macaronicon: mark the skills and tools your book gives."),
    ("Impresario", "", 2, "", 0, 0, "From the Macaronicon: mark the skills and tools your book gives."),
    ("Prelate", "", 2, "", 0, 0, "From the Macaronicon: mark the skills and tools your book gives."),
    ("Relic Hunter", "", 2, "", 0, 0, "From the Macaronicon: mark the skills and tools your book gives."),
]


def plain(kind, name, ruleset, stats, description):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: {"Stats": stats}}}],
    }


def class_entity(name, c):
    stats = {
        "Hit die": c["die"], "Saves": c["saves"], "Casting ability": c["casting"], "Caster": c["caster"],
        "Skill choices": c["skills"], "Skill options": c["options"], "Armor and weapons": c["armor"], "Tools": c["tools"],
        "Subclass level": c["sub"], "Subclasses": c["subclasses"], "Cantrips": c["cantrips"], "Spells known": c["known"],
        "Spell levels": c["levels"], "Improvement levels": c["asi"],
        "Equipment A": c["a"], "Equipment A text": c["atext"], "Equipment B": c["b"], "Equipment B text": c["btext"],
    }
    words = "Hit die d%d. Saves %s. %d skills%s." % (c["die"], c["saves"], c["skills"], " of your choice" if not c["options"] else " from " + c["options"])
    if c["casting"]:
        words += " Casts with %s and %s." % (c["casting"], CASTER_WORDS[c["caster"]])
    words += " Subclass at level %d: %s." % (c["sub"], c["subclasses"])
    return plain("Classes", name, "classStats", stats, words)


def race_entity(r):
    name, size, speed, dark, bonuses, free, skills, skill_choices, feats, hp, slots, traits = r
    stats = {"Size": size, "Speed": speed, "Darkvision": dark, "Free bonuses": free, "Skills": skills,
             "Skill choices": skill_choices, "Feats": feats, "HP per level": hp, "Move slots": slots, "Traits": traits}
    for a in ABILITIES:
        stats[a] = bonuses.get(a, 0)
    return plain("Races", name, "raceStats", stats, traits)


def background_entity(b):
    name, skills, choices, tools, slots, bounty, words = b
    stats = {"Skills": skills, "Skill choices": choices, "Tools": tools, "Move slots": slots, "Bounty": bounty}
    text = words + (" Skills: " + skills + "." if skills else "") + (" Tools: " + tools + "." if tools else "")
    return plain("Backgrounds", name, "backgroundStats", stats, text)


def silver(text):
    text = re.sub(r"([0-9][0-9,]*)\s*GP\b", r"\1 sp", text)
    text = re.sub(r"([0-9][0-9,]*)\s*SP\b", r"\1 cp", text)
    text = re.sub(r"([0-9][0-9,]*)\s*CP\b", r"\1 cp", text)
    return text


def cost_in(description):
    m = re.search(r"Cost:\s*([0-9][0-9,]*\s*[GSC]P)", description)
    return silver(m.group(1)) if m else ""


def without_mastery(description):
    return re.sub(r"\n\nMastery:[^\n]*", "", description)


def entity(source, kind, ruleset, values, description=None):
    out = {
        "type": kind,
        "name": source["name"],
        "description": silver(source["description"] if description is None else description),
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
    }
    if source.get("references"):
        out["references"] = source["references"]
    return out


def stats(source, name):
    return source["rulesets"][0]["implementation"].get(name, {}).get("Stats", {})


def weapon(source):
    head = source["description"].split("\n")[0].strip("*")
    category = head.replace(" Weapon", "")
    s = stats(source, "weaponStats")
    values = {"Stats": {
        "Category": category,
        "Damage": s.get("Damage", "1d4"),
        "Properties": s.get("Properties", ""),
        "Weight": s.get("Weight", ""),
        "Cost": cost_in(source["description"]),
        "Shoddy": False,
        "Broken": False,
        "Equipped": True,
    }}
    return entity(source, "Weapons", "weaponStats", values, without_mastery(source["description"]))


def armor(source):
    head = source["description"].split("\n")[0].strip("*")
    category = head.replace(" Armor", "")
    s = stats(source, "armourStats")
    values = {"Stats": {
        "Category": category,
        "AC": s.get("AC", 10),
        "Max DEX": s.get("Max dex modifier", 10),
        "Strength": s.get("Minimum strength", 0),
        "Properties": "Stealth disadvantage" if s.get("Stealth disadvantage") else "",
        "Weight": s.get("Weight", ""),
        "Cost": cost_in(source["description"]),
        "Shoddy": False,
        "Broken": False,
        "Equipped": True,
    }}
    return entity(source, "Armor", "armorStats", values)


def shield(source):
    values = {"Stats": {
        "Category": "Shield", "AC": 2, "Max DEX": 10, "Strength": 0, "Properties": "",
        "Weight": "6 lb.", "Cost": cost_in(source["description"]), "Shoddy": False, "Broken": False, "Equipped": True,
    }}
    return entity(source, "Armor", "armorStats", values)


def gear(source, category):
    weight = re.search(r"Weight:\s*([^.\n]*(?:lb|oz)\.?)", source["description"])
    values = {"Stats": {
        "Category": category,
        "Cost": cost_in(source["description"]),
        "Weight": weight.group(1) if weight else "",
        "Shoddy": False,
    }}
    return entity(source, "Gear", "gearStats", values)


def spell(source):
    head = source["description"].split("\n")[0].strip("*")
    s = stats(source, "spellStats")
    level = s.get("level", 0)
    m = re.match(r"(?:Level [0-9] )?(\w+)(?: Cantrip)? \((.*)\)", head)
    school = m.group(1) if m else ""
    classes = m.group(2) if m else ""
    values = {"Stats": {
        "Level": level,
        "Classes": classes,
        "School": school,
        "Casting time": s.get("Casting time", ""),
        "Range": s.get("Range", ""),
        "Components": s.get("Components", ""),
        "Duration": s.get("Duration", ""),
        "Save": SAVES.get(s.get("Saving throw", ""), ""),
        "Attack": s.get("Spell attack", "") != "",
    }}
    return entity(source, "Spells", "spellStats", values)


def eighths(cr):
    return {"1/8": 1, "1/4": 2, "1/2": 4}.get(cr, 8 * int(cr) if cr.isdigit() else 0)


def creature(source):
    c = source["rulesets"][0]["implementation"]["creatureTable"]
    basics = c["Basics"]
    cr = basics.get("Challenge", "0").split(" ")[0]
    xp = re.search(r"\(([0-9,]+) XP", basics.get("Challenge", ""))
    head = source["description"].split("\n")[0].strip("*")
    m = re.match(r"(Tiny|Small|Medium|Large|Huge|Gargantuan)(?: or \w+)? ([^,]*)", head)
    scores = {a: c["Ability scores"][a]["Score"] for a in SOURCE_ABILITIES}
    skills = []
    for skill, ability in SKILL_ABILITY.items():
        mod = c["Skills"].get(skill, {}).get("Modifier", 0)
        if mod != scores[ability] // 2 - 5:
            skills.append(skill + " " + ("+" if mod >= 0 else "") + str(mod))
    hp = c["Hitpoints"]["Max"]
    values = {
        "Stat block": {
            "Size": m.group(1) if m else "Medium",
            "Type": m.group(2) if m else "",
            "CR": cr,
            "XP": int(xp.group(1).replace(",", "")) if xp else 0,
            "Armor Class": basics.get("Armor Class", 10),
            "Speed": basics.get("Speed", "30 ft."),
            "Initiative": basics.get("Initiative", 0),
            "Passive Perception": basics.get("Passive Perception", 10),
            "Senses": basics.get("Senses", ""),
            "Languages": basics.get("Languages", ""),
            "Skills": ", ".join(sorted(skills)),
            "Resistances": basics.get("Resistances", ""),
            "Immunities": basics.get("Immunities", ""),
        },
        "Hit points": {"Current": hp, "Max": hp},
        "Abilities": {a: {"Score": scores[s], "Save": c["Saving throws"][s]["Modifier"]} for a, s in zip(ABILITIES, SOURCE_ABILITIES)},
        "Brawl": {"Beating": scores["Str"] // 2 - 5 + 2, "Whacks": 0, "Kind": "Brawler", "Mob size": 1},
        "Traits": c.get("Traits", []),
        "Actions": c.get("Actions", []),
        "Bonus actions": c.get("Bonus Actions", []),
        "Reactions": c.get("Reactions", []),
        "Legendary actions": c.get("Legendary Actions", []),
    }
    return entity(source, "Creature", "creatureTable", values), eighths(cr)


def build():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    out = []
    for e in data["entities"]:
        kind = e["type"]
        if kind in ("Melee weapons", "Ranged weapons"):
            out.append(weapon(e))
        elif kind == "Armour":
            out.append(armor(e))
        elif kind == "Other items":
            category = e["description"].split("\n")[0].strip("*")
            if e["name"] == "Shield":
                out.append(shield(e))
            elif category in GEAR:
                out.append(gear(e, category))
        elif kind == "Spells" and stats(e, "spellStats").get("level", 9) <= 3:
            out.append(spell(e))
        elif kind == "Creature":
            c, size = creature(e)
            if size <= MAX_CR_EIGHTHS:
                out.append(c)
    out += [class_entity(n, c) for n, c in CLASSES.items()]
    out += [race_entity(r) for r in RACES]
    out += [background_entity(b) for b in BACKGROUNDS]
    order = ["Classes", "Races", "Backgrounds", "Weapons", "Armor", "Gear", "Spells", "Creature"]
    out.sort(key=lambda x: (order.index(x["type"]), x["name"]))
    return out, data["documents"]


entities, documents = build()
library = {
    "name": "Brancalonia SRD",
    "description": "5e System Reference Document material for Brancalonia: the twelve classes with what the character wizards need, weapons, armor, gear, spells up to 3rd level and creatures up to CR 8, with prices in silver. This work includes material from the System Reference Document 5.2 by Wizards of the Coast LLC, licensed under CC-BY-4.0, converted from the Open5e API. It holds no Brancalonia text: Brancalonia's own material is not Open Game Content, so its races and backgrounds carry only their names and the numbers the wizards need, in our own words.",
    "url": "/systems/brancalonia/brancalonia.json",
    "gamemaster": "",
    "documents": documents,
    "entities": entities,
}
(OUT / "brancalonia.json").write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
counts = {}
for e in entities:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(counts)
