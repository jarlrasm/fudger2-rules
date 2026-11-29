"""Builds the Tales of the Valiant library from the Black Flag Reference Document.

Kobold Press publishes the Black Flag Roleplaying Reference Document (BFRD),
the open rules of Tales of the Valiant, at https://koboldpress.com/Black-Flag-Roleplaying.
Version 1.0 (July 2025) and later are under the Creative Commons Attribution
4.0 International License (earlier versions were ORC). This reads the
Markdown edition of BFRD 1.0 by Stephen Hurd (CC BY 4.0),
https://github.com/RealDeuce/bfrd-obsidian at commit
efd1950c02b73d0f8872acc5f1570ec57103b2bc, and writes lineages, heritages,
backgrounds, talents, spells and rituals, weapons, armor, gear, magic items
and monsters (with animals and NPCs), plus the spell slot tables as frules.

    git clone https://github.com/RealDeuce/bfrd-obsidian && git -C bfrd-obsidian checkout efd1950c
    python3 -I tools/valiant_import.py bfrd-obsidian systems/valiant
"""

import json
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
SYSTEM = "TalesOfTheValiant"
ABILITIES = ["STR", "DEX", "CON", "INT", "WIS", "CHA"]


def plain(value):
    value = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", value)
    value = re.sub(r"\[\[(?:[^\]]*/)?([^\]/]*)\]\]", r"\1", value)
    value = value.replace("$\\quad$", "")
    value = value.replace("’", "'").replace("‘", "'").replace("“", "'").replace("”", "'").replace('"', "'")
    value = value.replace("—", " - ").replace("–", "-").replace("−", "-").replace("‑", "-")
    return value


def flat(value):
    value = plain(value)
    value = re.sub(r"\*+([^*]*)\*+", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


def markdown(lines):
    text = plain("\n".join(lines))
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def entity(kind, name, description, ruleset, values):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
    }


def sections(path, level=1):
    """Splits a Markdown file at its headings of this level: (title, lines)."""
    found = []
    mark = "#" * level + " "
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(mark):
            found.append([line[len(mark):].strip(), []])
        elif found:
            found[-1][1].append(line)
    return found


def table_rows(lines):
    rows = []
    for line in lines:
        if line.startswith("|") and not re.match(r"^\|\s*:?-", line):
            rows.append([c.strip() for c in line.strip()[1:-1].split("|")])
    return rows


def first_int(text, default=0):
    m = re.search(r"-?\d+", text.replace("−", "-"))
    return int(m.group(0)) if m else default


def lineages():
    out = []
    for title, lines in sections(SOURCE / "Lineage and Heritage" / "Lineages.md"):
        name = title.replace(" Lineage Traits", "").strip()
        text = "\n".join(lines)
        speed = re.search(r"walking speed is (\d+) feet", text)
        dark = re.search(r"darkvision to a range of (\d+) feet", text)
        size = re.search(r"\*\*\*Size\.\*\*\* Your size is ([A-Za-z]+(?: or [A-Za-z]+)?)", text)
        out.append(entity("Lineages", name, markdown(lines), "lineageStats", {"Stats": {
            "Size": size.group(1) if size else "Medium",
            "Speed": int(speed.group(1)) if speed else 30,
            "Darkvision": int(dark.group(1)) if dark else 0}}))
    return out


def heritages():
    out = []
    for title, lines in sections(SOURCE / "Lineage and Heritage" / "Heritages.md"):
        name = title.replace(" Heritage", "").strip()
        text = "\n".join(lines)
        langs = re.search(r"\*\*\*Languages\.\*\*\* You know ([^.]*)\.", text)
        out.append(entity("Heritages", name, markdown(lines), "heritageStats", {"Stats": {
            "Languages": flat(langs.group(1)) if langs else ""}}))
    return out


def backgrounds():
    out = []
    for title, lines in sections(SOURCE / "Backgrounds and Talents" / "Backgrounds.md"):
        text = "\n".join(lines)
        skills = re.search(r"\*\*Skill Proficiencies:\*\* ([^\n]*)", text)
        talents = re.search(r"Choose a talent from this list[^:]*: ([^.\n]*)", text)
        out.append(entity("Backgrounds", title, markdown(lines), "backgroundStats", {"Stats": {
            "Skills": flat(skills.group(1)) if skills else "",
            "Talents": flat(talents.group(1)).replace(", or ", ", ") if talents else ""}}))
    return out


def talents():
    out = []
    for kind in ["Magic", "Martial", "Technical"]:
        for title, lines in sections(SOURCE / "Backgrounds and Talents" / (kind + " Talents.md")):
            text = "\n".join(lines)
            pre = re.search(r"^\*Prerequisite: ([^*]*)\*", text, re.M)
            body = [l for l in lines if not l.startswith("*Prerequisite")]
            out.append(entity("Talents", title, markdown(body), "talentStats", {"Stats": {
                "Category": kind,
                "Prerequisite": flat(pre.group(1)) if pre else ""}}))
    return out


SAVE = re.compile(r"\b(STR|DEX|CON|INT|WIS|CHA) save")


def spell(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    head = flat(lines[0])
    m = re.match(r"^(?:(\d+)[a-z]{2}-Circle) (.*?)( Ritual)? \(([A-Za-z]+)\)", head)
    if not m:
        m = re.match(r"^()(.*?) Cantrip()? \(([A-Za-z]+)\)", head)
    circle = int(m.group(1)) if m and m.group(1) else 0
    sources = m.group(2).replace(", and ", ", ").replace(" and ", ", ") if m else ""
    stats = {"Circle": circle, "Sources": sources, "School": m.group(4) if m else "",
             "Ritual": bool(m and m.group(3)) or path.parent.name == "Rituals"}
    body = []
    for line in lines[1:]:
        f = re.match(r"^\*\*([A-Za-z ]+):\*\* (.*)$", line.strip())
        if f and f.group(1) in ("Casting Time", "Range", "Components", "Duration"):
            stats[{"Casting Time": "Casting time"}.get(f.group(1), f.group(1))] = flat(f.group(2))
        elif re.match(r"^#[0-9a-z]", line):
            continue
        else:
            body.append(line)
    text = markdown(body)
    saves = sorted(set(SAVE.findall(text)), key=ABILITIES.index)
    stats["Save"] = saves[0] if len(saves) == 1 else ("Several" if saves else "")
    stats["Attack"] = "spell attack" in text.lower()
    for key in ("Casting time", "Range", "Components", "Duration"):
        stats.setdefault(key, "")
    return entity("Spells", path.stem, "*" + head + "*\n\n" + text, "spellStats", {"Stats": stats})


def spells():
    files = sorted((SOURCE / "Spellcasting" / "Spells").glob("*.md")) + sorted((SOURCE / "Spellcasting" / "Rituals").glob("*.md"))
    return [spell(f) for f in files]


def option_texts():
    texts = {}
    for title, lines in sections(SOURCE / "Equipment and Magic Items" / "Weapons.md", 2):
        texts[title] = flat(" ".join(lines))
    return texts


def weapons():
    options = option_texts()
    out = []
    for file, extra in [("Weapons.md", ""), ("Firearms.md", "Firearm. ")]:
        category = ""
        for row in table_rows((SOURCE / "Equipment and Magic Items" / file).read_text(encoding="utf-8").splitlines()):
            if row[0] == "Weapon" or len(row) < 6:
                continue
            if all(c == "" for c in row[1:]):
                category = flat(row[0]).replace(" Weapons", "")
                continue
            name, cost, damage, weight, opts, props = [flat(c) for c in row[:6]]
            names = [o.strip() for o in opts.split(",") if o.strip() and o.strip() != "-"]
            lines = ["*" + category + " Weapon*", "", extra + "Cost " + cost + ", weight " + (weight.rstrip(".") if weight != "-" else "none") + "."]
            for o in names:
                if o in options:
                    lines += ["", "**" + o + ".** " + options[o]]
            out.append(entity("Weapons", name[0].upper() + name[1:], "\n".join(lines).strip(), "weaponStats", {"Stats": {
                "Category": category, "Damage": damage, "Properties": "" if props == "-" else props,
                "Options": ", ".join(names), "Weight": "" if weight == "-" else weight, "Cost": cost,
                "Equipped": True}}))
    return out


def armor():
    out = []
    category = ""
    for row in table_rows((SOURCE / "Equipment and Magic Items" / "Armor.md").read_text(encoding="utf-8").splitlines()):
        if row[0] == "Armor" or len(row) < 5:
            continue
        if all(c == "" for c in row[1:]):
            category = flat(row[0]).replace(" Armor", "")
            continue
        name, cost, ac, weight, props = [flat(c) for c in row[:5]]
        if category == "Shield":
            stats = {"Category": "Shield", "AC": 2, "Max DEX": 10, "Strength": 0, "Properties": "",
                     "Weight": "6 lb.", "Cost": cost, "Equipped": True}
            desc = "*Shield*\n\nWielding a shield adds 2 to your AC. Cost " + cost + ", weight 6 lb."
        else:
            cap = re.search(r"max (\d+)", ac)
            strength = re.search(r"STR (\d+)", props)
            stats = {"Category": category, "AC": first_int(ac, 10),
                     "Max DEX": int(cap.group(1)) if cap else (10 if "DEX" in ac else 0),
                     "Strength": int(strength.group(1)) if strength else 0,
                     "Properties": "" if props == "-" else props.replace("*", ""),
                     "Weight": weight, "Cost": cost, "Equipped": True}
            desc = "*" + category + " Armor*\n\nAC " + ac + ". Cost " + cost + ", weight " + weight.rstrip(".") + "."
        out.append(entity("Armor", name[0].upper() + name[1:], desc, "armorStats", {"Stats": stats}))
    return out


def gear():
    out = []
    seen = set()
    for file in ["Special Gear.md", "Tools.md"]:
        group = ""
        for row in table_rows((SOURCE / "Equipment and Magic Items" / file).read_text(encoding="utf-8").splitlines()):
            if len(row) < 3 or row[0] in ("Gear", "Tool", "Item"):
                continue
            indented = row[0].startswith("$\\quad$")
            name = flat(row[0])
            if all(c == "" for c in row[1:]):
                group = name
                continue
            if not indented:
                group = ""
            if not re.search(r"\d", row[1]) or name in seen:
                continue
            seen.add(name)
            category = group or ("Tools" if file == "Tools.md" else "Adventuring gear")
            out.append(entity("Gear", name[0].upper() + name[1:], "*" + category + "*\n\nCost " + flat(row[1]) + ", weight " + flat(row[2]).rstrip(".") + ".", "gearStats", {"Stats": {
                "Category": category, "Cost": flat(row[1]), "Weight": "" if flat(row[2]) == "-" else flat(row[2]), "Equipped": True}}))
    return out


def magic_items():
    out = []
    for path in sorted((SOURCE / "Equipment and Magic Items" / "Magic Items").glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        head = flat(lines[0])
        cost = flat(lines[1]) if len(lines) > 1 and lines[1].startswith("*") else ""
        parts = [p.strip() for p in re.sub(r"\(.*?\)", "", head).split(",")]
        body = [l for l in lines[2 if cost else 1:] if not re.match(r"^#[a-z0-9]", l)]
        out.append(entity("Magic items", path.stem, "*" + head + "*" + ("  \n*" + cost + "*" if cost else "") + "\n\n" + markdown(body), "itemStats", {"Stats": {
            "Category": parts[0] if parts else "",
            "Rarity": parts[-1] if len(parts) > 1 else "",
            "Attunement": "attunement" in head.lower(),
            "Cost": cost,
            "Equipped": True}}))
    return out


def yaml_block(text):
    """Reads the small YAML subset of the Fantasy Statblocks blocks."""
    data = {}
    key = None
    for line in text.splitlines():
        top = re.match(r"^([a-z_]+):\s*(.*)$", line)
        item = re.match(r"^\s+- name:\s*(.*)$", line)
        desc = re.match(r"^\s+desc:\s*(.*)$", line)
        if top:
            key = top.group(1)
            value = top.group(2).strip()
            data[key] = [] if value == "" else value
        elif item and isinstance(data.get(key), list):
            data[key].append({"Name": unquote(item.group(1)).rstrip(".").strip(), "Description": ""})
        elif desc and isinstance(data.get(key), list) and data[key]:
            data[key][-1]["Description"] = unquote(desc.group(1))
    return data


def unquote(value):
    value = value.strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value.replace("\\n", "\n")


def mods(value):
    found = re.findall(r"[+\-−]\s*\d+|—|-(?=['\"])", value)
    out = []
    for v in found:
        v = v.replace("−", "-").replace(" ", "")
        out.append(0 if v in ("—", "-") else int(v))
    return (out + [0] * 6)[:6]


def rows(items):
    return [{"Name": flat(i["Name"]), "Description": flat(i["Description"]).replace(" * ", "\n* ")} for i in items]


def creature(path, group):
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```statblock\n(.*?)```", text, re.S)
    if not m:
        return None
    d = yaml_block(m.group(1))
    if "Vehicle" in d.get("layout", ""):
        return None
    lore = flat(text[:m.start()]) if text[:m.start()].strip() else ""
    ac = flat(d.get("ac", "10"))
    armor_note = re.search(r"\((.*)\)", ac)
    kind = flat(d.get("type", "")) + (" (" + flat(d["subtype"]) + ")" if d.get("subtype") else "")
    stats = mods(d.get("stats", ""))
    legendary = rows(d.get("legendary_actions", []))
    if d.get("legendary_description"):
        legendary = [{"Name": "Legendary actions", "Description": flat(d["legendary_description"])}] + legendary
    hp = first_int(flat(d.get("hp", "1")), 1)
    values = {
        "Stat block": {
            "Size": flat(d.get("size", "Medium")),
            "Type": kind,
            "CR": flat(d.get("cr", "0")),
            "Armor Class": first_int(ac, 10),
            "Armor": flat(armor_note.group(1)) if armor_note else "",
            "Speed": flat(d.get("speed", "30 ft.")),
            "Perception": first_int(flat(d.get("perception", "10")), 10),
            "Stealth": first_int(flat(d.get("stealth", "10")), 10),
            "Resistant": flat(d.get("resistant", "")),
            "Immune": flat(d.get("immune", "")),
            "Vulnerable": flat(d.get("vulnerable", "")),
            "Senses": flat(d.get("senses", "")),
            "Languages": flat(d.get("languages", "")),
        },
        "Hit points": {"Current": hp, "Max": hp},
        "Abilities": {a: {"Modifier": stats[i]} for i, a in enumerate(ABILITIES)},
        "Traits": rows(d.get("traits", [])),
        "Actions": rows(d.get("actions", [])),
        "Bonus actions": rows(d.get("bonus_actions", [])),
        "Reactions": rows(d.get("reactions", [])),
        "Legendary actions": legendary,
    }
    head = "*" + flat(d.get("size", "")) + " " + kind + ", CR " + flat(d.get("cr", "")) + "*" + ("  \n*" + group + "*" if group != "Monsters" else "")
    description = head + "\nAC " + ac + ", HP " + str(hp) + ", Speed " + flat(d.get("speed", "")) + (("\n\n" + lore) if lore and len(lore) < 1500 else "")
    return entity("Creature", flat(d.get("name", path.stem)), description, "creatureTable", values)


def creatures():
    out = []
    for group in ["Monsters", "Animals", "NPCs"]:
        for path in sorted((SOURCE / "Monsters" / group).rglob("*.md")):
            c = creature(path, group)
            if c:
                out.append(c)
    return out


def slot_table(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if re.match(r"^\| Level\s*\| 1st", line):
            found = []
            for row in table_rows(lines[i:i + 22])[1:]:
                found.append([0 if c in ("—", "-", "") else int(c) for c in row[1:]] + [0] * (10 - len(row)))
            return [r[:9] for r in found[:20]]
    return None


def slots():
    classes = ["Bard", "Cleric", "Druid", "Paladin", "Ranger", "Sorcerer", "Warlock", "Wizard"]
    tables = {}
    for c in classes:
        tables[c] = slot_table(SOURCE / "Character Classes" / (c + ".md"))
    distinct = []
    names = {}
    for c in classes:
        if tables[c] not in distinct:
            distinct.append(tables[c])
        names[c] = "valiantSlotTable" + str(distinct.index(tables[c]) + 1)
    out = ["valiantNoSlots = [0, 0, 0, 0, 0, 0, 0, 0, 0]", ""]
    for i, t in enumerate(distinct):
        out.append("valiantSlotTable" + str(i + 1) + " = [")
        out.append(",\n".join("    [" + ", ".join(str(v) for v in row) + "]" for row in t))
        out.append("]")
        out.append("")
    out.append("valiantSlotRow (className, level) =")
    out.append("    switch className")
    for c in classes:
        out.append("    case \"" + c + "\" then item (max (0, min (19, level - 1)), " + names[c] + ")")
    out.append("    else valiantNoSlots")
    out.append("")
    return "\n".join(out)


library = {
    "name": "Black Flag Reference Document",
    "description": "Lineages, heritages, backgrounds, talents, spells and rituals, weapons, armor, gear, magic items, monsters, animals and NPCs from the Black Flag Roleplaying Reference Document 1.0 by Kobold Press, the open rules of Tales of the Valiant, licensed under CC BY 4.0. Converted from the Markdown edition at https://github.com/RealDeuce/bfrd-obsidian (CC BY 4.0, Stephen Hurd). Not an official Kobold Press product.",
    "url": "/systems/valiant/valiant.json",
    "gamemaster": "",
    "entities": lineages() + heritages() + backgrounds() + talents() + spells() + weapons() + armor() + gear() + magic_items() + creatures(),
}
(OUT / "valiant.json").write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
(OUT / "slots.frules").write_text(slots(), encoding="utf-8")
counts = {}
for e in library["entities"]:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(counts)
