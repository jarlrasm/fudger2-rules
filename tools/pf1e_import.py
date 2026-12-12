"""Builds the Pathfinder 1st edition library from PSRD-Data.

PSRD-Data (https://github.com/devonjones/PSRD-Data) holds the Pathfinder
Reference Document, Paizo's Open Game Content, as SQLite databases. This uses
the Core Rulebook (book-cr.db), the magic items of Ultimate Equipment
(book-ue.db) and the Bestiaries 1 to 4 (book-b1.db to book-b4.db). Where two
books have an item or monster of the same name, the first book wins.

    python3 tools/pf1e_import.py <dir with the book-*.db files> systems/pf1e/pf1e.json
"""

import html
import json
import re
import sqlite3
import sys
from pathlib import Path

RAW = Path(sys.argv[1])
OUT = sys.argv[2]
SYSTEM = "Pathfinder1e"


def text(fragment):
    if not fragment:
        return ""
    fragment = re.sub(r"<(b|strong)>(.*?)</\1>", r"**\2**", fragment, flags=re.S)
    fragment = re.sub(r"<(i|em)>(.*?)</\1>", r"*\2*", fragment, flags=re.S)
    fragment = re.sub(r"<li>", "\n- ", fragment)
    fragment = re.sub(r"</p>|<br\s*/?>|</tr>|</h\d>", "\n\n", fragment)
    fragment = re.sub(r"</t[dh]>", " | ", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    fragment = html.unescape(re.sub(r"&(mdash|ndash|times)(?!;)", r"&\1;", fragment)).replace("–", "-").replace("—", "-").replace("×", "x")
    fragment = re.sub(r"\*\*\s*\*\*", "", fragment)
    fragment = re.sub(r"[ \t]+", " ", fragment)
    fragment = re.sub(r"\n\s*\n\s*(\n\s*)+", "\n\n", fragment)
    return fragment.strip()


def cell(fragment):
    value = text(fragment).strip("* ")
    return "" if value == "-" else value


def plain(fragment):
    return cell(re.sub(r"<sup>.*?</sup>", "", fragment or "", flags=re.S))


def entity(kind, name, description, ruleset, values):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
    }


def descendants(db, section_id):
    left, right = db.execute("select lft, rgt from sections where section_id = ?", (section_id,)).fetchone()
    return db.execute("select section_id, type, name, coalesce(body, description) from sections where lft > ? and rgt < ? order by lft", (left, right)).fetchall()


def full_text(db, section_id, body, skip=()):
    parts = [text(body)] if body else []
    for _, kind, name, child in descendants(db, section_id):
        if name in skip or kind in ("table",):
            continue
        if child:
            parts.append((f"**{name}** " if name else "") + text(child))
    return "\n\n".join(p for p in parts if p)


def table_rows(db, section_id):
    body = db.execute("select body from sections where section_id = ?", (section_id,)).fetchone()[0]
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S):
        yield re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)


def item_descriptions(db):
    found = {}
    for name, body in db.execute("select name, body from sections where type = 'item'"):
        found[name.lower()] = text(body)
    return found


def weapons(db):
    descriptions = item_descriptions(db)
    table = db.execute("select section_id from sections where type = 'table' and name = 'Table: Weapons' order by section_id").fetchone()[0]
    category, group = "Simple", ""
    for cells in table_rows(db, table):
        first = cell(cells[0])
        if first.endswith("Weapons") and len(cells) > 1:
            category = first.split()[0]
            continue
        if len(cells) == 1:
            group = first.replace(" Weapons", "").replace(" Attacks", "").lower()
            continue
        if len(cells) < 9:
            continue
        if group == "unarmed":
            proficiency = "Unarmed" if first.lower().startswith("unarmed") else f"{category} light melee"
        elif group == "ranged":
            proficiency = f"{category} ranged"
        elif group == "ammunition":
            continue
        else:
            proficiency = f"{category} {group}"
        name = first.split("<sup>")[0].strip()
        yield entity("Weapons", name, descriptions.get(name.lower(), ""), "pf1Weapon", {"Stats": {
            "Proficiency": proficiency,
            "Dmg S": cell(cells[2]),
            "Dmg M": cell(cells[3]),
            "Critical": cell(cells[4]),
            "Range": cell(cells[5]),
            "Type": cell(cells[7]),
            "Special": cell(cells[8]),
            "Cost": cell(cells[1]),
            "Weight": cell(cells[6]),
        }})


def armor(db):
    descriptions = item_descriptions(db)
    table = db.execute("select section_id from sections where type = 'table' and name = 'Table: Armor and Shields' order by section_id").fetchone()[0]
    kind = "Light"
    for cells in table_rows(db, table):
        if len(cells) == 1:
            label = cell(cells[0]).lower()
            kind = "Shield" if "shield" in label else "Light" if "light" in label else "Medium" if "medium" in label else "Heavy" if "heavy" in label else kind
            continue
        if len(cells) < 9:
            continue
        name = cell(cells[0])
        yield entity("Armor", name, descriptions.get(name.lower(), ""), "pf1Armor", {"Stats": {
            "Type": kind,
            "Armor Bonus": plain(cells[2]).lstrip("+"),
            "Max Dex": plain(cells[3]).lstrip("+"),
            "Check Penalty": plain(cells[4]) or "0",
            "Spell Failure": plain(cells[5]),
            "Speed": plain(cells[6]) + (" / " + plain(cells[7]) if plain(cells[7]) else ""),
            "Cost": plain(cells[1]),
            "Weight": plain(cells[8]),
        }})


SLOTS = {"ring": "Ring", "neck": "Neck", "body": "Body", "feet": "Feet", "head": "Head", "shoulders": "Shoulders", "headband": "Headband",
         "belt": "Belt", "chest": "Chest", "eyes": "Eyes", "hands": "Hands", "wrists": "Wrists", "rod": "Rod", "staff": "Staff", "wand": "Wand"}


def items(db):
    query = """select s.section_id, s.name, s.subtype, s.body, d.aura, d.slot, d.cl, d.price, d.weight
               from sections s join item_details d using(section_id) where s.type = 'item' and d.aura is not null"""
    for section_id, name, subtype, body, aura, slot, cl, price, weight in db.execute(query):
        yield entity("Equipment", name, full_text(db, section_id, body), "pf1Item", {"Stats": {
            "Slot": slot or SLOTS.get(subtype or "", "") or "none",
            "Aura": aura or "",
            "CL": cl or "",
            "Price": price or "",
            "Weight": cell(weight or ""),
        }})


def spells(db):
    query = """select s.section_id, s.name, s.body, d.school, d.subschool_text, d.descriptor_text, d.level_text, d.component_text,
                      d.casting_time, d.range, d.duration, d.saving_throw, d.spell_resistance
               from sections s join spell_details d using(section_id) where s.type = 'spell'"""
    for section_id, name, body, school, subschool, descriptor, level, components, casting, rng, duration, save, resistance in db.execute(query):
        school_text = (school or "").capitalize() + (f" ({subschool})" if subschool else "") + (f" [{descriptor}]" if descriptor else "")
        yield entity("Spells", name, full_text(db, section_id, body), "pf1Spell", {"Stats": {
            "School": school_text,
            "Level": (level or "").replace(":", ""),
            "Casting Time": casting or "",
            "Components": components or "",
            "Range": rng or "",
            "Duration": duration or "",
            "Saving Throw": save or "",
            "Spell Resistance": resistance or "",
        }})


def feats(db):
    types = {}
    for section_id, kind in db.execute("select section_id, feat_type from feat_types"):
        types.setdefault(section_id, []).append(kind)
    for section_id, name, description in db.execute("select section_id, name, description from sections where type = 'feat'"):
        prerequisites = ""
        parts = [text(description)] if description else []
        for _, kind, child_name, child in descendants(db, section_id):
            if child_name == "Prerequisites" or child_name == "Prerequisite":
                prerequisites = text(child).rstrip(".")
            elif child:
                parts.append(f"**{child_name}** {text(child)}")
        yield entity("Feats", name, "\n\n".join(parts), "pf1Feat", {"Stats": {
            "Type": ", ".join(types.get(section_id, ["General"])),
            "Prerequisites": prerequisites,
        }})


def first_int(value, fallback=0):
    found = re.search(r"-?\d+", value or "")
    return int(found.group()) if found else fallback


def attacks(value):
    rows = []
    for part in re.split(r",\s*(?![^()]*\))|\bor\b", value or ""):
        part = part.strip()
        found = re.match(r"(.*?)\s*([+-]\d+)(?:/[+-]\d+)*\s*(?:touch\s*)?\((.*)\)", part)
        if found:
            rows.append({"Name": found.group(1).strip(), "Attack": int(found.group(2)), "Damage": found.group(3).strip()})
    return rows


def creatures(db):
    columns = [row[1] for row in db.execute("pragma table_info(creature_details)")]
    query = "select s.section_id, s.name, s.description, s.body, d.* from sections s join creature_details d using(section_id) where s.type = 'creature'"
    for row in db.execute(query):
        section_id, name, description, body = row[:4]
        d = dict(zip(columns, row[4:]))
        ac = d["ac"] or ""
        notes = full_text(db, section_id, body)
        yield entity("Creature", name, text(description) + ("\n\n" + notes if notes else ""), "creatureTable", {
            "Stats": {
                "CR": d["cr"] or "",
                "XP": first_int(d["xp"]),
                "Alignment": d["alignment"] or "",
                "Size": d["size"] or "Medium",
                "Type": (d["creature_type"] or "") + (f" ({d['creature_subtype']})" if d["creature_subtype"] else ""),
                "Initiative": first_int(d["init"]),
                "Perception": first_int((re.search(r"Perception\s*([+-]\d+)", d["senses"] or "") or [None, "0"])[1]),
                "Senses": d["senses"] or "",
            },
            "Defense": {
                "AC": first_int(ac, 10),
                "Touch": first_int((re.search(r"touch\s*(\d+)", ac) or [None, "10"])[1]),
                "Flat footed": first_int((re.search(r"flat-footed\s*(\d+)", ac) or [None, "10"])[1]),
                "Max HP": first_int(d["hp"], 1),
                "HP": first_int(d["hp"], 1),
                "Fortitude": first_int(d["fortitude"]),
                "Reflex": first_int(d["reflex"]),
                "Will": first_int(d["will"]),
                "Defensive abilities": d["defensive_abilities"] or "",
                "DR": d["dr"] or "",
                "Immune": d["immune"] or "",
                "Resist": d["resist"] or "",
                "SR": first_int(d["sr"]),
                "Weaknesses": d["weaknesses"] or "",
            },
            "Offense": {
                "Speed": d["speed"] or "",
                "Space": d["space"] or "5 ft.",
                "Reach": d["reach"] or "5 ft.",
                "Special attacks": d["special_attacks"] or "",
            },
            "Attacks": attacks(d["melee"]),
            "Ranged attacks": attacks(d["ranged"]),
            "Statistics": {
                "Str": first_int(d["strength"]),
                "Dex": first_int(d["dexterity"]),
                "Con": first_int(d["constitution"]),
                "Int": first_int(d["intelligence"]),
                "Wis": first_int(d["wisdom"]),
                "Cha": first_int(d["charisma"]),
                "BAB": first_int(d["base_attack"]),
                "CMB": first_int(d["cmb"]),
                "CMD": first_int(d["cmd"], 10),
            },
            "Notes": {
                "Feats": d["feats"] or "",
                "Skills": d["skills"] or "",
                "Languages": d["languages"] or "",
                "Special qualities": d["special_qualities"] or "",
                "Ecology": "; ".join(x for x in [d["environment"], d["organization"], d["treasure"]] if x),
            },
        })


SKILLS = ["Acrobatics", "Appraise", "Bluff", "Climb", "Craft", "Diplomacy", "Disable Device", "Disguise", "Escape Artist", "Fly",
          "Handle Animal", "Heal", "Intimidate", "Knowledge arcana", "Knowledge dungeoneering", "Knowledge engineering",
          "Knowledge geography", "Knowledge history", "Knowledge local", "Knowledge nature", "Knowledge nobility",
          "Knowledge planes", "Knowledge religion", "Linguistics", "Perception", "Perform", "Profession", "Ride", "Sense Motive",
          "Sleight of Hand", "Spellcraft", "Stealth", "Survival", "Swim", "Use Magic Device"]
ALIGNMENTS = [("LG", "lawful good"), ("NG", "neutral good"), ("CG", "chaotic good"), ("LN", "lawful neutral"), ("N", "neutral"),
              ("CN", "chaotic neutral"), ("LE", "lawful evil"), ("NE", "neutral evil"), ("CE", "chaotic evil")]
RACE_NAMES = {"Humans": "Human", "Dwarves": "Dwarf", "Elves": "Elf", "Gnomes": "Gnome", "Half-Elves": "Half-elf",
              "Half-Orcs": "Half-orc", "Halflings": "Halfling"}
CASTERS = {
    "Bard": ("Spontaneous", "Cha", "Bard", "Level"),
    "Cleric": ("Prepared", "Wis", "Cleric", "Level"),
    "Druid": ("Prepared", "Wis", "Druid", "Level"),
    "Paladin": ("Prepared", "Cha", "Paladin", "Level minus 3"),
    "Ranger": ("Prepared", "Wis", "Ranger", "Level minus 3"),
    "Sorcerer": ("Spontaneous", "Cha", "Sorcerer", "Level"),
    "Wizard": ("Spellbook", "Int", "Wizard", "Level"),
}


def sheet_skills(listing):
    """The sheet's skill names for a class skill sentence such as "Climb (Str), Knowledge (arcana) (Int), and Swim (Str)"."""
    result = []
    for part in re.split(r",\s*(?:and\s+)?|\s+and\s+", plain(listing).rstrip(". ")):
        part = re.sub(r"\s*\((Str|Dex|Con|Int|Wis|Cha)\)$", "", part.strip())
        if part.startswith("Knowledge (all"):
            result += [s for s in SKILLS if s.startswith("Knowledge")]
            continue
        knowledge = re.match(r"Knowledge \((.*)\)", part)
        if knowledge:
            part = "Knowledge " + knowledge.group(1)
        if part in SKILLS and part not in result:
            result.append(part)
    return result


def alignment_codes(alignment):
    words = plain(alignment).lower().rstrip(".")
    if words == "any nonlawful":
        return [c for c, _ in ALIGNMENTS if not c.startswith("L")]
    if words == "any lawful":
        return [c for c, _ in ALIGNMENTS if c.startswith("L")]
    if words == "any neutral":
        return [c for c, _ in ALIGNMENTS if "N" in c]
    if words.startswith("any") or "within one step" in words:
        return [c for c, _ in ALIGNMENTS]
    named = [n.strip() for n in re.split(r",\s*(?:or\s+)?|\s+or\s+", words)]
    return [c for c, n in ALIGNMENTS if n in named]


def feature_text(fragment):
    """The features of a class table cell as "First, Second", with commas inside brackets made "and"."""
    value = re.sub(r",(?=\S)", ", ", plain(fragment).replace("*", ""))
    value = re.sub(r"\(([^)]*)\)", lambda m: "(" + m.group(1).replace(", ", " and ") + ")", value)
    return ", ".join(part[:1].upper() + part[1:] for part in value.split(", ") if part)


def numbers(cells):
    values = []
    for c in cells:
        value = plain(c)
        values.append("x" if value in ("", "-") else str(sum(int(n) for n in re.findall(r"\d+", value))))
    return ",".join(values)


def level_rows(db, section_id):
    return [cells for cells in table_rows(db, section_id)
            if len(cells) > 1 and re.match(r"\d+(st|nd|rd|th)$", plain(cells[0])) and re.match(r"\+?\d+(/|$)", plain(cells[1]))]


def classes(db):
    for class_id, name, body in db.execute("select section_id, name, body from sections where type = 'class' and subtype = 'core'"):
        alignment, hit_die = db.execute("select alignment, hit_die from class_details where section_id = ?", (class_id,)).fetchone()
        parts = {child_name: child for _, kind, child_name, child in descendants(db, class_id) if kind != "table"}
        tables = {child_name: section_id for section_id, kind, child_name, _ in descendants(db, class_id) if kind == "table" and child_name}
        rows = level_rows(db, tables[f"Table: {name}"])
        header = next(cells for cells in table_rows(db, tables[f"Table: {name}"]) if plain(cells[0]) in ("0", "1st"))
        top = [int(re.match(r"\+?(\d+)", plain(c)).group(1)) for c in rows[19][1:5]]
        spell_start = 6 if len(rows[0]) > 6 and name in CASTERS else None
        per_day = ""
        if spell_start is not None:
            offset = 0 if plain(header[0]) == "0" else 1
            per_day = "; ".join(f"{level}: " + ",".join((["x"] if offset else []) + numbers(cells[spell_start:]).split(",")) for level, cells in enumerate(rows, 1))
        known = ""
        if f"Table: {name} Spells Known" in tables:
            known = "; ".join(f"{level}: {numbers(cells[1:])}" for level, cells in enumerate(level_rows(db, tables[f'Table: {name} Spells Known']), 1))
        wealth_table = next(t for t, kind, _, b in descendants(db, class_id) if kind == "table" and "Starting Wealth" in (b or ""))
        wealth = [plain(c) for c in list(table_rows(db, wealth_table))[-1]]
        gold = re.match(r"(\d+d\d+)(?: x (\d+))?", wealth[1])
        casting, ability, spell_list, caster_level = CASTERS.get(name, ("", "", "", ""))
        yield entity("Classes", name, full_text(db, class_id, body, skip=("Starting Wealth",)), "pf1Class", {"Stats": {
            "Hit die": int(hit_die.lstrip("d")),
            "Skill points": int(re.match(r"(\d+)", plain(parts["Skill Ranks per Level"])).group(1)),
            "Class skills": ", ".join(sheet_skills(re.sub(r"^.*?class skills are ", "", plain(parts["Class Skills"])))),
            "Attack": {20: "Good", 15: "Average", 10: "Poor"}[top[0]],
            "Good saves": ", ".join(s for s, v in zip(["Fortitude", "Reflex", "Will"], top[1:]) if v == 12),
            "Alignment": plain(alignment),
            "Alignments": ", ".join(alignment_codes(alignment)),
            "Proficiencies": plain(parts["Weapon and Armor Proficiency"]),
            "Features": "; ".join(f"{level}: {feature_text(cells[5])}" for level, cells in enumerate(rows, 1)),
            "Bonus feat levels": ", ".join(str(level) for level, cells in enumerate(rows, 1) if "bonus feat" in plain(cells[5]).lower()),
            "Casting": casting,
            "Casting ability": ability,
            "Spell list": spell_list,
            "Caster level": caster_level,
            "Spells per day": per_day,
            "Spells known": known,
            "Starting gold": gold.group(1),
            "Gold times": int(gold.group(2) or 1),
        }})


def races(db):
    for race_id, heading in db.execute("select section_id, name from sections where type = 'race'"):
        name = RACE_NAMES[heading]
        traits = [(n, d or "", text(b)) for _, kind, n, d, b in
                  [(s, k, n, *db.execute("select description, body from sections where section_id = ?", (s,)).fetchone()) for s, k, n, _ in descendants(db, race_id)]
                  if kind == "racial_trait"]
        found = {n: (d, b) for n, d, b in traits}
        adjust = {a: 0 for a in ["Str", "Dex", "Con", "Int", "Wis", "Cha"]}
        attributes = found["Attributes"][0].replace("–", "-")
        for sign, amount, ability in re.findall(r"([+-])(\d) (Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)", attributes):
            adjust[ability[:3]] = int(amount) * (1 if sign == "+" else -1)
        any_bonus = re.match(r"\+(\d) to One Ability Score", attributes)
        joined = " ".join(b for _, _, b in traits)
        languages = re.search(r"begin play speaking (.*?)\. .*?(?:choose from the following: (.*?)\.|choose any languages)", found["Languages"][1])
        yield entity("Races", name, "\n".join(f"- **{n}**" + (f" ({d})" if d else "") + f": {b}" for n, d, b in traits), "pf1Race", {"Stats": {
            **adjust,
            "Any bonus": int(any_bonus.group(1)) if any_bonus else 0,
            "Size": "Small" if "Small" in found else "Medium",
            "Speed": int(re.search(r"base speed of (\d+) feet", joined).group(1)),
            "Bonus feats": 1 if "Bonus Feat" in found or "Adaptability" in found else 0,
            "Bonus skill points": 1 if "Skilled" in found else 0,
            "Languages": languages.group(1).replace(", and ", ", ").replace(" and ", ", "),
            "Bonus languages": (languages.group(2) or "Any").replace(", and ", ", ").replace(" and ", ", "),
        }})


def with_requirements(entities):
    """Prerequisites a wizard can check: ability scores, base attack bonus and other feats of the library."""
    names = {e["name"].lower(): e["name"] for e in entities if e["type"] == "Feats"}
    for e in entities:
        if e["type"] != "Feats":
            continue
        stats = e["rulesets"][0]["implementation"]["pf1Feat"]["Stats"]
        unconditional = re.sub(r"\s*\(.*?\)", "", stats["Prerequisites"])
        scores = re.findall(r"\b(Str|Dex|Con|Int|Wis|Cha) (\d+)", unconditional)
        attack = re.search(r"base attack bonus \+(\d+)", unconditional, re.I)
        feats = []
        for part in re.split(r",\s*|;\s*", stats["Prerequisites"]):
            part = part.strip().rstrip(".").lower()
            found = names.get(part) or names.get(re.sub(r"\s*\(.*?\)", "", part))
            if found and found != e["name"] and found not in feats:
                feats.append(found)
        stats["Required scores"] = ", ".join(f"{a} {n}" for a, n in scores)
        stats["Required BAB"] = int(attack.group(1)) if attack else 0
        stats["Required feats"] = ", ".join(feats)
    return entities


def unique(entities):
    seen, result = set(), []
    for e in entities:
        if (e["type"], e["name"].lower()) not in seen:
            seen.add((e["type"], e["name"].lower()))
            result.append(e)
    return result


core = sqlite3.connect(RAW / "book-cr.db")
equipment = sqlite3.connect(RAW / "book-ue.db")
bestiaries = [sqlite3.connect(RAW / f"book-b{n}.db") for n in range(1, 5)]
entities = unique([
    *weapons(core), *armor(core), *items(core), *items(equipment), *spells(core), *feats(core),
    *(creature for bestiary in bestiaries for creature in creatures(bestiary)), *classes(core), *races(core),
])
entities = with_requirements(entities)
entities.sort(key=lambda e: (e["type"], e["name"]))
library = {
    "name": "Pathfinder 1e core (OGL)",
    "description": "Weapons, armor, magic items, spells, feats, classes and races from the Pathfinder Roleplaying Game Core Rulebook, magic items from Ultimate Equipment and monsters from Bestiaries 1 to 4, Open Game Content under the Open Game License v1.0a. Converted from PSRD-Data (https://github.com/devonjones/PSRD-Data). See the LICENSE file next to this library.",
    "url": "/systems/pf1e/pf1e.json",
    "gamemaster": "",
    "entities": entities,
}
json.dump(library, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(entities), "items:", {kind: sum(1 for e in entities if e["type"] == kind) for kind in sorted({e["type"] for e in entities})})
