#!/usr/bin/env python3
"""Builds systems/osric/osric.json: the OSRIC library of spells, weapons, armour,
equipment, monster statistics and magic item names.

Source: OSRIC 2.2 (the "Updated 2nd Edition" PDF of February 2013, text
copyright Stuart Marshall), free from https://www.osricrpg.com/get.php
(files/osric_core_rules.pdf). Its "Designation of Product Identity and Open
Game Content" reads: "Chapters I, II and III of this work are Open Game
Content. Chapters IV, V and VI are Product Identity to the extent permitted
under the OGL and to the extent such material is subject to copyright, except
for any text language derived from the SRD or the Tome of Horrors, which is
Open Game Content." The OSRIC name, artwork and formatting are Product Identity.

So this script takes:
- Chapter II (spells): name, class, level, school, range, duration, area of
  effect, components, casting time, saving throw and the full description.
- Chapter I (equipment): the weapon, armour and gear tables, typed in below.
- Chapter V (monsters): the statistics lines only (frequency, number, size,
  move, AC, hit dice, attacks, damage, special attack and defence notes,
  magic resistance, lair chance, intelligence, alignment, level/xp). These
  are game numbers, not text; no monster description is copied.
- Chapter VI (treasure): magic item names, the section they belong to, who can
  use them and the gold piece value from the master tables. No item
  description is copied; each item says where to read it.

The PDF is read with poppler's pdftotext (word positions), so nothing else is
needed:

    python3 -I tools/osric_import.py <osric_core_rules.pdf> systems/osric/osric.json
    python3 tools/library_images.py systems   (then revert other systems' JSON files)
"""

import html
import json
import re
import subprocess
import sys

SYSTEM = "OSRIC"
PDF = sys.argv[1]
OUT = sys.argv[2]
OFFSET = 12

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')


def pdf_pages(first, last):
    text = subprocess.run(["pdftotext", "-f", str(first + OFFSET), "-l", str(last + OFFSET), "-bbox", PDF, "-"],
                          capture_output=True, text=True, check=True).stdout
    for page in text.split("<page ")[1:]:
        width = float(re.match(r'width="([\d.]+)"', page).group(1))
        words = [(float(a), float(b), float(c), float(d), html.unescape(t))
                 for a, b, c, d, t in WORD.findall(page)]
        yield width, words


def group_lines(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda x: (x[1], x[0])):
        if out and abs(out[-1][0] - w[1]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [(y, sorted(ws, key=lambda x: x[0])) for y, ws in out]


def column_stream(first, last, headers):
    """Lines in reading order: left column, then right column, page by page."""
    stream = []
    for width, words in pdf_pages(first, last):
        mid = width / 2 - 1
        for left in (True, False):
            for y, ws in group_lines([w for w in words if (w[0] < mid) == left]):
                text = " ".join(w[4] for w in ws)
                if re.fullmatch(r"\d+", text) or text in headers or re.fullmatch(r"\d+ " + "|".join(headers), text):
                    continue
                stream.append((y, ws, text))
        stream.append((None, [], ""))
    return stream


def join_text(lines):
    """Joins wrapped lines into paragraphs; a bigger gap between lines starts a new one."""
    paras, current, last_y = [], "", None
    for y, text in lines:
        if not text:
            last_y = None
            continue
        new_para = last_y is not None and y - last_y > 12 and not text[:1].islower()
        if current and new_para:
            paras.append(current)
            current = ""
        if current.endswith("-") and text[:1].islower():
            current = current[:-1] + text
        elif current:
            current += " " + text
        else:
            current = text
        last_y = y
    if current:
        paras.append(current)
    return "\n\n".join(p.strip() for p in paras)


def item(kind, name, description, ruleset, stats, extra=None, table="Stats"):
    impl = {table: stats}
    if extra:
        impl.update(extra)
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: impl}}],
    }


# ---------------------------------------------------------------- spells

LABELS = ["Level:", "Range:", "Duration:", "Area of Effect:", "Components:", "Casting Time:", "Saving Throw:"]
FIELDS = ["Level", "Range", "Duration", "Area of Effect", "Components", "Casting Time", "Saving Throw"]
CLASS_WORDS = {"Clerical": "Cleric", "Druidic": "Druid", "Arcane": "Magic User", "Phantasmal": "Illusionist"}


def label_of(text):
    for label in LABELS:
        if text.startswith(label):
            return label
    return None


def spells():
    stream = column_stream(40, 121, ["Spells"])
    starts = [i for i in range(len(stream) - 2)
              if stream[i + 2][2].startswith("Level:") and stream[i + 1][2].split(" ")[0] in CLASS_WORDS]
    found = []
    for n, i in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(stream)
        name = stream[i][2]
        school = stream[i + 1][2]
        stats, field, j = {}, None, i + 2
        while j < end:
            y, ws, text = stream[j]
            label = label_of(text)
            if label:
                field = FIELDS[LABELS.index(label)]
                stats[field] = text[len(label):].strip()
                j += 1
                if field == "Saving Throw":
                    while j < end and stream[j][1] and stream[j][1][0][0] > ws[0][0] + 30 and not label_of(stream[j][2]):
                        stats[field] += " " + stream[j][2]
                        j += 1
                    break
            elif field and ws and ws[0][0] > stream[i][1][0][0] + 30:
                stats[field] += " " + text
                j += 1
            else:
                break
        description = join_text([(y, text) for y, ws, text in stream[j:end]])
        reversible = "(Reversible)" in name
        name = re.sub(r"\s*\(Reversible\)", "", name).strip()
        level_text = stats.get("Level", "")
        m = re.match(r"(Cleric|Druid|Magic User|Illusionist)\s+(\d)", level_text, re.I)
        if not m and re.fullmatch(r"\d", level_text.strip()):
            m = re.match(r"(.*) (\d)", CLASS_WORDS[school.split(" ")[0]] + " " + level_text.strip())
        if not m:
            print("skipped spell", name, level_text, file=sys.stderr)
            continue
        found.append({
            "name": name,
            "class": {"magic user": "Magic User"}.get(m.group(1).lower(), m.group(1).capitalize()),
            "level": int(m.group(2)),
            "school": " ".join(school.split(" ")[1:]).replace("/ ", "/"),
            "stats": stats,
            "reversible": reversible,
            "description": description,
        })
    names = {}
    for s in found:
        names.setdefault(s["name"].lower(), set()).add(s["class"])
    entities = []
    for s in found:
        name = s["name"] if len(names[s["name"].lower()]) == 1 else s["name"] + " (" + s["class"] + ")"
        st = s["stats"]
        head = "*{} {}, {}; range {}, duration {}, area {}, components {}, casting time {}, saving throw {}.*".format(
            s["class"], s["level"], s["school"], st.get("Range", ""), st.get("Duration", ""), st.get("Area of Effect", ""),
            st.get("Components", ""), st.get("Casting Time", ""), st.get("Saving Throw", ""))
        entities.append(item("Spells", name, head + "\n\n" + s["description"], "spellStats", {
            "Class": s["class"],
            "Level": s["level"],
            "School": s["school"],
            "Range": st.get("Range", ""),
            "Duration": st.get("Duration", ""),
            "Area of Effect": st.get("Area of Effect", ""),
            "Components": st.get("Components", ""),
            "Casting Time": st.get("Casting Time", ""),
            "Saving Throw": st.get("Saving Throw", ""),
            "Reversible": s["reversible"],
        }))
    return entities


# ---------------------------------------------------------------- equipment (Chapter I tables)

# name, damage S/M, damage L, kind, rate of fire, range increment (ft), encumbrance (lb), cost
WEAPONS = [
    ("Axe, battle", "1d8", "1d8", "Melee", "", 0, "7", "5 gp"),
    ("Axe, hand", "1d6", "1d4", "Melee and thrown", "1", 10, "5", "1 gp"),
    ("Bow, long", "1d6", "1d6", "Missile", "2", 70, "12", "60 gp"),
    ("Bow, short", "1d6", "1d6", "Missile", "2", 50, "8", "15 gp"),
    ("Club", "1d4", "1d3", "Melee and thrown", "1", 10, "3", "2 cp"),
    ("Composite bow, long", "1d6", "1d6", "Missile", "2", 60, "13", "100 gp"),
    ("Composite bow, short", "1d6", "1d6", "Missile", "2", 50, "9", "75 gp"),
    ("Crossbow, heavy", "1d6+1", "1d6+1", "Missile", "1/2", 60, "12", "20 gp"),
    ("Crossbow, light", "1d4+1", "1d4+1", "Missile", "1", 60, "4", "12 gp"),
    ("Dagger", "1d4", "1d3", "Melee and thrown", "2", 10, "1", "2 gp"),
    ("Dart", "1d3", "1d2", "Missile", "3", 15, "1/2", "2 sp"),
    ("Flail, heavy", "1d6+1", "2d4", "Melee", "", 0, "10", "3 gp"),
    ("Flail, light", "1d4+1", "1d4+1", "Melee", "", 0, "4", "6 gp"),
    ("Halberd", "1d10", "2d6", "Melee", "", 0, "18", "9 gp"),
    ("Hammer, war, heavy", "1d6+1", "1d6", "Melee", "", 0, "10", "7 gp"),
    ("Hammer, war, light", "1d4+1", "1d4", "Melee and thrown", "1", 10, "5", "1 gp"),
    ("Javelin", "1d6", "1d4", "Melee and thrown", "1", 20, "4", "5 sp"),
    ("Lance", "2d4+1", "3d6", "Melee", "", 0, "15", "6 gp"),
    ("Mace, heavy", "1d6+1", "1d6", "Melee", "", 0, "10", "10 gp"),
    ("Mace, light", "1d4+1", "1d4+1", "Melee", "", 0, "5", "4 gp"),
    ("Morning star", "2d4", "1d6+1", "Melee", "", 0, "12", "5 gp"),
    ("Pick, heavy", "1d6+1", "2d4", "Melee", "", 0, "10", "8 gp"),
    ("Pick, light", "1d4+1", "1d4", "Melee", "", 0, "4", "5 gp"),
    ("Pole arm", "1d6+1", "1d10", "Melee", "", 0, "8", "6 gp"),
    ("Sling", "1d4+1", "1d6+1", "Missile", "1", 35, "1/2", "5 sp"),
    ("Spear", "1d6", "1d8", "Melee and thrown", "1", 15, "5", "1 gp"),
    ("Staff", "1d6", "1d6", "Melee", "", 0, "5", "Free"),
    ("Sword, claymore or bastard", "2d4", "2d8", "Melee", "", 0, "10", "25 gp"),
    ("Sword, broad", "2d4", "1d6+1", "Melee", "", 0, "8", "10 gp"),
    ("Sword, long", "1d8", "1d12", "Melee", "", 0, "7", "15 gp"),
    ("Sword, scimitar", "1d8", "1d8", "Melee", "", 0, "5", "15 gp"),
    ("Sword, short", "1d6", "1d8", "Melee", "", 0, "3", "8 gp"),
    ("Sword, two-handed", "1d10", "3d6", "Melee", "", 0, "25", "30 gp"),
    ("Trident", "1d6+1", "3d4", "Melee", "", 0, "5", "4 gp"),
]

WEAPON_NOTES = {
    "Javelin": "Long-hafted: double damage when set against a charge.",
    "Lance": "Double damage when set against a charge on foot, or from a charging heavy warhorse.",
    "Pole arm": "Long-hafted: double damage when set against a charge.",
    "Spear": "Long-hafted: double damage when set against a charge.",
    "Trident": "Long-hafted: double damage when set against a charge.",
    "Crossbow, heavy": "Cannot be used from horseback.",
    "Sling": "1d4+1 (large 1d6+1) with sling bullets, 1d4 with stones.",
}

# name, damage S/M, damage L, encumbrance per dozen, cost per dozen
AMMUNITION = [
    ("Arrows (12)", "1d6", "1d6", "4", "2 gp"),
    ("Bolts, heavy crossbow (12)", "1d6+1", "1d6+1", "4", "4 gp"),
    ("Bolts, light crossbow (12)", "1d4+1", "1d4+1", "2", "2 gp"),
    ("Sling bullets (12)", "1d4+1", "1d6+1", "4", "1 gp"),
    ("Sling stones (12)", "1d4", "1d4", "2", "Free"),
]

# name, AC rating, max move, encumbrance, cost, kind
ARMOUR = [
    ("Banded", 4, 90, "35", "90 gp", "Armour"),
    ("Mail hauberk or byrnie (chain)", 5, 90, "30", "75 gp", "Armour"),
    ("Mail, elfin (chain)", 5, 120, "15", "Not sold", "Armour"),
    ("Leather", 8, 120, "15", "5 gp", "Armour"),
    ("Padded gambeson", 8, 90, "10", "4 gp", "Armour"),
    ("Plate", 3, 60, "45", "400 gp", "Armour"),
    ("Ring", 7, 90, "35", "30 gp", "Armour"),
    ("Scale or lamellar", 6, 60, "40", "45 gp", "Armour"),
    ("Splint", 4, 60, "40", "80 gp", "Armour"),
    ("Studded", 7, 90, "20", "15 gp", "Armour"),
    ("Shield, large", 9, 120, "10", "15 gp", "Shield"),
    ("Shield, medium", 9, 120, "8", "12 gp", "Shield"),
    ("Shield, small", 9, 120, "5", "10 gp", "Shield"),
]

SHIELD_NOTES = {
    "Shield, large": "Counts against up to three attackers a round.",
    "Shield, medium": "Counts against up to two attackers a round.",
    "Shield, small": "Counts against one attacker a round.",
}

GEAR = """Ale, pint|1|1 sp
Backpack|10 (empty)|2 gp
Barrel|30 (empty)|2 gp
Bedroll|5|2 sp
Bell|-|1 gp
Belt|-|5 sp
Blanket, woollen|2|5 cp
Block and tackle|5|5 gp
Boots, soft|3|1 gp
Boots, heavy|5|2 gp
Bottle (wine), glass|1|2 gp
Box (empty)|15|1 gp
Bracer, leather (archery)|1|8 sp
Caltrops|2|1 gp
Candle, beeswax|-|1 cp
Canvas (per sq. yd)|1|1 sp
Cauldron and tripod|15|2 gp
Chain (per 10 ft)|10|30 gp
Chalk, piece|-|1 cp
Chest (empty)|25|2 gp
Cloak|2|3 cp
Crowbar|5|2 gp
Dice, bone, pair|-|5 sp
Dice, loaded, pair|-|5 gp
Doublet, linen|1|3 gp
Firewood (per day)|20|1 cp
Fish hook|-|1 sp
Fishing net (per 25 sq. ft)|-|1 sp
Flask (leather)|-|3 cp
Flint and steel|-|1 gp
Gloves, kidskin, pair|1/2|3 gp
Gown, woollen|1|5 cp
Gown, linen|1|3 gp
Gown, silk|1|50+ gp
Grappling hook|4|1 gp
Hammer (tool, not war)|2|5 sp
Holy symbol, silver|1|25 gp
Holy symbol, pewter|1|5 gp
Holy symbol, wooden|1|6 sp
Horse, cart|N/A|15 gp
Horse, nag|N/A|8 gp
Horse, palfrey|N/A|40+ gp
Horse, rouncey|N/A|25 gp
Horse, war, heavy|N/A|500+ gp
Horse, war, light|N/A|200+ gp
Horse, war, medium|N/A|350+ gp
Hose|-|1 gp
Iron spikes, dozen|5|1 gp
Ladder (per 10 ft)|20|5 sp
Lamp (bronze)|1|1 sp
Lantern, bullseye|3|12 gp
Lantern, hooded|2|7 gp
Lock|1|20+ gp
Manacles|2|15 gp
Mirror (small steel)|1/2|20 gp
Mirror (small silver)|1/2|45 gp
Mule|N/A|18 gp
Musical instrument|1+|5+ gp
Needle and thread|-|3 cp
Oil (lamp) (per pint)|1|1 sp
Ox|N/A|15 gp
Parchment (per sheet)|-|2 sp
Pin (cloak)|-|4 sp
Piton|1/2|1 sp
Pole (per 10 ft)|8|2 sp
Pony|N/A|12 gp
Pot, iron|10|5 sp
Pouch, belt, large|2 (empty)|4 sp
Pouch, belt, small|1 (empty)|2 sp
Quill (pen)|-|1 sp
Quiver (holds 12 arrows)|1 (empty)|1 gp
Quiver (holds 24 arrows)|2 (empty)|25 sp
Quiver (holds 12 bolts)|1 (empty)|12 sp
Quiver (holds 24 bolts)|2 (empty)|3 gp
Rations, standard (per day)|2|2 gp
Rations, trail (per day)|1|6 gp
Reins, bit and bridle|5|2 gp
Robe, linen|1|3 gp
Robe, silk|1|60+ gp
Rope, hemp (per 50 ft)|10|1 gp
Rope, silk (per 50 ft)|5|10 gp
Sack, small|1/2 (empty)|9 cp
Sack, large|1 (empty)|15 cp
Saddle and stirrups|20|10 gp
Satchel|5 (empty)|1 gp
Scrollcase, bone|1/2|4 gp
Scrollcase, leather|1/2|1 gp
Shoes, common|1|5 sp
Shoes, noble|1|30+ gp
Shovel|8|2 gp
Signal whistle|-|8 sp
Skillet|5|1 gp
Soap (per lb)|1|5 sp
Spell book (blank)|5|25 gp
Tent|20|10 gp
Thieves' tools|1|30 gp
Torch|1|1 cp
Tunic, woollen|1|5 cp
Tunic, banqueting|1|10+ gp
Twine, linen (per 100 ft)|1/2|8 cp
Vellum (per sheet)|-|3 sp
Wagon, small|N/A|100 gp
Wagon, large|N/A|250 gp
Water, holy (per vial)|1/2|25 gp
Waterskin (3 pint)|1 (empty)|1 gp
Whetstone|1/2|2 cp
Wine, pint|1|5 sp"""

GEAR_NOTES = {
    "Lantern, bullseye": "Lights 80 ft in a 10 ft wide beam and burns a pint of oil every 4 hours; can be masked.",
    "Lantern, hooded": "Lights a 30 ft radius and burns a pint of oil every 4 hours.",
    "Torch": "Lights 40 ft and burns out in 6 turns (1 hour).",
    "Candle, beeswax": "Lights 20 ft and burns out in 30 minutes.",
    "Backpack": "Holds 3 cubic ft or 30 lb.",
    "Sack, small": "Holds 1 cubic ft or 10 lb.",
    "Sack, large": "Holds 4 cubic ft or 40 lb.",
    "Pouch, belt, small": "Holds 1/4 cubic ft or 2.5 lb.",
    "Pouch, belt, large": "Holds 1/2 cubic ft or 5 lb.",
    "Waterskin (3 pint)": "Holds 3 pints.",
}


def equipment():
    out = []
    for name, sm, large, kind, rof, rng, enc, cost in WEAPONS:
        bits = ["Damage {} against small and man-sized foes, {} against large.".format(sm, large)]
        if kind == "Missile":
            bits.append("Missile weapon: {} shots a round, -2 to hit per {} ft range increment.".format(rof, rng))
        elif kind == "Melee and thrown":
            bits.append("Can be hurled: {} a round, -2 to hit per {} ft range increment, STR adds to damage.".format(rof, rng))
        if name in WEAPON_NOTES:
            bits.append(WEAPON_NOTES[name])
        out.append(item("Weapons", name, " ".join(bits), "weaponStats", {
            "Damage SM": sm, "Damage L": large, "Kind": kind, "Rate of Fire": rof,
            "Range Increment": rng, "Magic Bonus": 0, "Encumbrance": enc, "Cost": cost}))
    for name, sm, large, enc, cost in AMMUNITION:
        out.append(item("Equipment", name, "Ammunition: damage {} against small and man-sized foes, {} against large.".format(sm, large),
                        "equipmentStats", {"Weight": enc, "Cost": cost}))
    for name, ac, move, enc, cost, kind in ARMOUR:
        if kind == "Shield":
            text = "Improves armour class by 1. " + SHIELD_NOTES[name]
        else:
            text = "Armour class {} (base 10); fastest move {} ft a round.".format(ac, move)
        out.append(item("Armour", name, text, "armourStats", {
            "Kind": kind, "AC Rating": ac, "Magic Bonus": 0, "Max Move": move, "Encumbrance": enc, "Cost": cost}))
    for line in GEAR.splitlines():
        name, weight, cost = line.split("|")
        out.append(item("Equipment", name, GEAR_NOTES.get(name, ""), "equipmentStats", {"Weight": weight, "Cost": cost}))
    return out


# ---------------------------------------------------------------- monsters (statistics only)

MONSTER_LABELS = ["Frequency:", "No. Encountered:", "Size:", "Move:", "Armour Class:", "Hit Dice:", "Attacks:", "Damage:",
                  "Special Attacks:", "Special Defences:", "Magic Resistance:", "Lair Probability:", "Intelligence:",
                  "Alignment:", "Level/XP:"]


def split_columns(words, starts):
    cols = [[] for _ in starts]
    for w in words:
        k = 0
        for i, s in enumerate(starts):
            if w[0] >= s - 4:
                k = i
        cols[k].append(w[4])
    return [" ".join(c) for c in cols]


def word_groups(words, gap=9):
    groups = []
    for w in words:
        if groups and w[0] - groups[-1][-1][2] < gap:
            groups[-1].append(w)
        else:
            groups.append([w])
    return groups


def line_text(ws):
    return " ".join(w[4] for w in ws)


def table_rows(lines, start, x0, limit):
    """The label rows of a stat block from its Frequency line, each with its value words."""
    rows, label = [], None
    for y, ws in lines[start:]:
        region = [w for w in ws if x0 - 3 <= w[0] < limit]
        if not region:
            continue
        text = line_text(region)
        hit = next((l for l in MONSTER_LABELS if text.startswith(l)), None)
        if hit:
            label = hit[:-1]
            rows.append([label, region[len(hit.split(" ")):]])
            if hit == "Level/XP:":
                break
        elif label and region[0][0] > x0 + 40:
            rows[-1][1].extend(region)
        else:
            break
    return rows


def variants(name, header, rows):
    groups = word_groups(header)
    starts = [g[0][0] for g in groups]
    names = [line_text(g) for g in groups]
    cols = [{} for _ in names]
    for lab, ws in rows:
        for k, v in enumerate(split_columns(ws, starts)):
            cols[k][lab] = v
    out = []
    for nm, stats in zip(names, cols):
        if not name or nm.lower() == name.lower() or name.split(" ")[0].lower() in nm.lower():
            out.append((nm, stats))
        else:
            out.append((name + ", " + nm, stats))
    return out


def is_header(ws, x0):
    return ws and ws[0][0] >= x0 + 55 and not any(w[4].endswith(":") for w in ws)


def monster_blocks():
    found, stream = [], []
    for width, words in pdf_pages(192, 320):
        mid = width / 2 - 1
        lines = group_lines(words)
        used = set()
        for idx, (y0, ws) in enumerate(lines):
            for fw in ws:
                if fw[4] != "Frequency:" or fw[0] >= mid:
                    continue
                if not any(w[0] >= mid for w in ws) or idx == 0:
                    continue
                header = [w for w in lines[idx - 1][1] if w[0] >= fw[0] + 55]
                if not header or y0 - lines[idx - 1][0] > 11 or not any(w[0] >= mid for w in header) or any(w[4].endswith(":") for w in lines[idx - 1][1]):
                    continue
                rows = table_rows(lines, idx, fw[0], width)
                if not rows or rows[-1][0] != "Level/XP":
                    continue
                above = [ws2 for y, ws2 in lines[:idx - 1] if ws2 and ws2[0][0] < fw[0] + 40 and lines[idx - 1][0] - y <= 20]
                name = line_text([w for w in above[-1] if w[0] < mid]) if above else ""
                found.extend(variants(name, header, rows))
                y_end = next(y for y, ws2 in lines[idx:] if any(w[4] == "Level/XP:" for w in ws2))
                used.update(id(w) for y, ws2 in lines if lines[idx - 1][0] - 0.1 <= y <= y_end + 0.1 for w in ws2)
        rest = [w for w in words if id(w) not in used]
        for left in (True, False):
            for y, ws in group_lines([w for w in rest if (w[0] < mid) == left]):
                text = line_text(ws)
                if re.fullmatch(r"\d+", text) or re.fullmatch(r"(\d+ )?Monsters( \d+)?", text):
                    continue
                stream.append((y, ws))
    for idx, (y0, ws) in enumerate(stream):
        if not ws or ws[0][4] != "Frequency:":
            continue
        x0 = ws[0][0]
        rows = table_rows(stream, idx, x0, 10000)
        if not rows or rows[-1][0] != "Level/XP":
            print("incomplete stat block near", line_text(stream[idx - 1][1]), file=sys.stderr)
            continue
        before = [ws2 for y, ws2 in stream[max(0, idx - 3):idx]]
        header = before[-1] if before and is_header(before[-1], x0) else []
        names = before[:-1] if header else before
        name = line_text(names[-1]) if names else ""
        if name.startswith("(") and len(names) > 1:
            name = line_text(names[-2]) + " " + name
        if header:
            found.extend(variants(name, header, rows))
        else:
            found.append((name, {lab: line_text(v) for lab, v in rows}))
    return found


def first_int(text, fallback):
    m = re.search(r"-?\d+", text)
    return int(m.group(0)) if m else fallback


def size_key(text):
    t = text.lower()
    if t.startswith("small"):
        return "S"
    if t.startswith("large") or t.startswith("huge") or t.startswith("gigantic"):
        return "L"
    return "M"


def frequency_key(text):
    t = text.lower()
    for key in ["very rare", "uncommon", "common", "rare", "unique"]:
        if t.startswith(key):
            return key.capitalize()
    return "Rare"


def average_hp(hd):
    m = re.match(r"\s*(\d+)\s*([+-]\s*\d+)?", hd)
    if "hp" in hd.lower():
        dice = re.match(r"\s*(\d+)d(\d+)", hd)
        if dice:
            return max(1, int(dice.group(1)) * (int(dice.group(2)) + 1) // 2)
        return max(1, first_int(hd, 1))
    if not m:
        return 4
    whole = int(m.group(1))
    plus = int(m.group(2).replace(" ", "")) if m.group(2) else 0
    return max(1, (whole * 9) // 2 + plus)


def clean_name(name):
    name = re.sub(r"\s+", " ", name).strip()
    return name


def monsters():
    out, seen = [], set()
    for name, st in monster_blocks():
        name = clean_name(name)
        parts_ok = all(re.match(r"[A-Z(]", part.strip()) and len(part.split()) <= 5 for part in name.split(","))
        fields_ok = all(len(v) <= 70 for v in st.values())
        merged = [st.get("Hit Dice", ""), st.get("Move", ""), st.get("Level/XP", "")]
        fields_ok = fields_ok and not any(re.search(r"(\d|ft)\s+\d", v) and not re.search(r" (to|or|and) ", v) for v in merged)
        fields_ok = fields_ok and name.count("(") == name.count(")")
        ok = (parts_ok and fields_ok and re.fullmatch(r"[A-Z(][^:]{1,48}", name) and re.search(r"\d", st.get("Hit Dice", ""))
              and re.fullmatch(r"-?\d+.*", st.get("Armour Class", "")) and -10 <= first_int(st.get("Armour Class", ""), 99) <= 10
              and ("ft" in st.get("Move", "") or "Nil" in st.get("Move", "")))
        if not ok or name.lower() in seen:
            print("dropped monster", repr(name), st.get("Hit Dice"), st.get("Armour Class"), st.get("Move"), file=sys.stderr)
            continue
        seen.add(name.lower())
        hd = st.get("Hit Dice", "1")
        damage = st.get("Damage", "")
        parts = [p.strip() for p in re.split(r"/", damage) if p.strip()]
        attacks = []
        if re.search(r"\d+d\d+", damage):
            for k, p in enumerate(parts):
                dm = re.search(r"\d+d\d+(\s*[+-]\s*\d+)?", p)
                if dm:
                    attacks.append({"Name": "Attack " + str(k + 1) if len(parts) > 1 else "Attack", "Damage": dm.group(0).replace(" ", "")})
        if not attacks:
            attacks.append({"Name": "Weapon", "Damage": "1d6"})
        hp = average_hp(hd)
        line = "; ".join("{} {}".format(k, v) for k, v in st.items() if v)
        stats = {
            "Frequency": frequency_key(st.get("Frequency", "")),
            "No Encountered": st.get("No. Encountered", ""),
            "Size": size_key(st.get("Size", "")),
            "Move": st.get("Move", ""),
            "Armour Class": first_int(st.get("Armour Class", ""), 10),
            "Hit Dice": hd,
            "Max HP": hp,
            "HP": hp,
            "Attacks": st.get("Attacks", ""),
            "Damage": damage,
            "Special Attacks": st.get("Special Attacks", ""),
            "Special Defences": st.get("Special Defences", ""),
            "Magic Resistance": st.get("Magic Resistance", ""),
            "Lair Probability": st.get("Lair Probability", ""),
            "Intelligence": st.get("Intelligence", ""),
            "Alignment": st.get("Alignment", ""),
            "Level XP": st.get("Level/XP", ""),
        }
        text = ("*" + line + ".*\n\nStatistics from OSRIC 2.2, chapter V. The monster's description is not included; "
                "see the book for its habits, special attacks and treasure. Size is given as S, M or L.")
        out.append(item("Creature", name, text, "creatureTable", stats, {"Attacks": attacks}, "Monster"))
    return out


# ---------------------------------------------------------------- magic items (names and values only)

SECTIONS = [
    ("POTIONS", "Potion"), ("SCROLLS", "Scroll"), ("RODS, STAVES AND WANDS", "Wand"),
    ("MAGIC ARMOUR AND SHIELDS", "Armour or Shield"), ("MAGIC SWORDS", "Sword"), ("MISCELLANEOUS WEAPONS", "Weapon"),
    ("MISCELLANEOUS MAGIC", "Miscellaneous"), ("RINGS", "Ring"), ("CURSED ITEMS", "Miscellaneous"), ("ARTIFACTS", "Artifact"),
]


def item_values():
    text = subprocess.run(["pdftotext", "-f", str(323 + OFFSET), "-l", str(327 + OFFSET), "-layout", PDF, "-"],
                          capture_output=True, text=True, check=True).stdout
    values = {}
    for line in text.splitlines():
        cells = [c.strip() for c in re.split(r"\s{2,}", line) if c.strip()]
        for a, b in zip(cells, cells[1:]):
            if re.fullmatch(r"[\d,]+", b) and re.search(r"[A-Za-z]{3}", a) and not re.search(r"\d", a):
                values[a.lower()] = b
    return values


USERS = {"A": "assassins", "C": "clerics", "D": "druids", "F": "fighters", "I": "illusionists", "M": "magic users",
         "P": "paladins", "R": "rangers", "T": "thieves"}

KIND_WORDS = {"Potion": "a potion", "Scroll": "a scroll", "Rod": "a rod", "Staff": "a staff", "Wand": "a wand",
              "Armour or Shield": "magic armour or a shield", "Sword": "a magic sword", "Weapon": "a magic weapon",
              "Miscellaneous": "an item of miscellaneous magic", "Ring": "a ring", "Artifact": "an artifact"}


def users_text(code):
    if code.lower() in ("any", "all"):
        return "any class"
    if re.fullmatch(r"[ACDFIMPRT]+", code):
        names = [USERS[c] for c in code]
        return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    return code


def magic_items():
    values = item_values()
    stream = column_stream(328, 374, ["Treasure"])
    kind, sub, out, seen = None, None, [], set()
    for y, ws, line in stream:
        upper = line.strip()
        for head, k in SECTIONS:
            if upper == head or upper.replace(" &", ",") == head or upper.startswith(head.split(" ")[0] + " " + head.split(" ")[1] if " " in head else head) and upper.isupper():
                kind, sub = k, None
        if upper in ("RODS", "STAVES", "WANDS"):
            sub = {"RODS": "Rod", "STAVES": "Staff", "WANDS": "Wand"}[upper]
        if not kind:
            continue
        m = re.match(r"^([A-Z][A-Za-z’'&,.\- +]{2,60}?) \(([^)]{1,60})\):", line)
        if not m:
            continue
        name, users = m.group(1).strip(), m.group(2).strip()
        k = sub if kind == "Wand" and sub else kind
        if k in ("Rod", "Staff", "Wand") and not name.startswith(k):
            name = k + " of " + ("the " if name == "Serpent" else "") + name
        if k == "Potion" and not re.match(r"(Oil|Philtre|Elixir|Potion)", name):
            name = "Potion of " + name
        if name.lower() in seen or " " not in name:
            continue
        seen.add(name.lower())
        value = values.get(name.lower(), "")
        if not value:
            short = re.sub(r"^(Potion|Ring|Rod|Staff|Wand|Scroll) of (the )?", "", name).lower()
            value = values.get(short, "") or values.get(re.sub(r"^(rod|staff|wand) of ", "", name.lower()), "")
        out.append(item("Magic Items", name,
                        "Usable by {}. {} from OSRIC 2.2, chapter VI; its description is not included here, see the book.".format(
                            users_text(users), KIND_WORDS[k].capitalize()),
                        "magicItemStats", {"Kind": k, "XP Value": "", "GP Value": value + " gp" if value else ""}))
    return out


def main():
    entities = spells() + equipment() + monsters() + magic_items()
    library = {
        "name": "OSRIC open content",
        "url": "/systems/osric/osric.json",
        "gamemaster": "",
        "description": "Spells (full text) and weapons, armour and equipment from OSRIC 2.2 chapters I and II, Open Game Content under the Open Game License 1.0a, text copyright Stuart Marshall; monster statistics from chapter V and magic item names and values from chapter VI, numbers only. See LICENSE-osric.md next to this library. OSRIC is a trademark of Matthew Finch and Stuart Marshall; this library is not affiliated with or endorsed by them.",
        "entities": entities,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    counts = {}
    for e in entities:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    print(counts)


main()
