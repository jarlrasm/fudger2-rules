"""Builds the Cairn 2nd edition library from the game's open text.

Yochai Gal publishes the text of Cairn under the Creative Commons
Attribution-ShareAlike 4.0 International license, as Markdown at
https://github.com/yochaigal/cairn. This reads the second edition's
marketplace, backgrounds, spellbooks, reliquary and bestiary and writes items,
backgrounds (with their starting gear as items), spellbooks, relics and
monsters.

    python3 -I tools/cairn_import.py <checkout>/second-edition systems/cairn/cairn.json
"""

import json
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1])
OUT = sys.argv[2]
SYSTEM = "Cairn"
COMMIT = "4180f390d62c3f1d0faab17762381f3b5dba3261"


def text(path):
    return (SOURCE / path).read_text(encoding="utf-8")


def clean(value):
    value = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\*\*([^*]*)\*\*", r"\1", value)
    value = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


def entity(kind, name, description, ruleset, stats):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: stats}}],
    }


def table_rows(markdown):
    for line in markdown.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*:?-", line):
            yield [cell.strip() for cell in line.strip().strip("|").split("|")]


def sections(markdown, level):
    current = None
    for line in markdown.splitlines():
        if line.startswith("#" * level + " ") and not line.startswith("#" * (level + 1)):
            if current:
                yield current
            current = (line[level + 1:].strip(), [])
        elif current:
            current[1].append(line)
    if current:
        yield current


ITEM_KINDS = {"Armor": "Armor", "Weapons": "Weapon", "Transport": "Transport", "Upkeep & Recovery": "Service",
              "Hirelings (per day)": "Hireling", "Gear": "Gear"}


def items():
    found = []
    for title, lines in sections(text("players-guide/marketplace.md"), 2):
        kind = ITEM_KINDS.get(title)
        if not kind:
            continue
        for row in table_rows("\n".join(lines)):
            if len(row) < 2 or row[0].startswith("**"):
                continue
            label, cost = clean(row[0]), clean(row[1])
            notes = re.search(r"\(([^)]*)\)", label)
            name = re.sub(r"\s*\([^)]*\)", "", label).strip()
            details = notes.group(1) if notes else ""
            stats = {"Kind": kind, "Cost": cost}
            damage = re.search(r"(d\d+) damage", details)
            if damage:
                stats["Damage"] = damage.group(1)
            armor = re.search(r"(\+?\d) Armor", details)
            if armor:
                stats["Armor"] = armor.group(1)
            uses = re.search(r"(\d+) uses", details)
            if uses:
                stats["Uses"] = uses.group(1)
            if "bulky" in details or "bulky" in label:
                stats["Bulky"] = True
            if "petty" in details or "petty" in label:
                stats["Petty"] = True
            if kind == "Weapon":
                for weapon in [w.strip() for w in name.split(",") if w.strip() and w.strip() != "etc."]:
                    found.append(entity("Items", weapon, label, "cairnItem", {"Stats": dict(stats)}))
            else:
                found.append(entity("Items", name, label if details else "", "cairnItem", {"Stats": stats}))
    return found


def spellbooks():
    found = []
    for row in table_rows(text("wardens-guide/spellbooks.md")):
        if len(row) < 3 or not re.match(r"^\*\*\d+\*\*$", row[0]):
            continue
        name = clean(row[1])
        body = row[2]
        quirk = re.search(r"_([^_]+)_\s*\.?\s*$", body)
        effect = clean(body[:quirk.start()] if quirk else body)
        found.append(entity("Spellbooks", name, effect, "cairnSpell", {"Stats": {"Book quirk": clean(quirk.group(1)) if quirk else ""}}))
    return found


def relics():
    found = []
    for title, lines in sections(text("wardens-guide/reliquary.md"), 2):
        parts = [p.strip() for p in title.split(",")]
        name = clean(parts[0])
        extra = [clean(p) for p in parts[1:]]
        die = re.search(r"\s*\((d\d+)\)$", name)
        if die:
            name = name[:die.start()]
            extra.insert(0, die.group(1) + " damage")
        charges = ", ".join(e for e in extra if "charge" in e or "use" in e)
        others = [e for e in extra if e not in charges.split(", ")]
        bullets = [clean(re.sub(r"^\s*-\s*", "", l)) for l in lines if l.strip().startswith("-")]
        recharge = [b[len("Recharge:"):].strip() for b in bullets if b.startswith("Recharge:")]
        body = [b for b in bullets if not b.startswith("Recharge:")]
        petty = "petty" in others
        others = [o for o in others if o != "petty"]
        if others:
            body.insert(0, ", ".join(others) + ".")
        stats = {"Charges": charges, "Recharge": " ".join(recharge)}
        if petty:
            stats["Petty"] = True
        found.append(entity("Relics", name, "\n\n".join(body), "cairnRelic", {"Stats": stats}))
    return found


STAT_LINE = re.compile(r"^(\d+) HP(?:, (\d+) Armor)?, (\d+) STR, (\d+) DEX, (\d+) WIL(?:, (.*))?$")


def monsters():
    markdown = text("wardens-guide/bestiary.md")
    groups = {}
    for row in table_rows(markdown):
        if len(row) >= 3 and re.match(r"^\*\*\d+\*\*$", row[0]):
            for monster in row[2].split(","):
                groups.setdefault(monster.strip(), clean(row[1]))
    found = []
    for name, lines in sections(markdown, 2):
        stat = next((STAT_LINE.match(l.strip()) for l in lines if STAT_LINE.match(l.strip())), None)
        if not stat:
            continue
        hp, armor, strength, dex, wil, attacks = stat.groups()
        attacks = clean(attacks or "")
        die = re.search(r"\((?:[^()]*?)(d\d+)", attacks)
        bullets = [clean(re.sub(r"^\s*-\s*", "", l)) for l in lines if l.strip().startswith("-")]
        found.append(entity("Creature", clean(name), " ".join(bullets[:1]), "creatureTable", {
            "Stats": {"HP": int(hp), "Armor": int(armor or 0), "Group": groups.get(clean(name), ""), "STR": int(strength), "DEX": int(dex), "WIL": int(wil)},
            "Attack": {"Attacks": attacks, "Damage": die.group(1) if die else "d4"},
            "Notes": {"Traits": "\n".join("- " + b for b in bullets)},
        }))
    return found


def gear_line(line):
    label = clean(line)
    notes = re.search(r"\(([^)]*)\)?", label)
    name = label[:notes.start()].strip() if notes else label
    details = notes.group(1) if notes else ""
    return name, details, label


def gear_stats(details, label):
    stats = {}
    damage = re.search(r"(?<![\dd])(d\d+)", details)
    if damage and "STR" not in details:
        stats["Damage"] = damage.group(1)
        stats["Kind"] = "Weapon"
    armor = re.search(r"(\+?\d) Armor", details)
    if armor:
        stats["Armor"] = armor.group(1)
        stats["Kind"] = "Armor"
    stats.setdefault("Kind", "Gear")
    uses = re.search(r"(\d+) uses?", details)
    if uses:
        stats["Uses"] = uses.group(1)
    if "bulky" in details and "when pulled" not in details:
        stats["Bulky"] = True
    if "petty" in details:
        stats["Petty"] = True
    return stats


def table_results(lines):
    results = []
    for row in table_rows("\n".join(lines)):
        if len(row) < 2 or not re.match(r"^(\*\*)?\d+(\*\*)?$", row[0]):
            continue
        cells = [clean(c) for c in row[1:] if clean(c)]
        results.append(cells[0] + (": " + " ".join(cells[1:]) if len(cells) > 1 else ""))
    return results


def background_names():
    names = {}
    for row in table_rows(text("players-guide/character-creation.md")):
        for cell in row:
            link = re.match(r"\[([^\]]+)\]\(/second-edition/backgrounds/([a-z-]+)/?\)", cell)
            if link:
                names[link.group(2)] = link.group(1)
    return names


def backgrounds(market):
    known = {}
    for item in market:
        if item["rulesets"][0]["implementation"]["cairnItem"]["Stats"]["Kind"] != "Hireling":
            known[item["name"].lower()] = item["name"]
    spellbook_names = {book["name"].lower(): book["name"] for book in spellbooks()}
    found = []
    gear = {}
    for slug, name in sorted(background_names().items(), key=lambda pair: pair[1]):
        markdown = text("backgrounds/" + slug + ".md")
        intro = next((clean(l.lstrip("> ")) for l in markdown.splitlines() if l.startswith(">")), "")
        parts = dict((title, lines) for title, lines in sections(markdown, 2))
        names = clean(" ".join(parts.get("Names", [])))
        bullets = []
        for line in parts.get("Starting Gear", []):
            if line.startswith("- "):
                bullets.append(line[2:].strip())
            elif line.strip() and bullets:
                bullets[-1] += " " + line.strip()
        items, books, armor, listed = [], [], 0, []
        for bullet in bullets:
            label = clean(bullet)
            if re.search(r"gold pieces", label, re.I):
                continue
            listed.append(label)
            item_name, details, _ = gear_line(bullet)
            if item_name.lower() == "spellbook":
                book = details.split(":")[0].strip().lower()
                if book in spellbook_names:
                    books.append(spellbook_names[book])
                continue
            stats = gear_stats(details, label)
            if "Armor" in stats:
                armor += int(stats["Armor"].lstrip("+"))
            match = known.get(item_name.lower()) or known.get(item_name.lower().rstrip("s")) or known.get(item_name.lower() + "s")
            if match:
                items.append(match)
                continue
            if item_name.lower() not in gear:
                stats["Background"] = name
                gear[item_name.lower()] = entity("Items", item_name, label, "cairnItem", {"Stats": stats})
            items.append(gear[item_name.lower()]["name"])
        tables = [(title, lines) for title, lines in sections(markdown, 2) if title not in ("Names", "Starting Gear")]
        question = lambda i: re.sub(r"\s*Roll 1d6:?\s*$", "", clean(tables[i][0])) if i < len(tables) else ""
        results = lambda i: table_results(tables[i][1]) if i < len(tables) else []
        found.append(entity("Backgrounds", name, intro, "cairnBackground", {"Background": {
            "Summary": intro,
            "Names": names,
            "Starting gear": ", ".join(listed),
            "Starting items": items,
            "Starting spellbooks": books,
            "Armor": min(3, armor),
            "First question": question(0),
            "First table": results(0),
            "Second question": question(1),
            "Second table": results(1),
        }}))
    return found, list(gear.values())


market = items()
background_list, background_gear = backgrounds(market)

library = {
    "name": "Cairn",
    "description": "Items, backgrounds, spellbooks, relics and the bestiary of Cairn 2nd edition by Yochai Gal, licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Converted from https://github.com/yochaigal/cairn (commit " + COMMIT[:7] + ") and shared under the same licence.",
    "url": "/systems/cairn/cairn.json",
    "gamemaster": "",
    "entities": market + background_gear + spellbooks() + relics() + monsters() + background_list,
}

Path(OUT).write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
counts = {}
for e in library["entities"]:
    counts[e["type"]] = counts.get(e["type"], 0) + 1
print(counts)
