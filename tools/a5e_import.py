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
  Equipment, https://a5esrd.com/s/a5e_srd_5.pdf;
- heritages and their gifts, cultures and destinies from chapter 3, Origins,
  https://a5esrd.com/s/a5e_srd_3.pdf (read with pdftotext -layout; the heritage
  numbers and gift names are typed below);
- classes as typed below from chapter 4, Adventuring Classes,
  https://a5esrd.com/s/a5e_srd_4_adventuring_classes.pdf, which also gives each
  spell the class spell lists it is on (read with pdftotext).

    curl -sLO https://a5esrd.com/s/a5e_srd_10.pdf
    curl -sLO https://a5esrd.com/s/a5e_srd_3.pdf
    curl -sLO https://a5esrd.com/s/a5e_srd_4_adventuring_classes.pdf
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


SKILLS = ["Acrobatics", "Animal Handling", "Arcana", "Athletics", "Culture", "Deception", "Engineering", "History",
          "Insight", "Intimidation", "Investigation", "Medicine", "Nature", "Perception", "Performance", "Persuasion",
          "Religion", "Sleight of Hand", "Stealth", "Survival"]

NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4}


def skill_parts(text):
    """'Religion, and either Insight or Persuasion' -> fixed skills, options and how many of them."""
    if text.lower().startswith(tuple(NUMBERS)):
        return [], "", NUMBERS[text.split()[0].lower()]
    fixed, _, rest = text.partition("either")
    fixed_skills = [s for s in SKILLS if re.search(r"\b" + s + r"\b", fixed)]
    options = [s for s in SKILLS if re.search(r"\b" + s + r"\b", rest)]
    return fixed_skills, ", ".join(options), 1 if options else 0


def library_names(text, names):
    """The library weapons and armor a text of gear names."""
    lowered = text.lower()
    return [n for n in names if re.search(r"\b" + re.escape(n.lower()) + r"s?\b", lowered)]


def backgrounds():
    found = benefits(None, "BackgroundBenefit.json")
    weapon_names = [w[0] for w in MELEE + RANGED]
    result = []
    for raw in json.load(open(SOURCE / "Background.json")):
        f = raw["fields"]
        parts = [plain(f["desc"]).strip()] if f["desc"] else []
        stats = {"Skills": "", "Ability": "", "Skill proficiencies": "", "Skill options": "", "Skill option count": 0,
                 "Equipment": "", "Equipment items": "", "Tools": "", "Languages": ""}
        for b in found[raw["pk"]]:
            if b["type"] == "connection_and_memento":
                continue
            desc = plain(b["desc"]).strip()
            parts.append("**" + plain(b["name"]) + ".** " + desc)
            if b["type"] == "skill_proficiency":
                stats["Skills"] = desc.rstrip(".")
                fixed, options, count = skill_parts(desc.rstrip("."))
                stats["Skill proficiencies"] = ", ".join(fixed)
                stats["Skill options"] = options
                stats["Skill option count"] = count
            elif b["type"] == "ability_score":
                stats["Ability"] = ABILITIES[re.search(r"\+1 to (\w+)", desc).group(1).lower()]
            elif b["type"] == "equipment":
                stats["Equipment"] = desc.rstrip(".")
                stats["Equipment items"] = ", ".join(library_names(desc, weapon_names))
            elif b["type"] == "tool_proficiency":
                stats["Tools"] = desc.rstrip(".")
            elif b["type"] == "language":
                stats["Languages"] = desc.rstrip(".")
        result.append(entity("Backgrounds", plain(f["name"]), "\n\n".join(parts), "backgroundStats", {"Stats": stats}))
    return result


LABEL = re.compile(r"^((?:[A-Z][\w'-]*)(?: (?:[A-Z][\w'-]*|of|the|and|to|a|in|on|at|with|your|you)){0,5})([.:])\s+(\S.*)$")


def chapter_lines(name):
    text = subprocess.run(["pdftotext", "-layout", str(SOURCE / name), "-"], capture_output=True, text=True, check=True).stdout
    return columns(text)


SUBHEADS = ["Fulfilling Your Destiny"]


def prose(lines):
    """Joins PDF lines into paragraphs, starting a new one at a label such as 'Age.' or 'Speed:' that
    begins a sentence, at a bullet, or at a subheading."""
    paragraphs = []
    for line in lines:
        line = line.strip()
        if not line or line == "A5E System Reference Document":
            continue
        label = LABEL.match(line)
        if paragraphs and not re.search(r"[.:!?)]$", paragraphs[-1]):
            label = None
        if line in SUBHEADS:
            paragraphs.append("*" + line + "*")
            paragraphs.append("")
        elif line == "●" or line.startswith("● "):
            paragraphs.append("- " + line.lstrip("● ").strip())
        elif label:
            paragraphs.append("**" + label.group(1) + label.group(2) + "** " + label.group(3))
        elif not paragraphs or paragraphs[-1] == "":
            if paragraphs:
                paragraphs.pop()
            paragraphs.append(line)
        elif paragraphs[-1].endswith("-") and not paragraphs[-1].endswith(" -"):
            paragraphs[-1] = paragraphs[-1][:-1] + line
        else:
            paragraphs[-1] += " " + line
    return "\n\n".join(p.strip() for p in paragraphs if p.strip("- "))


def summary(text):
    """The trait names in a text, or its first sentence when it has none."""
    labels = [l for l in re.findall(r"\*\*([^*]+?)[.:]\*\*", text) if l not in ("Languages", "Age", "Size", "Speed", "TABLE")]
    return ", ".join(labels) + "." if labels else first_sentence(text)


def first_sentence(text):
    plain_text = re.sub(r"\*\*", "", text).replace("\n\n", " ")
    match = re.match(r"(.+?[.!?])(\s|$)", plain_text)
    sentence = match.group(1) if match else plain_text
    return sentence if len(sentence) <= 220 else sentence[:217].rsplit(" ", 1)[0] + "..."


def between(lines, start, stop):
    """The lines after the line `start` up to the line `stop`, searching from the start of `lines`."""
    i = lines.index(start)
    j = lines.index(stop, i + 1) if stop else len(lines)
    return lines[i + 1:j], j


HERITAGES = [
    ("Dragonborn", "Medium", 30, 0, ["Draconic Armor", "Draconic Fins", "Draconic Wings"], "Draconic Paragon",
     ["Impenetrable Draconic Armor", "Mighty Draconic Wings", "Sleek Draconic Fins"], "Suggested Cultures"),
    ("Dwarf", "Medium", 25, 60, ["Dwarven Stability", "Dwarven Toughness"], "Dwarven Paragon",
     ["Fury of the Earth", "Unbreakable"], "Suggested Cultures"),
    ("Elf", "Medium", 30, 60, ["Mystic Rapport", "Prescient Vision", "Preternatural Awareness"], "Elven Paragon",
     ["Elfsight", "Inexorable Darkvision", "Spiritual Awareness"], "Suggested Cultures"),
    ("Gnome", "Small", 25, 60, ["Gnomish Agility", "Into Mist"], "Gnomish Paragon", ["Cunning Reflexes"], "Suggested Cultures"),
    ("Halfling", "Small", 25, 0, ["Burrowing Claws", "Tuft Feet", "Twilight-Touched"], "Halfling Paragon",
     ["Increased Luck"], "Suggested Cultures"),
    ("Human", "Medium", 30, 0, ["Diehard Survivor", "Ingenious Focus", "Spirited Traveler"], "Human Paragon",
     ["Determined", "Wind at Your Back", "Voracious Learner"], "Suggested Cultures"),
    ("Orc", "Medium", 30, 60, ["Just Like Home", "Ancestral Blessing", "Magic Adept"], "Orc Paragon",
     ["Relentless Resilience"], "Suggested Cultures"),
    ("Planetouched", "Medium", 30, 60, ["Aasimar", "Tiefling"], "Paragon Gift",
     ["Ancestral Resistance", "Hellish Assault", "Radiant Assault"], "Planetouched Culture"),
]


def heritages(lines):
    result = []
    for name, size, speed, darkvision, gifts, paragon, paragons, end in HERITAGES:
        start = lines.index(name, lines.index("Heritage"))
        part = lines[start:lines.index("Cultures", start) if name == "Planetouched" else lines.index(end, start) + 1]
        traits = prose(part[part.index(name + " Traits") + 1:next(i for i, l in enumerate(part) if l.endswith(" Gifts"))])
        heads = gifts + [paragon] + paragons + [end]
        texts = {}
        for a, b in zip(heads, heads[1:]):
            texts[a] = prose(part[part.index(a) + 1:part.index(b, part.index(a) + 1)])
        gift_rows = [{"Name": g, "Description": texts[g], "Summary": summary(texts[g])} for g in gifts]
        paragon_rows = [{"Name": g, "Description": texts[g]} for g in paragons]
        description = "*" + size + ", speed " + str(speed) + " feet" + (", darkvision " + str(darkvision) + " feet" if darkvision else "") + "*\n\n" + traits
        description += "\n\n## Gifts\n\nChoose one.\n\n" + "\n\n".join("**" + g["Name"] + ".** " + g["Description"] for g in gift_rows)
        description += "\n\n## Paragon gift (10th level)\n\n" + (texts[paragon] + "\n\n" if texts[paragon] else "") + "\n\n".join("**" + g["Name"] + ".** " + g["Description"] for g in paragon_rows)
        result.append(entity("Heritages", name, description, "heritageStats", {"Stats": {
            "Size": size, "Speed": speed, "Darkvision": darkvision, "Gifts": gift_rows,
            "Paragon gifts": ", ".join(paragons)}}))
    return result


CULTURES = ["Caravanner", "Circusfolk", "Collegiate", "Cosmopolitan", "Deep Dwarf", "Deep Gnome", "Dragonbound",
            "Dragoncult", "Eladrin", "Forest Gnome", "Forgotten Folx", "Forsaken", "Godbound", "High Elf", "Hill Dwarf",
            "Imperial", "Itinerant", "Kithbáin Halfling", "Lone Wanderer", "Mountain Dwarf", "Mustbairn Halfling", "Nomad", "Settler", "Shadow Elf",
            "Steamforged", "Stoic Orc", "Stoneworthy", "Stout Halfling", "Tinker Gnome", "Tunnel Halfling",
            "Tyrannized", "Villager", "Warhordling", "Wildling", "Wood Elf"]


def cultures(lines):
    start = lines.index("Cultures")
    heads = CULTURES + ["Backgrounds"]
    result = []
    for a, b in zip(heads, heads[1:]):
        i = lines.index(a, start)
        text = prose(lines[i + 1:lines.index(b, i + 1)])
        languages = re.search(r"\*\*Languages\.\*\* (.+?)(?:\n|$)", text)
        result.append(entity("Cultures", a, text, "cultureStats", {"Stats": {
            "Languages": languages.group(1).strip() if languages else "",
            "Summary": summary(text)}}))
    return result


DESTINIES = ["Chaos", "Coming of Age", "Devotion", "Dominion", "Excellence", "Knowledge", "Metamorphosis", "Revenge",
             "Underdog", "Wealth"]


def destinies(lines):
    start = lines.index("Destinies")
    heads = DESTINIES + [None]
    result = []
    for a, b in zip(heads, heads[1:]):
        i = lines.index(a, start)
        part = lines[i + 1:lines.index(b, i + 1) if b else len(lines)]
        text = prose(part)
        flat = re.sub(r"\*\*", "", text)
        stats = {}
        for key, label in (("Source of inspiration", "Source of Inspiration"), ("Inspiration feature", "Inspiration Feature"),
                           ("Fulfillment feature", "Fulfillment Feature")):
            found = re.search(label + r": (.+?)[.:]", flat)
            stats[key] = found.group(1).strip() if found else ""
        result.append(entity("Destinies", a, text, "destinyStats", {"Stats": stats}))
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


ALL_TRADITIONS = ", ".join(TRADITIONS)

FULL_LEVELS = "1:1, 3:2, 5:3, 7:4, 9:5, 11:6, 13:7, 15:8, 17:9"
ASI = "4, 8, 12, 16, 19"
MANEUVERS_HALF = "2:2, 4:3, 7:4, 10:5, 13:6, 16:7, 19:8"
DEGREE_HALF = "2:1, 7:2, 13:3, 19:4"
MANEUVERS_WIDE = "2:2, 3:3, 5:4, 7:5, 9:6, 11:7, 13:8, 15:9, 17:10, 19:11"

# Typed from the class descriptions and class tables of chapter 4, Adventuring Classes,
# https://a5esrd.com/s/a5e_srd_4_adventuring_classes.pdf. Each equipment set is
# (name, cost in gp, the library weapons and armor in it, its full contents).
CLASSES = [
    dict(name="Adept", hit=8, saves="STR, DEX", skills=2, options="Acrobatics, Athletics, History, Insight, Perception, Religion, Stealth",
         armor="Simple weapons, punching daggers, shortswords, throwing daggers", tools="One type of artisan's tools or one musical instrument",
         archetype=3, maneuver_level=2, traditions="Mirror's Glint, Rapid Current, Razor's Edge, Unending Wheel",
         maneuvers="2:2, 4:3, 6:4, 8:5, 10:6, 13:7, 15:8, 17:9, 19:10", degree="2:1, 4:2, 8:3, 13:4, 17:5", gold=30,
         sets=[("Dungeoneer's Set", 18, ["Quarterstaff", "Dart"], "Quarterstaff, 10 darts, dungeoneer's pack"),
               ("Explorer's Set", 25, ["Shortsword", "Dart"], "Shortsword, 10 darts, explorer's pack")]),
    dict(name="Bard", hit=8, saves="DEX, CHA", skills=3, options="", armor="Light armor. Simple weapons, hand crossbows, longswords, rapiers, shortswords",
         tools="Two musical instruments of your choice, or one musical instrument and any other tool", archetype=3,
         casting="CHA", caster="Full", kind="Known", cantrips="1:2, 4:3, 10:4", known=", ".join(str(l) + ":" + str(l + 3) for l in range(1, 21)),
         spell_levels=FULL_LEVELS, gold=135,
         sets=[("Agitator's Set", 111, ["Dagger", "Hand crossbow", "Padded cloth"], "Dagger, hand crossbow and quiver with 20 bolts, padded cloth, entertainer's pack, flute"),
               ("Ambassador's Set", 91, ["Longsword", "Shortbow", "Padded leather"], "Longsword, shortbow with 20 arrows, padded leather, diplomat's pack, violin")]),
    dict(name="Berserker", hit=12, saves="STR, CON", skills=4, options="Animal Handling, Athletics, Intimidation, Nature, Perception, Stealth, Survival",
         armor="Light armor, medium armor, shields. Simple weapons, martial weapons", tools="", archetype=3, maneuver_level=2,
         traditions="Adamant Mountain, Mirror's Glint, Rapid Current, Tempered Iron, Tooth and Claw", maneuvers=MANEUVERS_WIDE,
         degree="2:1, 5:2, 9:3, 12:4, 17:5", gold=120,
         sets=[("Rugged Explorer's Set", 118, ["Greatsword", "Javelin", "Spear", "Hide armor", "Medium shield"], "Greatsword, 4 javelins, spear, hide, medium shield, climbing gear, explorer's pack"),
               ("Tracker's Set", 117, ["Greataxe", "Shortbow", "Chain shirt (steel)"], "Greataxe, shortbow and quiver with 20 arrows, chain shirt, explorer's pack")]),
    dict(name="Cleric", hit=8, saves="WIS", skills=2, options="Culture, History, Insight, Medicine, Persuasion, Religion",
         armor="Simple weapons", tools="One of herbalism kit, one type of artisan's tool, or a musical instrument", archetype=1,
         casting="WIS", caster="Full", kind="Prepared", cantrips="1:3, 4:4, 10:5", spell_levels=FULL_LEVELS, gold=125,
         sets=[("Holy Warrior's Set", 122, ["Longbow", "Mace", "Scale mail (steel)"], "Longbow and quiver with 20 arrows, mace, scale mail, explorer's pack, reliquary divine focus (holy symbol)"),
               ("Righteous Combat Set", 87, ["Javelin", "Warhammer", "Chain shirt (steel)", "Medium shield"], "4 javelins, warhammer, 5 wooden stakes, chain shirt, medium shield, emblem divine focus (holy symbol), explorer's pack"),
               ("Spiritual Protector's Set", 90, ["Quarterstaff", "Padded leather"], "Quarterstaff, 2 flasks of holy water, padded leather, healer's satchel, amulet divine focus (holy symbol), priest's pack")]),
    dict(name="Druid", hit=8, saves="STR, WIS", skills=2, options="Arcana, Animal Handling, Insight, Medicine, Perception, Religion, Survival",
         armor="Light armor, medium armor, shields (never metal). Blowguns, clubs, daggers, darts, javelins, maces, quarterstaffs, scimitars, scythes, sickles, slings, spears",
         tools="Herbalism kit", archetype=2, casting="WIS", caster="Full", kind="Prepared", cantrips="1:2, 4:3, 10:4", spell_levels=FULL_LEVELS, gold=115,
         sets=[("Hermit's Set", 107, ["Quarterstaff", "Hide armor", "Light shield"], "Quarterstaff, hide, light shield, herbalism kit, priest's pack, focus tattoo nature focus, tent (one person), healer's satchel"),
               ("Forager's Set", 98, ["Blowgun", "Padded leather"], "Blowgun with 50 needles, sickle, padded leather, explorer's pack, healer's satchel, herbalism kit, ironwood acorn, poisoner's kit, staff nature focus"),
               ("Survivor's Set", 114, ["Javelin", "Spear", "Breastplate (bone)", "Medium shield"], "4 javelins, spear, bone breastplate, medium shield, explorer's pack, hunting trap, totem nature focus")]),
    dict(name="Fighter", hit=10, saves="STR, CON", skills=2, options="Acrobatics, Animal Handling, Athletics, History, Insight, Intimidation, Perception, Survival",
         armor="Light armor, medium armor, heavy armor, shields. Simple weapons, martial weapons", tools="", archetype=3, maneuver_level=1,
         traditions=ALL_TRADITIONS, maneuvers="1:3, 2:4, 4:5, 5:6, 6:7, 8:8, 9:9, 10:10, 12:11, 13:12, 14:13, 16:14, 17:15, 18:16, 20:17",
         degree="1:1, 4:2, 8:3, 12:4, 16:5", gold=140,
         sets=[("Brigand's Set", 114, ["Rapier", "Throwing dagger", "Leather brigandine"], "2 dueling daggers, garrotte, rapier, 5 throwing daggers, leather brigandine, burglar's pack, vial of basic poison"),
               ("Guard's Set", 108, ["Longbow", "Pike", "Shortsword", "Medium shield", "Padded leather"], "Longbow and quiver with 20 arrows, pike, shortsword, medium shield, padded leather, backpack, bell, lantern (standard), manacles, signal whistle"),
               ("Scout's Set", 117, ["Greatsword", "Javelin", "Hide armor", "Medium shield"], "Greatsword, 4 javelins, hide, medium shield, climbing gear, explorer's pack"),
               ("Squire's Set", 129, ["Shortbow", "Shortsword", "Leather brigandine"], "Shortbow and quiver with 20 arrows, shortsword, leather brigandine, pony with padded cloth barding, sewing kit, smith's tools")]),
    dict(name="Herald", hit=10, saves="WIS, CHA", skills=2, options="Athletics, Acrobatics, History, Insight, Intimidation, Medicine, Persuasion, Religion",
         armor="Light armor, medium armor, heavy armor, shields. Simple weapons, martial weapons", tools="", archetype=3, maneuver_level=2,
         traditions="Sanguine Knot, Spirited Steed, Tempered Iron", maneuvers=MANEUVERS_HALF, degree=DEGREE_HALF,
         casting="CHA", caster="Half", kind="Half prepared", cantrips="1:2, 5:3, 9:4", spell_levels="1:1, 5:2, 9:3, 13:4, 17:5", gold=200,
         sets=[("Blessed Explorer's Set", 189, ["Handaxe", "Hauberk (steel)"], "4 handaxes, hauberk, priest's pack"),
               ("Divine Warrior's Set", 200, ["Longsword", "Hauberk (steel)", "Medium shield"], "Longsword, hauberk, medium shield, explorer's pack")]),
    dict(name="Marshal", hit=10, saves="WIS, CHA", skills=2, options="Athletics, History, Insight, Intimidation, Medicine, Perception, Persuasion",
         armor="Light armor, medium armor, heavy armor, shields. Simple weapons, martial weapons", tools="", archetype=3, maneuver_level=2,
         traditions="Biting Zephyr, Mirror's Glint, Mist and Shade, Rapid Current, Razor's Edge, Sanguine Knot, Spirited Steed, Unending Wheel",
         maneuvers=MANEUVERS_WIDE, degree="2:1, 4:2, 8:3, 12:4, 16:5", gold=200,
         sets=[("Skirmisher's Set", 193, ["Javelin", "Longsword", "Hauberk (steel)", "Light shield"], "6 javelins, longsword, hauberk, light shield, explorer's pack"),
               ("Soldier's Set", 111, ["Battleaxe", "Scimitar", "Spear", "Longbow", "Padded leather"], "Battleaxe, scimitar, 2 spears, longbow and quiver with 20 arrows, padded leather, dungeoneer's pack")]),
    dict(name="Ranger", hit=10, saves="STR, DEX", skills=3, options="Animal Handling, Athletics, Insight, Investigation, Nature, Perception, Stealth, Survival",
         armor="Light armor, medium armor, shields. Simple weapons, martial weapons", tools="One of herbalism kit, navigator's kit, poisoner's kit, or a musical instrument",
         archetype=3, maneuver_level=2, traditions="Biting Zephyr, Mirror's Glint, Rapid Current, Razor's Edge, Spirited Steed, Unending Wheel",
         maneuvers=MANEUVERS_WIDE, degree="2:1, 5:2, 9:3, 13:4, 17:5", gold=150,
         sets=[("Deep Delver's Set", 144, ["Longbow", "Scimitar", "Shortsword", "Scale mail (steel)"], "Longbow and quiver with 20 arrows, scimitar, shortsword, scale mail, dungeoneer's pack"),
               ("Marksman's Set", 107, ["Battleaxe", "Longbow", "Scimitar", "Padded leather"], "Battleaxe, longbow and quiver with 20 arrows, scimitar, padded leather, explorer's pack")]),
    dict(name="Rogue", hit=8, saves="DEX, INT", skills=4,
         options="Acrobatics, Athletics, Culture, Deception, Engineering, Insight, Intimidation, Investigation, Perception, Performance, Persuasion, Sleight of Hand, Stealth",
         armor="Light armor. Simple weapons, dueling daggers, hand crossbows, rapiers, sabres, shortbows, shortswords, throwing daggers",
         tools="Disguise kit, poisoner's kit, thieves' tools", archetype=3, maneuver_level=2, traditions="Biting Zephyr, Mist and Shade, Rapid Current",
         maneuvers=MANEUVERS_HALF, degree=DEGREE_HALF, gold=125,
         sets=[("Skulker's Set", 91, ["Dagger", "Shortbow", "Shortsword", "Padded leather"], "2 daggers, shortbow and quiver with 20 arrows, shortsword, padded leather, explorer's pack, thieves' tools"),
               ("Swashbuckler's Set", 92, ["Saber", "Sling", "Throwing dagger", "Padded leather"], "Saber, sling and 20 sling bullets, 2 throwing daggers, padded leather, burglar's pack, thieves' tools")]),
    dict(name="Sorcerer", hit=6, saves="CON, CHA", skills=2, options="Arcana, Deception, Insight, Intimidation, Performance, Persuasion, Religion",
         armor="Daggers, darts, light crossbows, quarterstaffs, slings", tools="", archetype=1, casting="CHA", caster="Full", kind="Known",
         cantrips="1:4, 4:5, 10:6", known="1:2, 2:3, 3:4, 4:5, 5:6, 6:7, 7:8, 8:9, 9:10, 10:11, 11:12, 13:13, 15:14, 17:15, 19:16",
         spell_levels=FULL_LEVELS, gold=100,
         sets=[("Light Traveler's Set", 37, ["Quarterstaff", "Sling"], "Quarterstaff, sling and 20 sling bullets, component pouch, explorer's pack"),
               ("Troublemaker's Set", 71, ["Dagger", "Light crossbow"], "2 daggers, light crossbow and quiver with 20 bolts, explorer's pack, wand arcane focus")]),
    dict(name="Warlock", hit=8, saves="INT, WIS", skills=2, options="Arcana, Deception, History, Intimidation, Investigation, Nature, Religion",
         armor="Light armor. Simple weapons", tools="One gaming set", archetype=1, casting="CHA", caster="Points", kind="Known",
         cantrips="1:2, 4:3, 10:4", known="1:2, 2:3, 3:4, 4:5, 5:6, 6:7, 7:8, 8:9, 9:10, 10:11, 12:12, 14:13, 16:14, 18:15, 20:16",
         spell_levels="1:1, 3:2, 5:3, 7:4, 9:5", gold=110,
         sets=[("Heretical Scholar's Set", 73, ["Dagger", "Padded cloth"], "Dagger, sickle, padded cloth, grimoire arcane focus, scholar's pack"),
               ("Inconspicuous Civilian's Set", 61, ["Quarterstaff", "Padded cloth"], "Quarterstaff, padded cloth, crystal arcane focus, dice set, explorer's pack, laudanum"),
               ("Shadowy Scoundrel's Set", 103, ["Dagger", "Light crossbow", "Padded leather"], "2 daggers, light crossbow and quiver with 20 bolts, padded leather, component pouch, dungeoneer's pack")]),
    dict(name="Wizard", hit=6, saves="INT, WIS", skills=2, options="Arcana, History, Insight, Investigation, Medicine, Religion",
         armor="Daggers, darts, quarterstaffs, slings", tools="One of alchemist's supplies, calligrapher's supplies or cartographer's tools",
         archetype=2, casting="INT", caster="Full", kind="Spellbook", cantrips="1:3, 4:4, 10:5", spell_levels=FULL_LEVELS,
         bonus_cantrip="Prestidigitation", gold=100,
         sets=[("Arcane Investigator's Set", 81, ["Dagger"], "Dagger, backpack, 4 candles, chalk, clothes (common), component pouch, spellbook, 2 vials"),
               ("Mage Scholar's Set", 89, ["Quarterstaff"], "Quarterstaff, abacus, clothes (fine), ink (1-ounce bottle), ink pen, orb arcane focus, 10 sheets of parchment, sack, spellbook"),
               ("Traveling Mage's Set", 86, ["Quarterstaff"], "Quarterstaff, backpack, bedroll, clothes (traveler's), component pouch, flask of oil, lantern (hooded), mess tin, spellbook")]),
]

SPELL_KINDS = {"Known": "learns a set number of spells", "Prepared": "prepares spells equal to the casting modifier plus the class level",
               "Half prepared": "prepares spells equal to the casting modifier plus half the class level",
               "Spellbook": "keeps spells in a spellbook: six at 1st level and two more each level"}


def classes():
    result = []
    names = set(w[0] for w in MELEE + RANGED) | set(a[0] for a in ARMOR)
    for c in CLASSES:
        stats = {"Hit die": c["hit"], "Saves": c["saves"], "Skill choices": c["skills"], "Skill options": c["options"],
                 "Weapons and armor": c["armor"], "Tools": c["tools"], "Archetype level": c["archetype"],
                 "Casting ability": c.get("casting", ""), "Caster": c.get("caster", ""), "Spells": c.get("kind", ""),
                 "Cantrips": c.get("cantrips", ""), "Spells known": c.get("known", ""), "Spell levels": c.get("spell_levels", ""),
                 "Bonus cantrip": c.get("bonus_cantrip", ""),
                 "Maneuver level": c.get("maneuver_level", 0), "Traditions": c.get("traditions", ""), "Tradition count": 2 if c.get("maneuver_level") else 0,
                 "Maneuvers known": c.get("maneuvers", ""), "Maneuver degree": c.get("degree", ""),
                 "Improvement levels": ASI, "Gold": c["gold"]}
        lines = ["*Hit die d" + str(c["hit"]) + ". Saves " + c["saves"] + ".*",
                 "**Skills.** " + ("Any " + str(c["skills"]) if not c["options"] else "Choose " + str(c["skills"]) + " from " + c["options"]) + ".",
                 "**Proficiencies.** " + c["armor"] + "." + (" Tools: " + c["tools"] + "." if c["tools"] else "")]
        if c.get("caster"):
            lines.append("**Spellcasting.** " + c["casting"] + "; the class " + SPELL_KINDS[c["kind"]] + ".")
        if c.get("maneuver_level"):
            lines.append("**Combat maneuvers.** From level " + str(c["maneuver_level"]) + ": two traditions from " + c["traditions"] + ".")
        lines.append("**Archetype.** Chosen at level " + str(c["archetype"]) + ".")
        lines.append("**Equipment.** " + str(c["gold"]) + " gp, or one of these sets and the gold left over: " +
                     "; ".join(n + " (" + str(cost) + " gp): " + text for n, cost, _, text in c["sets"]) + ".")
        for letter, (set_name, cost, items, text) in zip("ABCD", c["sets"]):
            missing = [i for i in items if i not in names]
            if missing:
                raise SystemExit(c["name"] + " " + set_name + ": not in the library: " + ", ".join(missing))
            stats["Set " + letter] = set_name
            stats["Set " + letter + " cost"] = cost
            stats["Set " + letter + " items"] = ", ".join(items)
            stats["Set " + letter + " contents"] = text
        for letter in "ABCD"[len(c["sets"]):]:
            stats["Set " + letter] = ""
            stats["Set " + letter + " cost"] = 0
            stats["Set " + letter + " items"] = ""
            stats["Set " + letter + " contents"] = ""
        result.append(entity("Classes", c["name"], "\n\n".join(lines), "classStats", {"Stats": stats}))
    return result


SPELL_LINE = re.compile(r"^(.+?) \((?:abj|cjr|con|div|enc|evo|ill|nec|tra|trn)\):")


def spell_lists():
    """Spell name -> the classes whose spell list in chapter 4 has it."""
    text = subprocess.run(["pdftotext", str(SOURCE / "a5e_srd_4_adventuring_classes.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    lines = [plain(l).strip(" ") for l in text.split("\n")]
    found = collections.defaultdict(list)
    for i, line in enumerate(lines):
        m = re.match(r"^\f?(Bard|Cleric|Druid|Herald|Sorcerer|Warlock|Wizard) Spell List$", line.strip())
        if not m:
            continue
        for j in range(i + 1, len(lines)):
            if "\f" in lines[j] and lines[j].strip("\f ") in [c["name"] for c in CLASSES]:
                break
            spell = SPELL_LINE.match(lines[j].lstrip("\f"))
            if spell:
                found[spell.group(1).strip().lower()].append(m.group(1))
    return found


def main():
    origins = chapter_lines("a5e_srd_3.pdf")
    entities = maneuvers() + spells() + feats() + backgrounds() + weapons() + armor() + classes() + heritages(origins) + cultures(origins) + destinies(origins)
    lists = spell_lists()
    for e in entities:
        if e["type"] == "Spells":
            e["rulesets"][0]["implementation"]["spellStats"]["Stats"]["Classes"] = ", ".join(lists.get(e["name"].lower(), []))
    unknown = sorted(set(lists) - set(e["name"].lower() for e in entities if e["type"] == "Spells"))
    if unknown:
        print("spell list names not in the library:", unknown)
    library = {
        "name": "A5E System Reference Document",
        "description": "Classes, heritages, cultures, destinies, combat maneuvers, spells, feats, backgrounds, weapons and armor from the A5E System Reference Document (A5ESRD) by EN Publishing, based on Level Up: Advanced 5th Edition, licensed under CC BY 4.0. Classes, heritages, cultures, destinies, maneuvers, weapons and armor were read from the SRD PDFs at a5esrd.com, and so were the class spell lists; spells, feats and backgrounds from the Open5e conversion (github.com/open5e/open5e-api). Not an official EN Publishing product.",
        "url": "/systems/a5e/a5e.json",
        "gamemaster": "",
        "entities": entities,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "a5e.json").write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n")
    print(collections.Counter(e["type"] for e in entities))


main()
