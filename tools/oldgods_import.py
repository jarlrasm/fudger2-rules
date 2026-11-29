"""Build systems/oldgods/oldgods.json from the Cypher System Reference Document
libraries this repo already ships (systems/cypher/cypher.json and
systems/cypher/extensions/artifacts.json).

Only CSRD text is used, under the Cypher System Open License. Nothing comes
from the Old Gods of Appalachia books, which are not open content. The script
picks the descriptors, abilities, creatures, gear, cyphers and artifacts that
fit 1920s Appalachian folk horror and maps them onto the oldgods rulesets.

Usage: python3 -I tools/oldgods_import.py systems
"""

import json
import re
import sys
from pathlib import Path

SYSTEMS = Path(sys.argv[1] if len(sys.argv) > 1 else "systems")
SYSTEM = "OldGods"
OUT = SYSTEMS / "oldgods" / "oldgods.json"

CREATURES = {
    "Ghost": "Haint",
    "Wraith": "Haint",
    "Shadow": "Haint",
    "Soul Eater": "Haint",
    "Haunted Car": "Haint",
    "Skeleton": "Revenant",
    "Zombie": "Revenant",
    "Ghoul": "Revenant",
    "Vampire": "Revenant",
    "Vampire, Transitional": "Revenant",
    "Risen": "Revenant",
    "Witchfox": "Spirit",
    "Black Dog": "Spirit",
    "Faerie": "Spirit",
    "Kelpie": "Spirit",
    "Cailleach": "Spirit",
    "Erlking": "Spirit",
    "Puppet Tree": "Spirit",
    "Sapient Tree": "Spirit",
    "ELEMENTAL, THORN": "Spirit",
    "Bargainer Fiend": "Inner Dark",
    "Demon": "Inner Dark",
    "Worm That Walks": "Inner Dark",
    "Cryptic moth": "Inner Dark",
    "Hag": "Folk",
    "Witch": "Folk",
    "Werewolf": "Monster",
    "Cannibal": "Folk",
    "Necromancer": "Folk",
    "Evil Priest": "Folk",
    "Occultist": "Folk",
    "Deathbinder": "Folk",
    "Thug": "Folk",
    "Guard": "Folk",
    "Detective": "Folk",
    "Crime boss": "Folk",
    "Child": "Folk",
    "Crafter": "Folk",
    "Scholar": "Folk",
    "Aristocrat": "Folk",
    "Giant Snake": "Beast",
    "Giant Spider": "Beast",
    "Giant Rat": "Beast",
    "Dire Coyote": "Beast",
}

CREATURE_NAMES = {"ELEMENTAL, THORN": "Thorn elemental", "Vampire, Transitional": "Transitional vampire"}

WORKINGS = [
    "Curative", "Analeptic", "Rejuvenator", "Antivenom", "Tissue regeneration", "Undead ward", "Demon ward",
    "Lycanthrope ward", "Darksight", "Warmth", "Remembering", "Repel", "Banishing", "Curse bringer",
    "Sleep inducer", "Restorative aura", "Thought listening", "Animal control", "Burst of speed",
    "Strength boost", "Skill boost", "Meditation aid", "Mind stabilizer", "Perfect memory", "Eagleseye",
    "Effect resistance", "Enduring shield", "Nutrition and hydration", "Lucky charm", "Borrowed familiar",
    "Growwell", "Best gift", "Soul saver", "Merciful memory", "Walking corpse", "Poison resistance",
    "Fire resistance", "Cold resistance", "Secret",
]

ARTIFACTS = [
    "Hand Of Glory", "Spirit Board", "Monkey's Paw", "Crystal Ball", "Protection Amulet", "Witch's Broom",
    "Staff Of Healing", "Cat's Eye Spectacles", "Pearls of Your Grandmother, the Witch", "Fiddle of the Fossegrim",
    "Soulful Fiddle", "Hatchet of the Woodsman", "Crow Friend", "Tracker's Map", "Story Knife",
    "Salubrious Snuffbox", "Spirit Reflecting Knife", "Tinderbox", "Shirt of Nettles", "Scarf of Love and Death",
    "Mirror Mirror", "Galoshes of Fortune", "Iron Stove", "Song of the Siren", "Magician's Protective Amulet",
    "Coil Of Endless Rope", "Necromantic Wand", "Soul-Stealing Knife", "Demon Puzzle",
]

ARMOR = ["Heavy cloth", "Hides and furs", "Leather jerkin", "Padded", "Leather jacket", "Shield"]
WEAPONS = [
    "Dagger", "Handaxe", "Sickle", "Sling", "Throwing dart", "Unarmed (punch, kick, etc)", "Whip", "Bow", "Club",
    "Hammer", "Pick", "Quarterstaff", "Spear", "Greataxe", "Maul", "Knife, simple", "Knife, hunting", "Machete",
    "Nightstick", "Rifle, low caliber", "Handgun, light", "Handgun, medium", "Handgun, heavy", "Shotgun",
]
GEAR = [
    "Backpack", "Bag of heavy tools", "Bag of light tools", "Bedroll", "Book", "Candle", "Crowbar", "Healing kit",
    "Ink pen", "Lamp", "Lantern", "Lockpicks", "Manacles", "Mirror", "Musical instrument", "Oil (flask)",
    "Rope (50 ft./15m)", "Sack", "Torch", "Waterskin", "Rations (1 day)", "Tent", "Binoculars", "Flashlight",
    "First aid kit", "Padlock with keys", "Bolt cutters", "Tools, general", "Guard dog", "Draft horse",
    "Riding horse", "Saddle", "Ammo (box of 50 rounds)", "Arrows (20)", "Sling bullets (20)",
]

NOT_DESCRIPTORS = {"Mechanical"}


def implementation(entity):
    return entity["rulesets"][0]["implementation"]


def made(entity, type_, name, implementation_):
    result = {
        "type": type_,
        "name": name,
        "description": entity["description"],
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation_}],
    }
    if entity.get("references"):
        result["references"] = entity["references"]
    return result


def by_name(entities, type_):
    return {e["name"]: e for e in entities if e["type"] == type_}


def strip_app(form):
    parts = [p.strip() for p in form.split(",") if p.strip() and p.strip().lower() not in ("app", "dvd", "3d glasses", "laser light pointer")]
    return ", ".join(parts)


def gear_stats(entity):
    stats = dict(implementation(entity)["equipmentStats"]["Stats"])
    text = entity["description"]
    kind = stats.get("Kind", "Gear")
    damage = stats.get("Damage", "")
    armor = stats.get("Armor", "")
    rng = stats.get("Range", "")
    weight = re.search(r"\b(Light|Medium|Heavy) weapon", text)
    if entity["name"] in WEAPONS and kind == "Gear" and weight:
        kind = weight.group(1) + " weapon"
    if entity["name"] in WEAPONS and not damage:
        found = re.search(r"\((\d+) damage", text)
        damage = found.group(1) if found else {"Light weapon": "2", "Medium weapon": "4", "Heavy weapon": "6"}.get(kind, "")
    if entity["name"] in WEAPONS and not rng:
        found = re.search(r"\b(immediate|short|long) range", text, re.I)
        rng = found.group(1).capitalize() if found else ""
    if entity["name"] in ARMOR and kind == "Gear" and entity["name"] != "Shield":
        kind = "Light armor"
        found = re.search(r"\+(\d+) Armor", text)
        armor = found.group(1) if found else "1"
    if entity["name"] in GEAR:
        kind, damage, rng = "Gear", "", ""
    return {"Kind": kind, "Damage": damage, "Armor": armor, "Range": rng}


def main():
    cypher = json.loads((SYSTEMS / "cypher" / "cypher.json").read_text(encoding="utf-8"))
    artifacts = json.loads((SYSTEMS / "cypher" / "extensions" / "artifacts.json").read_text(encoding="utf-8"))
    entities = cypher["entities"]
    out = []

    for name, e in by_name(entities, "Character Options").items():
        stats = implementation(e)["typeStats"]["Stats"]
        if stats.get("Kind") != "Descriptor" or name in NOT_DESCRIPTORS:
            continue
        out.append(made(e, "Character Options", name, {"ogOptionStats": {"Stats": {"Kind": "Descriptor", "Pools": stats.get("Pools", ""), "Edges": stats.get("Edges", "")}}}))

    for name, e in by_name(entities, "Abilities").items():
        stats = implementation(e)["abilityStats"]["Stats"]
        out.append(made(e, "Abilities", name, {"ogAbilityStats": {"Stats": {"Cost": stats.get("Cost", ""), "Pool": stats.get("Pool", ""), "Tier": stats.get("Tier", ""), "Enabler": bool(stats.get("Enabler", False))}}}))

    creatures = by_name(entities, "Creature")
    for name, kind in CREATURES.items():
        e = creatures[name]
        impl = implementation(e)["creatureTable"]
        stats = dict(impl.get("Stats", {}))
        stats["Kind"] = kind
        stats.pop("Current Health", None)
        notes = {k: v for k, v in impl.get("Notes", {}).items() if k in ("Modifications", "Combat", "Interaction", "Use", "Loot", "GM Intrusion")}
        out.append(made(e, "Creature", CREATURE_NAMES.get(name, name), {"ogCreatureTable": {"Stats": stats, "Notes": notes}}))

    cyphers = by_name(entities, "Cyphers")
    for name in WORKINGS:
        e = cyphers[name]
        stats = implementation(e)["cypherStats"]["Stats"]
        kind = "Inspiration" if stats.get("Kind") == "Subtle" else "Folk Magic"
        out.append(made(e, "Workings", name, {"ogWorkingStats": {"Stats": {"Level": stats.get("Level", ""), "Form": strip_app(stats.get("Form", "")), "Kind": kind}}}))

    arts = by_name(artifacts["entities"], "Artifacts")
    for name in ARTIFACTS:
        e = arts[name]
        stats = implementation(e)["artifactStats"]["Stats"]
        out.append(made(e, "Artifacts", name, {"ogArtifactStats": {"Stats": {"Level": stats.get("Level", ""), "Form": stats.get("Form", ""), "Depletion": stats.get("Depletion", "")}}}))

    equipment = by_name(entities, "Equipment")
    for name in ARMOR + WEAPONS + GEAR:
        e = equipment[name]
        out.append(made(e, "Equipment", name, {"ogGearStats": {"Stats": gear_stats(e)}}))

    library = {
        "name": "Cypher System Reference Document for Appalachia",
        "description": "Descriptors, abilities, creatures, gear, cyphers (as workings) and artifacts picked from the Cypher System Reference Document for a 1920s Appalachian folk horror game. None of it comes from the Old Gods of Appalachia books. Compatible with the Cypher System. This product is an independent production and is not affiliated with Monte Cook Games, LLC. It is published under the Cypher System Open License, found at http://csol.montecookgames.com. CYPHER SYSTEM and its logo are trademarks of Monte Cook Games, LLC in the U.S.A. and other countries. Made with tools/oldgods_import.py from systems/cypher/cypher.json and systems/cypher/extensions/artifacts.json.",
        "url": "/systems/oldgods/oldgods.json",
        "gamemaster": False,
        "entities": out,
        "documents": cypher["documents"],
    }
    OUT.write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    counts = {}
    for e in out:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    print(OUT, counts)


main()
