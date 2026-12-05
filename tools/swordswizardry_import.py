"""Builds the Swords & Wizardry library: monsters, spells, weapons, armour and gear.

Source: Swords & Wizardry Core Rules, Second Print Edition (9 March 2009),
Copyright 2008 Matthew J. Finch, in the HTML edition at
https://mojobob.com/roleplay/swordsandwizardry/sw_html/index.html. Its
"Publishing your own materials" page says: "This entire work is designated
as Open Game Content under the OGL, with the exception of the trademarks
"Swords & Wizardry," "S&W," and "Mythmere Games," and with the exception of
all artwork." No artwork is used. The Complete and Complete Revised books are
not used as a source for text: their Open Game Content designation could not
be read, and Complete Revised is published under Mythmere's AELF licence.

Monsters and spells are read from the saved HTML pages (sw23_monsters.html and
sw19_spells.html); the equipment lists are short and typed in below from
sw06_equipment.html. Monster text is kept as it stands; to-hit bonuses,
average hit points and ascending AC are worked out from the stat lines.

    python3 -I tools/swordswizardry_import.py <folder with the html pages> systems/swordswizardry/swcore.json
"""

import html
import json
import re
import sys

SYSTEM = "SwordsWizardry"
SRC = sys.argv[1]
OUT = sys.argv[2]


def page_text(name):
    with open(SRC + "/" + name, encoding="utf-8", errors="replace") as f:
        t = f.read()
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
    t = re.sub(r"</(p|tr|h\d|li|div)>", "\n", t)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t).replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    lines = [l.strip() for l in t.split("\n")]
    return [l for l in lines if l]


def first_int(text, fallback=0):
    m = re.search(r"-?\d+", text.replace(",", ""))
    return int(m.group(0)) if m else fallback


def clean(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"([a-z])(AC|HD|Atk|Move)\b", r"\1 \2", text)
    text = re.sub(r",([A-Za-z])", r", \1", text)
    return text


STAT_KEYS = ["Armour Class", "Hit Dice", "Attacks", "Saving Throw", "Special", "Move", "Challenge Level/XP", "HDE/XP"]


def stat_key(line):
    for key in STAT_KEYS:
        if line.startswith(key):
            return key
    return None


def dice_average(text):
    total = 0.0
    for count, sides in re.findall(r"(\d+)\s*d\s*(\d+)", text):
        total += int(count) * (int(sides) + 1) / 2
    rest = re.sub(r"\d+\s*d\s*\d+", "", text)
    return total, rest


def average_hp(hd):
    """Average hit points: d8 per hit die, a flat number for "45 hit points"."""
    text = hd.replace("—", "-")
    if re.search(r"\bHD\b", text):
        dice, rest = dice_average(text)
        return max(1, int((dice + sum(int(x) for x in re.findall(r"\d+", rest))) * 4.5))
    if re.search(r"hit points|hp|points", text) and "+" not in text:
        dice, rest = dice_average(text)
        return max(1, int(dice) if dice else first_int(text, 1))
    m = re.match(r"\s*(\d+)(?:\s*([+-])\s*(\d+)(?!\s*d))?", text)
    if not m:
        return 2
    dice = int(m.group(1))
    extra = int(m.group(3) or 0) * (-1 if m.group(2) == "-" else 1)
    if dice == 0:
        return max(1, 2 + extra)
    return max(1, dice * 9 // 2 + extra)


def attack_bonus(hd, hp):
    """A monster's to-hit bonus is its hit dice, up to +15; below 1 HD it is 0."""
    text = hd.replace("—", "-")
    if re.search(r"\bHD\b|hit points", text):
        return min(15, int(hp / 4.5))
    if re.match(r"\s*\d*\s*d", text) or "/" in text or "<" in text or "hp" in text:
        return 0
    return min(15, first_int(text, 0))


def split_attacks(text):
    rows = []
    for part in re.split(r",|\band\b|\bor\b", text):
        part = part.strip()
        m = re.match(r"(.*?)\(([^)]*)\)", part)
        if m:
            name = m.group(1).strip() or "Attack"
            damage = m.group(2).strip()
            dmg = re.match(r"\d+d\d+(?:\s*[+-]\s*\d+)?", damage)
            rows.append({"Name": name[:1].upper() + name[1:], "Damage": dmg.group(0).replace(" ", "") if dmg else damage})
    return rows


def monsters():
    lines = page_text("sw23_monsters.html")
    start = lines.index("Monster Descriptions", 1)
    lines = lines[start:]
    starts = [i for i, l in enumerate(lines) if l.startswith("Armour Class")]
    result = []
    groups = {}
    group = None
    for n, i in enumerate(starts):
        name = lines[i - 1]
        stats = {}
        j = i
        key = None
        while j < len(lines):
            k = stat_key(lines[j])
            if k:
                key = k
                stats[key] = clean(lines[j][len(k):].lstrip(" :"))
            elif key in ("Challenge Level/XP", "HDE/XP") and re.match(r"^\d+ HD \(", lines[j]):
                stats[key] += " " + clean(lines[j])
            else:
                break
            j += 1
        end = starts[n + 1] - 1 if n + 1 < len(starts) else len(lines)
        body = []
        for l in lines[j:end]:
            if l in ("Page Top", "Next >", "Main Contents", "< Previous") or re.fullmatch(r"[A-Z]", l):
                continue
            if body and len(l) < 30 and not l.endswith(".") and l != lines[end]:
                group = l
                groups[group] = []
                continue
            if group and body:
                groups[group].append(clean(l))
                continue
            body.append(l)
        group = None
        next_name = lines[end] if end < len(lines) else ""
        while body and (body[-1] == next_name or (len(body[-1]) < 40 and not body[-1].endswith("."))):
            body.pop()
        cl_xp = stats.get("Challenge Level/XP", stats.get("HDE/XP", ""))
        cl_m = re.search(r"(\d+|A|B)\s*/\s*([\d,]+)", cl_xp)
        challenge = int(cl_m.group(1)) if cl_m and cl_m.group(1).isdigit() else 0
        xp = int(cl_m.group(2).replace(",", "")) if cl_m else 0
        ac_text = stats.get("Armour Class", "9 [10]")
        ac_m = re.search(r"(-?\d+)\s*\[", ac_text)
        ac = int(ac_m.group(1)) if ac_m else first_int(ac_text, 9)
        hd = stats.get("Hit Dice", "1").replace("–", "-").strip()
        hp = average_hp(hd)
        summary = "*Armour Class " + ac_text + ", Hit Dice " + hd + ", Attacks " + stats.get("Attacks", "") + ", Saving Throw " + stats.get("Saving Throw", "") + ", Special " + stats.get("Special", "") + ", Move " + stats.get("Move", "") + ", Challenge Level/XP " + cl_xp + ".*"
        result.append({
            "type": "Creature",
            "name": name,
            "description": summary + "\n\n" + "\n\n".join(clean(b) for b in body),
            "images": {},
            "rulesets": [{"system": SYSTEM, "implementation": {"creatureTable": {
                "Stats": {
                    "Armour Class": ac,
                    "Hit Dice": hd,
                    "Attack Bonus": attack_bonus(hd, hp),
                    "Max HP": hp,
                    "HP": hp,
                    "Saving Throw": first_int(stats.get("Saving Throw", "15"), 15),
                    "Move": stats.get("Move", ""),
                    "Challenge Level": challenge,
                    "XP": xp,
                    "Attacks": stats.get("Attacks", ""),
                    "Special": stats.get("Special", ""),
                },
                "Attacks": split_attacks(stats.get("Attacks", "")),
            }}}],
        })
    for entry in result:
        for header, text in groups.items():
            if text and entry["name"].startswith(header.rstrip("s") + ","):
                entry["description"] += "\n\n" + "\n\n".join(text)
    return result


LEVEL = re.compile(r"(Cleric|Magic-user)[,.]?\s*(\d+)\w*\s*Level", re.I)


def spells():
    lines = page_text("sw19_spells.html")
    starts = [i for i, l in enumerate(lines) if l.startswith("Spell Level")]
    result = []
    for n, i in enumerate(starts):
        name = lines[i - 1]
        level_line = lines[i]
        found = LEVEL.findall(level_line)
        if len(found) < len(re.findall(r"Cleric|Magic-user", level_line, re.I)):
            m = re.search(r"(\d+)\w*\s*Level", level_line)
            classes = re.findall(r"Cleric|Magic-user", level_line, re.I)
            found = [(c, m.group(1)) for c in classes]
        fields = {"Range": "", "Duration": ""}
        j = i + 1
        while j < len(lines) and re.match(r"^(Range|Duration)\s*:", lines[j]):
            k, v = lines[j].split(":", 1)
            fields[k.strip()] = clean(v)
            j += 1
        end = starts[n + 1] - 1 if n + 1 < len(starts) else len(lines)
        body = [clean(l) for l in lines[j:end] if l not in ("Page Top", "Next >", "Main Contents", "< Previous") and not re.fullmatch(r"\[?[A-Z]\]?", l)]
        while body and len(body[-1]) < 40 and not body[-1].endswith("."):
            body.pop()
        for cls, lvl in found:
            cls_name = "Magic-User" if cls.lower().startswith("magic") else "Cleric"
            title = name if len(found) == 1 else name + " (" + cls_name + ")"
            result.append({
                "type": "Spells",
                "name": title,
                "description": "*" + cls_name + " " + lvl + ", range " + fields["Range"] + ", duration " + fields["Duration"] + ".*\n\n" + "\n\n".join(body),
                "images": {},
                "rulesets": [{"system": SYSTEM, "implementation": {"spellStats": {"Stats": {
                    "Class": cls_name,
                    "Level": int(lvl),
                    "Range": fields["Range"],
                    "Duration": fields["Duration"],
                }}}}],
            })
    names = [e["name"] for e in result]
    for e in result:
        if names.count(e["name"]) > 1:
            e["name"] += " (" + e["rulesets"][0]["implementation"]["spellStats"]["Stats"]["Class"] + ")"
    return result


# name, damage, weight, cost, kind, rate of fire, range increment (ft), notes
WEAPONS = [
    ("Axe, battle", "1d8", 15, "5 gp", "Melee", "", 0, "One or two-handed; +1 damage two-handed."),
    ("Axe, hand", "1d6", 10, "1 gp", "Melee or Missile", "2", 10, "Can be thrown."),
    ("Club", "1d4", 10, "0 gp", "Melee", "", 0, ""),
    ("Dagger", "1d4", 2, "2 gp", "Melee", "", 0, ""),
    ("Hammer, war", "1d4+1", 10, "1 gp", "Melee", "", 0, ""),
    ("Lance", "2d4+1", 15, "6 gp", "Melee", "", 0, ""),
    ("Mace, heavy", "1d6+1", 10, "10 gp", "Melee", "", 0, ""),
    ("Mace, light", "1d4+1", 5, "4 gp", "Melee", "", 0, ""),
    ("Spear", "1d6", 10, "1 gp", "Melee or Missile", "1", 20, "One or two-handed; +1 damage two-handed. Can be thrown."),
    ("Staff", "1d6", 10, "0 gp", "Melee", "", 0, ""),
    ("Sword, bastard", "1d8", 10, "20 gp", "Melee", "", 0, "One or two-handed; +1 damage two-handed."),
    ("Sword, long", "1d8", 10, "15 gp", "Melee", "", 0, ""),
    ("Sword, short", "1d6", 5, "8 gp", "Melee", "", 0, ""),
    ("Sword, two-handed", "1d10", 15, "30 gp", "Melee", "", 0, ""),
    ("Bow, long", "1d6", 5, "60 gp", "Missile", "2", 70, "Damage is the arrow's."),
    ("Bow, short", "1d6", 5, "15 gp", "Missile", "2", 50, "Damage is the arrow's."),
    ("Crossbow, heavy", "1d6+1", 5, "20 gp", "Missile", "1/2", 80, "Damage is the heavy bolt's."),
    ("Crossbow, light", "1d4+1", 5, "12 gp", "Missile", "1", 60, "Damage is the light bolt's."),
    ("Dart", "1d3", 1, "2 sp", "Missile", "3", 15, ""),
    ("Javelin", "1d6", 5, "5 sp", "Missile", "1", 20, ""),
    ("Sling", "1d4", 5, "2 sp", "Missile", "1", 40, "Damage is the sling stone's."),
]

# name, AC bonus, weight, cost
ARMOUR = [
    ("Leather", 2, 25, "5 gp"),
    ("Ring", 3, 40, "30 gp"),
    ("Chain", 4, 50, "75 gp"),
    ("Plate", 6, 70, "100 gp"),
    ("Shield", 1, 10, "15 gp"),
]

GEAR = [
    ("Arrows (20)", "2 gp", "1", "Damage 1d6."), ("Bolt, heavy (20)", "2 gp", "1", "Damage 1d6+1."), ("Bolt, light (20)", "4 gp", "1", "Damage 1d4+1."),
    ("Stones, sling (20)", "0 gp", "5", "Damage 1d4."),
    ("Backpack (30 pound capacity)", "5 gp", "", ""), ("Barrel", "2 gp", "", ""), ("Bedroll", "2 sp", "", ""), ("Bell", "1 gp", "", ""),
    ("Block and tackle", "5 gp", "", ""), ("Bottle (wine), glass", "2 gp", "", ""), ("Candle", "1 cp", "", ""), ("Canvas (sq. yd)", "1 sp", "", ""),
    ("Case (map or scroll)", "1 gp", "", ""), ("Chain (10 ft)", "30 gp", "", ""), ("Chalk, 1 piece", "5 cp", "", ""), ("Chest", "2 gp", "", ""),
    ("Crowbar", "2 sp", "", ""), ("Fishing net (25 sq feet)", "4 gp", "", ""), ("Flask (leather)", "3 cp", "", ""), ("Flint & Steel", "1 gp", "", ""),
    ("Garlic (1 pound)", "1 sp", "", ""), ("Grappling Hook", "1 gp", "", ""), ("Hammer", "5 sp", "", ""), ("Holy Symbol, wooden", "1 gp", "", ""),
    ("Holy Symbol, silver", "25 gp", "", ""), ("Holy Water", "25 gp", "", ""), ("Ink (1 oz)", "1 gp", "", ""), ("Ladder (10 ft)", "5 cp", "", ""),
    ("Lamp (bronze)", "1 sp", "", ""), ("Lantern, bullseye", "12 gp", "", "A beam of light 60 ft long and 10 ft wide."),
    ("Lantern, hooded", "7 gp", "", "Light in a 30 ft radius."), ("Lock", "20+ gp", "", ""), ("Manacles", "15 gp", "", ""),
    ("Mirror (small steel)", "20 gp", "", ""), ("Musical Instrument", "5 gp", "", ""), ("Oil (lamp), 1 pint", "1 sp", "", "Burns for 4 hours in a lantern."),
    ("Parchment (sheet)", "2 sp", "", ""), ("Pole, 10 ft", "2 sp", "", ""), ("Pot, iron", "5 sp", "", ""), ("Rations, trail (day)", "5 sp", "", ""),
    ("Rations, dried (day)", "1 gp", "", ""), ("Rope, hemp (50 ft)", "1 gp", "", ""), ("Rope, silk (50 ft)", "10 gp", "", ""),
    ("Sack (15 pounds capacity)", "1 gp", "", ""), ("Sack (30 pounds capacity)", "2 gp", "", ""), ("Shovel", "2 gp", "", ""),
    ("Signal Whistle", "5 sp", "", ""), ("Spellbook (blank)", "25 gp", "", ""), ("Spike, iron", "5 cp", "", ""), ("Tent", "10 gp", "", ""),
    ("Torch", "1 cp", "", "Burns for one hour; light in a 30 ft radius."), ("Waterskin", "1 gp", "", ""), ("Wolvesbane", "1 sp", "", ""),
    ("Cart, Hand", "10 gp", "", "Transportation."), ("Galley, Small (50 rowers)", "2,000 gp", "", "Transportation."),
    ("Galley, Large (100 rowers)", "4,000 gp", "", "Transportation."), ("Horse, Riding", "40 gp", "", "Transportation."),
    ("Horse, War", "200 gp", "", "Transportation."), ("Mule", "20 gp", "", "Transportation."), ("Rowboat", "20 gp", "", "Transportation."),
    ("Wagon", "50 gp", "", "Transportation."),
]


def item(type_name, ruleset, name, stats, description=""):
    return {"type": type_name, "name": name, "description": description, "images": {},
            "rulesets": [{"system": SYSTEM, "implementation": {ruleset: {"Stats": stats}}}]}


def price_cp(cost):
    """The cost in copper pieces, for the creation wizard's shopping step: "2,000 gp" is 200000, "20+ gp" 2000."""
    m = re.match(r"\s*([\d,]+)\+?\s*(gp|sp|cp)", cost)
    if not m:
        return 0
    return int(m.group(1).replace(",", "")) * {"gp": 100, "sp": 10, "cp": 1}[m.group(2)]


def gear():
    out = []
    for name, dmg, weight, cost, kind, rof, incr, notes in WEAPONS:
        out.append(item("Weapons", "weaponStats", name, {"Damage": dmg, "Kind": kind, "Rate of Fire": rof, "Range Increment": incr, "Weight": weight, "Cost": cost, "PriceCP": price_cp(cost)}, notes))
    for name, bonus, weight, cost in ARMOUR:
        out.append(item("Armour", "armourStats", name, {"AC Bonus": bonus, "Weight": weight, "Cost": cost, "PriceCP": price_cp(cost)},
                        "Effect on AC -" + str(bonus) + " [+" + str(bonus) + "]. Magical armour weighs half normal."))
    for name, cost, weight, notes in GEAR:
        stats = {"Cost": cost, "PriceCP": price_cp(cost)}
        if weight:
            stats["Weight"] = int(weight)
        out.append(item("Equipment", "equipmentStats", name, stats, notes))
    return out


library = {
    "name": "Swords & Wizardry Core Rules (OGL)",
    "description": "Monsters, Cleric and Magic-User spells, weapons, armour and equipment from Swords & Wizardry Core Rules, Copyright 2008 Matthew J. Finch, Open Game Content under the Open Game License 1.0a. Armour Class is given as descending AC with ascending AC in brackets. See LICENSE-swordswizardry.md next to this library. Swords & Wizardry, S&W and Mythmere Games are trademarks of Mythmere Games LLC; this library is not affiliated with or endorsed by Mythmere Games.",
    "url": "/systems/swordswizardry/swcore.json",
    "gamemaster": "",
    "entities": monsters() + spells() + gear(),
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(library["entities"]), "items")
