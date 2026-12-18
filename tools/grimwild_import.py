"""Build systems/grimwild/grimwild.json from the Grimwild Foundry VTT system's compendium sources.

Usage: python3 -I tools/grimwild_import.py <clone of github.com/asacolips-projects/grimwild> systems/grimwild/grimwild.json

The packs hold the original Grimwild text (talents, arcana and monster blocks), which
J.D. Maxwell and Oddity Press licensed under CC BY 4.0. Only format and structure change.
Afterwards run tools/library_images.py and tools/creature_tokens.py for pictures and tokens,
and revert what they change in other systems' libraries.
"""
import glob
import html
import json
import os
import re
import sys

import yaml

SOURCE = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Grimwild"
URL = "/systems/grimwild/grimwild.json"
PACKS = os.path.join(SOURCE, "src", "packs")


def markdown(text):
    """Foundry HTML to the plain markdown library descriptions use."""
    text = text or ""
    text = re.sub(r"@UUID\[[^\]]*\]\{([^}]*)\}", r"\1", text)
    text = re.sub(r"</?(em|i)>", "", text)
    text = re.sub(r"<(strong|b)>\s*", "**", text)
    text = re.sub(r"\s*</(strong|b)>", "**", text)
    text = text.replace("****", "")
    text = re.sub(r"<li[^>]*>", "\n- ", text)
    text = re.sub(r"</p>|<br\s*/?>|</ul>|</ol>", "\n\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace(" ", " ")
    text = re.sub(r"sus- pense", "suspense", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def load(pattern):
    items = []
    for path in sorted(glob.glob(os.path.join(PACKS, pattern))):
        if os.path.basename(path).startswith("_"):
            continue
        with open(path, encoding="utf-8") as handle:
            items.append(yaml.safe_load(handle))
    return items


def entity(type_, name, description, implementation):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def tracker_text(trackers):
    parts = []
    for tracker in trackers or []:
        label = (tracker.get("label") or "").strip()
        if tracker["type"] == "pool":
            dice = tracker["pool"].get("diceNum") or 0
            parts.append(f"{dice}d {label}".strip() if dice else f"{label} pool")
        else:
            most = tracker["points"].get("max") or 1
            parts.append(f"{label} {most}" if most > 1 else label)
    return ", ".join(p for p in parts if p)


FOLDERS = {}


def folder_path(item):
    """The path named by the talent's compendium folder, for talents without one of their own."""
    if not FOLDERS:
        for path in glob.glob(os.path.join(PACKS, "talents", "*", "_Folder.yml")):
            with open(path, encoding="utf-8") as handle:
                folder = yaml.safe_load(handle)
            FOLDERS[folder["_id"]] = folder["name"]
    return FOLDERS.get(item.get("folder"), "any")


def talents():
    result = []
    for item in load("talents/*/*.yml"):
        if item.get("type") != "talent":
            continue
        system = item["system"]
        stats = {"Path": (system.get("path") or folder_path(item)).capitalize(), "Core": bool(system.get("core")), "Trackers": tracker_text(system.get("trackers"))}
        result.append(entity("Talents", item["name"].strip(), markdown(system.get("description")), {"talentStats": {"Stats": stats}}))
    return sorted(result, key=lambda e: (e["rulesets"][0]["implementation"]["talentStats"]["Stats"]["Path"], not e["rulesets"][0]["implementation"]["talentStats"]["Stats"]["Core"], e["name"]))


def arcana():
    result = []
    for item in load("arcana/*/*.yml"):
        if item.get("type") != "arcana":
            continue
        system = item["system"]
        pools = [t["pool"].get("diceNum") or 0 for t in system.get("trackers") or [] if t["type"] == "pool"]
        stats = {
            "Tier": (system.get("tier") or "minor").capitalize(),
            "Touchstones": (system.get("touchstones") or "").replace("—", ", "),
            "Limitations": markdown(system.get("limitations")),
            "Pool": pools[0] if pools else 0,
        }
        result.append(entity("Arcana", item["name"].strip(), markdown(system.get("description")), {"arcanaStats": {"Stats": stats}}))
    return sorted(result, key=lambda e: (["Minor", "Major", "Mythic"].index(e["rulesets"][0]["implementation"]["arcanaStats"]["Stats"]["Tier"]), e["name"]))


ROLES = ["Blaster", "Brute", "Lurker", "Marauder", "Marksman", "Overseer", "Predator", "Protector", "Skirmisher", "Swarmer", "Tactician", "Trickster"]


def table_text(tables):
    lines = []
    for table in tables or []:
        rows = [cell for row in table.get("table") or [] for cell in row if cell]
        if not rows:
            continue
        lines.append(f"{table.get('name', '').strip()} (d{len(rows)})")
        lines.extend(f"{i + 1}. {markdown(cell)}" for i, cell in enumerate(rows))
        lines.append("")
    return "\n".join(lines).strip()


def monsters():
    result = []
    for item in load("monsters/*.yml"):
        if item.get("type") != "monster":
            continue
        system = item["system"]
        role = (system.get("role") or "brute").capitalize()
        sensories = system.get("sensories") or {}
        nature = {
            "Traits": ", ".join(system.get("traits") or []),
            "Moves": ", ".join(system.get("moves") or []),
            "Desires": "\n".join(d.get("value", "").strip() for d in system.get("desires") or [] if d.get("value")),
            "Sensories": "\n".join(f"{k.capitalize()}: {sensories[k]}" for k in ("sights", "sounds", "smells") if sensories.get(k)),
            "Palette": ", ".join(c.get("name", "").lower() for c in sensories.get("colors") or [] if c.get("name")),
            "Tables": table_text(system.get("tables")),
        }
        challenge = {"Role": role if role in ROLES else "Brute", "Tier": "Tough"}
        result.append(entity("Creature", item["name"].strip(), markdown(system.get("biography")), {"gwMonster": {"Challenge": challenge, "Nature": nature}}))
    return sorted(result, key=lambda e: e["name"])


library = {
    "name": "Grimwild",
    "description": "Talents of the fourteen paths, minor, major and mythic arcana, and the monster blocks from Grimwild by J.D. Maxwell and Oddity Press, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Converted from the compendium sources of the Grimwild Foundry VTT system (https://github.com/asacolips-projects/grimwild); only format and structure were changed. Monster blocks have no tier or pool in the book: set them for your scene.",
    "url": URL,
    "gamemaster": "",
    "entities": talents() + arcana() + monsters(),
}

with open(OUT, "w", encoding="utf-8") as handle:
    json.dump(library, handle, ensure_ascii=False, indent=1)
print(len(library["entities"]), "entities")
