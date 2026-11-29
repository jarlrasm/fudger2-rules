"""Builds the Level Up Advanced 5th Edition (A5e) library from the A5E SRD.

EN Publishing publishes the A5E System Reference Document at https://a5esrd.com/a5esrd
under the Creative Commons Attribution 4.0 International License. This reads:

- Combat Maneuvers, chapter 10 of the Adventurer's Guide SRD PDF,
  https://a5esrd.com/s/a5e_srd_10.pdf (read with pdftotext -layout), for the
  combat maneuvers of all eleven combat traditions;
- the Open5e conversion of the A5E SRD Adventurer's Guide (spells, feats and
  backgrounds), https://github.com/open5e/open5e-api at commit
  7d21c969d9290259a04ab678addc6c758f4ffa03, data/v2/en-publishing/a5e-ag;
- weapons, armor and shields as typed below from the tables of chapter 5,
  Equipment, https://a5esrd.com/s/a5e_srd_5.pdf.

    curl -sLO https://a5esrd.com/s/a5e_srd_10.pdf
    for f in Spell Feat FeatBenefit Background BackgroundBenefit; do
      curl -sLO https://raw.githubusercontent.com/open5e/open5e-api/7d21c969d9290259a04ab678addc6c758f4ffa03/data/v2/en-publishing/a5e-ag/$f.json
    done
    python3 -I tools/a5e_import.py <folder with those files> systems/a5e
"""

import collections
import json
import re
import subprocess
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
SYSTEM = "LevelUpA5e"

TRADITIONS = ["Adamant Mountain", "Biting Zephyr", "Mirror's Glint", "Mist and Shade", "Rapid Current",
              "Razor's Edge", "Sanguine Knot", "Spirited Steed", "Tempered Iron", "Tooth and Claw", "Unending Wheel"]

ABILITIES = {"strength": "STR", "dexterity": "DEX", "constitution": "CON",
             "intelligence": "INT", "wisdom": "WIS", "charisma": "CHA"}


def plain(value):
    value = value.replace("’", "'").replace("‘", "'").replace("“", "'").replace("”", "'").replace('"', "'")
    value = value.replace("—", " - ").replace("–", "-").replace("−", "-").replace("‑", "-")
    return value.replace("\r", "")


def entity(kind, name, description, ruleset, values):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
    }


def columns(text):
    lines = []
    for page in text.split("\f"):
        rows = [r for r in page.split("\n") if "A5E System Reference Document" not in r]
        starts = collections.Counter()
        for row in rows:
            for m in re.finditer(r"\s{3,}(\S)", row):
                if 35 <= m.start(1) <= 60:
                    starts[m.start(1)] += 1
        if not starts:
            lines.extend(rows)
            continue
        cut = min(k for k, v in starts.items() if v >= max(starts.values()) / 3)
        left, right = [], []
        for row in rows:
            at = cut
            while 0 < at < len(row) and row[at - 1] != " ":
                at -= 1
            first, second = row[:at].strip(), row[at:].strip()
            if first or not second:
                left.append(first)
            if second or not first:
                right.append(second)
        lines.extend(left + [""] + right)
    return [plain(l).strip() for l in lines]


def paragraphs(lines):
    text = []
    for line in lines:
        if line == "":
            text.append("\n")
        elif text and text[-1] != "\n" and text[-1].endswith("-") and not text[-1].endswith(" -"):
            text[-1] = text[-1][:-1] + line
        else:
            text.append(line)
    joined = " ".join(text)
    joined = re.sub(r" ?\n ?", "\n", joined)
    parts = [p.strip() for p in re.split(r"\n+", joined) if p.strip()]
    merged = []
    for p in parts:
        if merged and not re.search(r"[.:!?)]$", merged[-1]):
            merged[-1] += " " + p
        else:
            merged.append(p)
    return "\n\n".join(merged)


DEGREE = re.compile(r"^([1-5])(?:st|nd|rd|th) degree (" + "|".join(re.escape(t) for t in TRADITIONS) + r") (.*)$")
HEADER = re.compile(r"^(.+?) \(([0-9](?:-[0-9])?) points?\)$")


def maneuvers():
    text = subprocess.run(["pdftotext", "-layout", str(SOURCE / "a5e_srd_10.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    lines = columns(text)
    found = []
    for i, line in enumerate(lines):
        m = DEGREE.match(line)
        if not m:
            continue
        j = i - 1
        while lines[j] == "":
            j -= 1
        head = HEADER.match(lines[j])
        start = j
        if not head:
            head = HEADER.match(lines[j - 1] + " " + lines[j])
            start = j - 1
        if not head:
            raise SystemExit("no header for " + line)
        found.append((start, i, head.group(1), head.group(2), int(m.group(1)), m.group(2), m.group(3)))
    result = []
    for n, (start, at, name, points, degree, tradition, kind) in enumerate(found):
        end = found[n + 1][0] if n + 1 < len(found) else len(lines)
        body = lines[at + 1:end]
        for k in range(len(body) - 1):
            if body[k] in TRADITIONS and body[k + 1] == "Maneuvers":
                body = body[:k]
                break
        while body and body[0] in ("action", "action (stance)", "(stance)", "action (stance)."):
            kind += " " + body[0]
            body = body[1:]
        prerequisite = ""
        if body and body[0].startswith("Prerequisite:"):
            prerequisite = body[0][len("Prerequisite:"):].strip()
            body = body[1:]
        kind = kind.replace("bonus action", "Bonus action").replace("reaction", "Reaction")
        kind = re.sub(r"^action", "Action", kind)
        stance = "(stance)" in kind
        action = re.sub(r"\s*\(stance\)", "", kind).strip()
        description = paragraphs(body)
        cost = int(points.split("-")[0])
        header = "*" + ordinal(degree) + " degree " + tradition + " " + action.lower() + (" (stance)" if stance else "") + "*"
        if prerequisite:
            header += "\n\nPrerequisite: " + prerequisite
        result.append(entity("Maneuvers", name, header + "\n\n" + description, "maneuverStats", {"Stats": {
            "Tradition": tradition,
            "Degree": degree,
            "Exertion": cost,
            "Activation": action,
            "Stance": stance,
            "Prerequisite": prerequisite,
        }}))
    return result


def ordinal(n):
    return str(n) + {1: "st", 2: "nd", 3: "rd"}.get(n, "th")


CASTING = {"action": "1 action", "bonus-action": "1 bonus action", "reaction": "1 reaction", "1minute": "1 minute",
           "10minutes": "10 minutes", "1hour": "1 hour", "8hours": "8 hours", "12hours": "12 hours",
           "24hours": "24 hours", "1week": "1 week"}


def spell_save(fields):
    if fields["saving_throw_ability"]:
        return ABILITIES[fields["saving_throw_ability"]]
    found = re.findall(r"\b(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) saving throw", fields["desc"])
    found = list(dict.fromkeys(found))
    if len(found) == 1:
        return ABILITIES[found[0].lower()]
    if len(found) > 1:
        return "Several"
    return ""


def spells():
    result = []
    for raw in json.load(open(SOURCE / "Spell.json")):
        f = raw["fields"]
        components = ", ".join([c for c, on in (("V", f["verbal"]), ("S", f["somatic"]), ("M", f["material"])) if on])
        if f["material"] and f["material_specified"]:
            components += " (" + plain(f["material_specified"]) + ")"
        school = f["school"].capitalize()
        level = f["level"]
        head = "*" + (school + " cantrip" if level == 0 else ordinal(level) + "-level " + school.lower()) + ("; ritual" if f["ritual"] else "") + (", concentration" if f["concentration"] else "") + "*"
        text = head + "\n\n" + plain(f["desc"]).strip()
        if f["higher_level"]:
            text += "\n\n**At Higher Levels.** " + plain(f["higher_level"]).strip()
        attack = bool(f["attack_roll"]) or bool(re.search(r"(melee|ranged) spell attack", f["desc"]))
        result.append(entity("Spells", plain(f["name"]), text, "spellStats", {"Stats": {
            "Level": level,
            "School": school,
            "Ritual": bool(f["ritual"]),
            "Concentration": bool(f["concentration"]),
            "Casting time": CASTING.get(f["casting_time"], f["casting_time"]),
            "Range": plain(f["range_text"] or ""),
            "Components": components,
            "Duration": plain(f["duration"] or ""),
            "Save": spell_save(f),
            "Attack": attack,
        }}))
    return result


def benefits(parents, kind_file):
    found = collections.defaultdict(list)
    for raw in json.load(open(SOURCE / kind_file)):
        f = raw["fields"]
        found[f["parent"]].append(f)
    return found


def feats():
    found = benefits(None, "FeatBenefit.json")
    result = []
    for raw in json.load(open(SOURCE / "Feat.json")):
        f = raw["fields"]
        text = plain(f["desc"]).strip()
        for b in found[raw["pk"]]:
            text += "\n\n- " + plain(b["desc"]).strip()
        result.append(entity("Feats", plain(f["name"]), text.strip(), "featStats", {"Stats": {
            "Prerequisite": plain(f["prerequisite"] or ""),
        }}))
    return result


def backgrounds():
    found = benefits(None, "BackgroundBenefit.json")
    result = []
    for raw in json.load(open(SOURCE / "Background.json")):
        f = raw["fields"]
        parts = [plain(f["desc"]).strip()] if f["desc"] else []
        skills = ""
        for b in found[raw["pk"]]:
            if b["type"] == "connection_and_memento":
                continue
            parts.append("**" + plain(b["name"]) + ".** " + plain(b["desc"]).strip())
            if b["type"] == "skill_proficiency":
                skills = plain(b["desc"]).strip().rstrip(".")
        result.append(entity("Backgrounds", plain(f["name"]), "\n\n".join(parts), "backgroundStats", {"Stats": {
            "Skills": skills,
        }}))
    return result


MELEE = [
    ("Brass knuckles", "1d4 bludgeoning", "Martial", "Dual-wielding, hand-mounted", "4 gp", "1/2 lb."),
    ("Club", "1d4 bludgeoning", "Simple", "Simple", "1 sp", "2 lbs."),
    ("Dagger", "1d4 piercing", "Simple", "Dual-wielding, finesse, simple", "2 gp", "1 lb."),
    ("Throwing dagger", "1d4 piercing", "Martial", "Dual-wielding, finesse, thrown (30/80)", "3 gp", "1/2 lb."),
    ("Whip", "1d4 slashing", "Martial", "Finesse, parrying immunity, reach (15), trip", "2 gp", "3 lbs."),
    ("Handaxe", "1d6 slashing", "Simple", "Breaker (wood), defensive (light), dual-wielding, simple, thrown (20/60)", "5 gp", "2 lbs."),
    ("Javelin", "1d6 piercing", "Martial", "Thrown (30/120)", "5 sp", "2 lbs."),
    ("Mace", "1d6 bludgeoning", "Simple", "Defensive (medium), simple", "5 gp", "4 lbs."),
    ("Quarterstaff", "1d6 bludgeoning", "Simple", "Parrying, simple, two-handed", "2 sp", "4 lbs."),
    ("Scimitar", "1d6 slashing", "Martial", "Defensive (light), dual-wielding, finesse", "20 gp", "3 lbs."),
    ("Shortsword", "1d6 slashing", "Martial", "Defensive (medium), finesse, parrying", "10 gp", "2 lbs."),
    ("Spear", "1d6 piercing", "Simple", "Defensive (heavy), simple, thrown (20/60), versatile (1d8)", "1 gp", "3 lbs."),
    ("Trident", "1d6 piercing", "Martial", "Mounted (1d8/1d10), thrown (20/60), versatile (1d8)", "10 gp", "3 lbs."),
    ("Bastard sword", "1d8 slashing", "Martial", "Parrying, versatile (1d10)", "35 gp", "5 lbs."),
    ("Battleaxe", "1d8 slashing", "Martial", "Breaker (wood), versatile (1d10)", "10 gp", "6 lbs."),
    ("Flail", "1d8 bludgeoning", "Martial", "Parrying immunity, trip", "20 gp", "3 lbs."),
    ("Greatclub", "1d8 bludgeoning", "Simple", "Simple, versatile (1d10)", "5 sp", "10 lbs."),
    ("Longsword", "1d8 slashing", "Martial", "Defensive (medium)", "20 gp", "3 lbs."),
    ("Morningstar", "1d8 bludgeoning", "Martial", "Defensive (medium)", "15 gp", "4 lbs."),
    ("Rapier", "1d8 piercing", "Martial", "Defensive (light), finesse", "25 gp", "2 lbs."),
    ("Saber", "1d8 slashing", "Martial", "Defensive (light), finesse, mounted (1d10)", "30 gp", "3 lbs."),
    ("Warhammer", "1d8 bludgeoning", "Martial", "Breaker, versatile (1d10)", "15 gp", "3 lbs."),
    ("War pick", "1d8 piercing", "Martial", "Breaker (stone)", "5 gp", "2 lbs."),
    ("Glaive", "1d10 slashing", "Martial", "Reach, two-handed", "12 gp", "5 lbs."),
    ("Halberd", "1d10 piercing and slashing", "Martial", "Heavy, reach, trip, two-handed", "25 gp", "7 lbs."),
    ("Pike", "1d10 piercing", "Martial", "Defensive (heavy), heavy, reach (disadvantage within 5 feet)", "5 gp", "13 lbs."),
    ("Scythe", "1d10 slashing", "Martial", "Heavy, parrying, two-handed", "1 gp", "12 lbs."),
    ("Greataxe", "1d12 slashing", "Martial", "Breaker (wood), heavy, two-handed", "30 gp", "9 lbs."),
    ("Greatsword", "2d6 slashing", "Martial", "Heavy, parrying, two-handed", "50 gp", "7 lbs."),
    ("Maul", "2d6 bludgeoning", "Martial", "Breaker, heavy, two-handed", "20 gp", "11 lbs."),
    ("Lance", "1d12 piercing", "Martial", "Defensive (medium), reach (disadvantage within 5 feet; two hands unless mounted)", "10 gp", "6 lbs."),
]

RANGED = [
    ("Blowgun", "1d4 piercing", "Simple", "Loading, range (25/100), simple", "1 gp", "1/2 lb."),
    ("Dart", "1d4 piercing", "Martial", "Range (20/60)", "5 sp", "1/4 lb."),
    ("Sling", "1d4 bludgeoning", "Simple", "Range (30/120), simple", "2 sp", "-"),
    ("Hand crossbow", "1d6 piercing", "Martial", "Dual-wielding, loading, range (30/120)", "60 gp", "3 lbs."),
    ("Shortbow", "1d6 piercing", "Martial", "Range (80/320), two-handed", "25 gp", "2 lbs."),
    ("Composite bow", "1d8 piercing", "Martial", "Compounding, heavy, range (150/600), two-handed", "200 gp", "2 lbs."),
    ("Light crossbow", "1d8 piercing", "Simple", "Loading, range (80/320), simple, two-handed", "45 gp", "5 lbs."),
    ("Longbow", "1d8 piercing", "Martial", "Heavy, range (150/600), two-handed", "50 gp", "2 lbs."),
    ("Heavy crossbow", "1d10 piercing", "Simple", "Heavy, loading, range (100/400), simple, two-handed", "100 gp", "15 lbs."),
]

ARMOR = [
    ("Padded cloth", "Light", 11, 10, 0, "Comfortable, flaw (piercing), underarmor", "5 gp", "6 lbs.", False),
    ("Padded leather", "Light", 12, 10, 0, "Comfortable, flaw (piercing)", "15 gp", "8 lbs.", False),
    ("Cloth brigandine", "Medium", 12, 10, 0, "Comfortable, flaw (piercing), underarmor", "5 gp", "7 lbs.", False),
    ("Leather brigandine", "Medium", 13, 10, 0, "Comfortable, flaw (piercing)", "20 gp", "10 lbs.", False),
    ("Hide armor", "Medium", 13, 2, 0, "Comfortable, wild", "10 gp", "15 lbs.", False),
    ("Chain shirt (steel)", "Medium", 13, 2, 0, "Low-maintenance (expertise die)", "50 gp", "15 lbs.", False),
    ("Chain shirt (mithral)", "Medium", 13, 2, 0, "High-quality, lightweight, low-maintenance (advantage)", "150 gp", "8 lbs.", False),
    ("Scale mail (steel)", "Medium", 14, 2, 14, "Low-maintenance (expertise die)", "50 gp", "35 lbs.", True),
    ("Breastplate (bone)", "Medium", 14, 2, 0, "Flaw", "100 gp", "10 lbs.", False),
    ("Breastplate (steel)", "Medium", 14, 2, 11, "Low-maintenance (expertise die)", "400 gp", "20 lbs.", True),
    ("Breastplate (bronze)", "Medium", 14, 2, 12, "Weighty (+1)", "300 gp", "35 lbs.", True),
    ("Elven breastplate (mithral)", "Medium", 14, 2, 0, "High-quality, lightweight, low-maintenance (advantage)", "1,200 gp", "10 lbs.", False),
    ("Half plate (steel)", "Medium", 15, 2, 13, "Bulky, low-maintenance (expertise die)", "750 gp", "40 lbs.", True),
    ("Hauberk (steel)", "Heavy", 16, 0, 13, "Low-maintenance (expertise die)", "150 gp", "20 lbs.", False),
    ("Splint (steel)", "Heavy", 17, 0, 15, "Low-maintenance (expertise die)", "450 gp", "30 lbs.", True),
    ("Full plate (steel)", "Heavy", 18, 0, 15, "Bulky, low-maintenance (expertise die)", "1,500 gp", "55 lbs.", True),
    ("Elven plate (mithral)", "Heavy", 18, 0, 0, "High-quality, lightweight, low-maintenance (advantage)", "4,500 gp", "28 lbs.", False),
    ("Dwarven plate (stone)", "Heavy", 19, 0, 17, "Fortified, weighty (+2)", "4,500 gp", "110 lbs.", True),
    ("Light shield", "Shield", 1, 0, 0, "Can be thrown as an improvised weapon (1d6 bludgeoning)", "10 gp", "4 lbs.", False),
    ("Medium shield", "Shield", 2, 0, 0, "", "20 gp", "8 lbs.", False),
    ("Heavy shield", "Shield", 2, 0, 0, "Expertise die on DEX saves; disadvantage on Acrobatics and Stealth", "35 gp", "20 lbs.", False),
    ("Tower shield", "Shield", 2, 0, 0, "As a heavy shield; can be planted for half cover", "75 gp", "25 lbs", False),
]


def weapons():
    result = []
    for rows, reach in ((MELEE, "Melee"), (RANGED, "Ranged")):
        for name, damage, group, props, cost, weight in rows:
            category = group + " " + reach
            text = "*" + category + " weapon*\n\n" + damage[0].upper() + damage[1:] + " damage. " + props + ". Cost " + cost + ", weight " + weight + "."
            result.append(entity("Weapons", name, text, "weaponStats", {"Stats": {
                "Category": category, "Damage": damage, "Properties": props, "Cost": cost, "Weight": weight, "Equipped": True}}))
    return result


def armor():
    result = []
    for name, category, ac, maxdex, strength, props, cost, weight, stealth in ARMOR:
        if category == "Shield":
            line = "+" + str(ac) + " AC"
        else:
            line = "AC " + str(ac) + ("" if maxdex == 0 else " + DEX modifier" + (" (max 2)" if maxdex == 2 else ""))
        extra = (". Needs STR " + str(strength) if strength else "") + (". Disadvantage on Stealth" if stealth else "")
        text = "*" + category + (" armor*" if category != "Shield" else "*") + "\n\n" + line + extra + ". " + (props + ". " if props else "") + "Cost " + cost + ", weight " + weight + "."
        result.append(entity("Armor", name, text, "armorStats", {"Stats": {
            "Category": category, "AC": ac, "Max DEX": maxdex if category != "Light" else 10, "Strength": strength,
            "Stealth": "Disadvantage" if stealth else "", "Properties": props, "Cost": cost, "Weight": weight, "Equipped": True}}))
    return result


def main():
    entities = maneuvers() + spells() + feats() + backgrounds() + weapons() + armor()
    library = {
        "name": "A5E System Reference Document",
        "description": "Combat maneuvers, spells, feats, backgrounds, weapons and armor from the A5E System Reference Document (A5ESRD) by EN Publishing, based on Level Up: Advanced 5th Edition, licensed under CC BY 4.0. Maneuvers, weapons and armor were read from the SRD PDFs at a5esrd.com; spells, feats and backgrounds from the Open5e conversion (github.com/open5e/open5e-api). Not an official EN Publishing product.",
        "url": "/systems/a5e/a5e.json",
        "gamemaster": "",
        "entities": entities,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "a5e.json").write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n")
    print(collections.Counter(e["type"] for e in entities))


main()
