"""Build systems/dfrpg/dfrpg.json, the Dungeon Fantasy RPG library.

It reuses the fantasy entries of the GURPS Lite game aid (systems/Gurps/gurpslite.json,
made by tools/gurpslite.py), moved to the DFRPG rulesets, and adds the traits and skills
the eleven professions use, with point costs and descriptions in our own words. Like the
GURPS Lite library it is a game aid under the Steve Jackson Games Online Policy: no rules
text, no spells and no monster write-ups from the books.

    python3 -I tools/dfrpg_import.py [systems/Gurps/gurpslite.json] [systems/dfrpg/dfrpg.json]
"""

import json
import sys

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "systems/Gurps/gurpslite.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "systems/dfrpg/dfrpg.json"
SYSTEM = "DFRPG"

NOTICE = (
    "Dungeon Fantasy and GURPS are trademarks of Steve Jackson Games, and their rules and art are "
    "copyrighted by Steve Jackson Games. All rights are reserved by Steve Jackson Games. This game aid "
    "is the original creation of the Fudger project and is released for free distribution, and not for "
    "resale, under the permissions granted in the Steve Jackson Games Online Policy."
)

MODERN = {
    "Computer Operation", "Computer Programming", "Current Affairs", "Driving", "Electronics Operation",
    "Explosives", "Guns", "Piloting", "Mathematics", "Engineer",
    "Small Revolver, .38", "Large Revolver, .44M", "Auto Pistol, 9mm", "Pump Shotgun, 12G",
    "Hunting Rifle, .30-06", "Assault Rifle, 5.56mm", "Ballistic Vest", "Flashlight", "Binoculars",
    "Cell Phone", "Laptop Computer", "Baton", "Punch", "Kick", "Magery",
}

TYPES = {
    "Advantage": ("Advantages", "advantageStats", "dfrpgAdvantage"),
    "Disadvantage": ("Disadvantages", "disadvantageStats", "dfrpgDisadvantage"),
    "Melee weapons": ("Melee weapons", "meleeWeaponStats", "dfrpgMeleeWeapon"),
    "Ranged weapons": ("Ranged weapons", "rangedWeaponStats", "dfrpgRangedWeapon"),
    "Armour": ("Armour", "armourStats", "dfrpgArmour"),
    "Other items": ("Other items", "itemStats", "dfrpgItem"),
    "Skills": ("Skills", "skillStats", "dfrpgSkill"),
}

CLASSES = {
    "Wolf": "Animal", "Brown bear": "Animal", "Guard dog": "Animal", "Warhorse": "Animal",
    "Wild boar": "Animal", "Great cat": "Animal", "Rat swarm": "Animal", "Giant spider": "Animal",
    "Skeleton": "Undead", "Zombie": "Undead",
}

ADVANTAGES = [
    ("Magery 0", 5, False, "Supernatural", "You can sense and work magic, and learn wizardly spells. Take Magery for the levels above 0."),
    ("Magery", 10, True, "Supernatural", "Levels of magical talent above Magery 0. Each level adds +1 to every wizardly spell and lets you learn harder spells."),
    ("Power Investiture", 10, True, "Supernatural", "Your god grants you clerical spells. Each level adds +1 to them."),
    ("Power Investiture (Druidic)", 10, True, "Supernatural", "Nature grants you druidic spells. Each level adds +1 to them."),
    ("Bardic Talent", 8, True, "Supernatural", "Musical magic: you can learn bard spells and songs. Each level adds +1 to them and to Musical Instrument, Singing and Influence skills."),
    ("Energy Reserve", 3, True, "Supernatural", "A store of energy for spells or powers, spent before FP. It recharges as FP do."),
    ("Chi Talent", 15, True, "Supernatural", "Inner power trained by meditation. Each level adds +1 to chi skills and lets you learn more chi abilities."),
    ("Holiness", 5, True, "Supernatural", "Holy power against evil. Each level adds +1 to Exorcism, Esoteric Medicine and holy abilities."),
    ("Outdoorsman", 10, True, "Mental", "Each level adds +1 to outdoor skills such as Camouflage, Navigation, Survival and Tracking."),
    ("Silence", 5, True, "Physical", "Each level adds +1 to Stealth against hearing when you move, and +2 when you keep still."),
    ("Halfling Marksmanship", 5, True, "Physical", "Each level adds +1 to Bow, Sling and Throwing."),
    ("Heroic Archer", 20, False, "Physical", "You add your bow's Accuracy without aiming, and can shoot on the move with little penalty."),
    ("Weapon Master", 20, False, "Mental", "Mastery of one kind of weapon: extra damage per die at high skill and smaller penalties for rapid attacks. 20 or 25 points depending on how many weapons it covers."),
    ("Trained by a Master", 30, False, "Mental", "Unarmed and martial training: smaller penalties for rapid strikes and parries, and access to chi skills."),
    ("Ambidexterity", 5, False, "Physical", "You use both hands equally well."),
    ("Weapon Bond", 1, False, "Mental", "Perk: +1 with one particular weapon of your own."),
    ("Signature Gear", 1, False, "Social", "Perk: one item of gear that always finds its way back to you."),
    ("Strongbow", 1, False, "Physical", "Perk: you can draw a bow one ST heavier than your own."),
    ("Honest Face", 1, False, "Physical", "Perk: people take you at your word."),
]

DISADVANTAGES = [
    ("Callous", -5, False, "", "Mental", "You care little for others' pain. -1 to Psychology and Teaching, but you are hard to move with sob stories."),
    ("Loner", -5, False, "12", "Mental", "You want to be left alone and react badly to company."),
    ("Selfless", -5, False, "12", "Mental", "You put others' needs before your own."),
    ("Gluttony", -5, False, "12", "Mental", "You overeat and find it hard to pass up good food and drink."),
    ("Kleptomania", -15, False, "12", "Mental", "You steal things, even worthless ones, unless you resist."),
    ("Wealth (Poor)", -15, False, "", "Social", "You start with a fifth of the usual money."),
]

SKILLS = [
    ("Armory", "IQ", "Average", "IQ-5", "Repairing and judging weapons and armour."),
    ("Alchemy", "IQ", "Very Hard", "None", "Brewing and identifying potions and elixirs."),
    ("Autohypnosis", "Will", "Hard", "Will-6", "Trance to push through pain and fatigue."),
    ("Blind Fighting", "Per", "Very Hard", "None", "Fighting by sound and feel in darkness."),
    ("Boating", "DX", "Average", "DX-5", "Handling small boats."),
    ("Cartography", "IQ", "Average", "IQ-5", "Mapping the dungeon as you go."),
    ("Esoteric Medicine", "Per", "Hard", "Per-6", "Healing through holy or mystic means."),
    ("Exorcism", "Will", "Hard", "Will-6", "Driving out spirits and demons."),
    ("Gesture", "IQ", "Easy", "IQ-4", "Silent hand signals."),
    ("Heraldry", "IQ", "Average", "IQ-5", "Recognizing coats of arms and noble houses."),
    ("Herb Lore", "IQ", "Very Hard", "None", "Making herbal remedies and potions."),
    ("Hidden Lore", "IQ", "Average", "None", "Secret knowledge of one subject, such as demons, faeries or lost treasures."),
    ("Innate Attack", "DX", "Easy", "DX-4", "Aiming spells and natural attacks that you throw or project."),
    ("Judo", "DX", "Hard", "None", "Throws and locks; also parries without a weapon."),
    ("Lifting", "HT", "Average", "None", "Lifting heavy weights with trained form."),
    ("Meditation", "Will", "Hard", "Will-6", "Calming the mind and focusing chi."),
    ("Mental Strength", "Will", "Easy", "None", "Resisting mind control and illusions."),
    ("Mimicry", "IQ", "Hard", "IQ-6", "Imitating animal calls or voices."),
    ("Poisons", "IQ", "Hard", "IQ-6", "Making, spotting and treating poisons."),
    ("Power Blow", "Will", "Hard", "None", "Gathering chi for one mighty blow."),
    ("Religious Ritual", "IQ", "Hard", "IQ-6", "Leading the rites of your faith."),
    ("Thaumatology", "IQ", "Very Hard", "IQ-7", "The theory of magic: identifying spells and magic items."),
    ("Theology", "IQ", "Hard", "IQ-6", "Knowledge of gods and religions."),
    ("Throwing", "DX", "Average", "DX-3", "Throwing rocks, potions and other things that are not weapons."),
    ("Weather Sense", "IQ", "Average", "IQ-5", "Predicting the weather."),
]


def entity(type_, name, description, ruleset, implementation):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: implementation}}],
    }


def convert(e):
    if e["name"] in MODERN:
        return None
    if e["type"] == "Creature":
        return creature(e)
    type_, old, new = TYPES[e["type"]]
    data = e["rulesets"][0]["implementation"][old]
    if e["type"] == "Disadvantage":
        stats = dict(data["Stats"])
        stats["Self control"] = "12" if stats.get("Self control") else ""
        data = {"Stats": stats}
    if e["name"] == "Armoury":
        return None
    if e["type"] == "Ranged weapons":
        data = {"Stats": {k: v for k, v in data["Stats"].items() if k != "Rcl"}}
    out = entity(type_, e["name"], e["description"], new, data)
    for key in ("images", "token"):
        if key in e:
            out[key] = e[key]
    return out


def creature(e):
    old = e["rulesets"][0]["implementation"]["creatureTable"]
    a = old["Attributes"]
    s = old["Secondary characteristics"]
    notes = old["Abilities"].get("Notes", "")
    if s.get("Weight"):
        notes = (notes + " Weight " + s["Weight"] + ".").strip()
    stats = {
        "ST": a["ST"], "DX": a["DX"], "IQ": a["IQ"], "HT": a["HT"],
        "Max HP": s["HP"], "HP": s["Current HP"], "Max FP": s["FP"], "FP": s["Current FP"],
        "Will": s["Will"], "Per": s["Per"], "Speed": s["Basic speed"], "Move": s["Basic move"],
        "Dodge": s["Dodge"], "Parry": s["Parry"], "DR": s["DR"], "SM": s["SM"],
        "Class": CLASSES.get(e["name"], "Mundane"),
    }
    data = {
        "Stats": stats,
        "Attacks": old["Attacks"],
        "Abilities": {"Traits": old["Abilities"].get("Traits", ""), "Skills": old["Abilities"].get("Skills", ""), "Notes": notes},
    }
    out = entity("Creature", e["name"], e["description"], "dfrpgCreature", data)
    for key in ("images", "token"):
        if key in e:
            out[key] = e[key]
    return out


def main():
    source = json.load(open(SOURCE, encoding="utf-8"))
    entities = [c for c in (convert(e) for e in source["entities"]) if c]
    names = {(e["type"], e["name"]) for e in entities}
    for name, points, per_level, kind, text in ADVANTAGES:
        if ("Advantages", name) not in names:
            entities.append(entity("Advantages", name, text, "dfrpgAdvantage", {"Stats": {"Points": points, "Per level": per_level, "Levels": 1, "Type": kind}}))
    for name, points, per_level, control, kind, text in DISADVANTAGES:
        if ("Disadvantages", name) not in names:
            entities.append(entity("Disadvantages", name, text, "dfrpgDisadvantage", {"Stats": {"Points": points, "Per level": per_level, "Self control": control, "Type": kind}}))
    for name, attribute, difficulty, defaults, text in SKILLS:
        if ("Skills", name) not in names:
            short = attribute + "/" + {"Easy": "E", "Average": "A", "Hard": "H", "Very Hard": "VH"}[difficulty]
            description = short + ". " + text + (" Defaults: " + defaults + "." if defaults != "None" else " No default.")
            entities.append(entity("Skills", name, description, "dfrpgSkill", {"Training": {"Points": 1}, "Stats": {"Attribute": attribute, "Difficulty": difficulty, "Defaults": defaults}}))
    entities.sort(key=lambda e: (e["type"], e["name"]))
    library = {
        "name": "Dungeon Fantasy RPG",
        "description": "Traits, skills, weapons, armour, gear and creatures for Dungeon Fantasy delvers, written for Fudger from the GURPS Lite game aid. "
        + NOTICE,
        "url": "/systems/dfrpg/dfrpg.json",
        "gamemaster": "",
        "entities": entities,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(len(entities), "entities written to", OUT)


main()
