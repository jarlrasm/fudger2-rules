"""Builds the Ironsworn: Starforged library and sheet oracles from Datasworn.

    python3 -I tools/starforged_import.py <datasworn checkout> systems/starforged

Reads datasworn/starforged/starforged.json (Datasworn commit 0e995ed, data
version 0.0.10) and writes starforged.json (moves, assets, sample foes and
every oracle as a random table) and oracles.frules (the tables the sheet
rolls). The content is CC BY 4.0; see systems/starforged/LICENSE-starforged.md.
"""

import json
import re
import sys

RAW = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Starforged"
URL = "/systems/starforged/starforged.json"

data = json.load(open(f"{RAW}/datasworn/starforged/starforged.json"))

RANKS = {1: "Troublesome", 2: "Dangerous", 3: "Formidable", 4: "Extreme", 5: "Epic"}

ORACLE_NAMES = {}


def short(name):
    return re.sub(r"\s+Oracles$", "", name).strip()


def walk_oracles():
    tables = []

    def visit(node, path):
        names = path + [short(node["name"])]
        for table in (node.get("contents") or {}).values():
            tables.append((names, table))
        for child in (node.get("collections") or {}).values():
            visit(child, names)

    for collection in data["oracles"].values():
        visit(collection, [])
    for names, table in tables:
        parts = []
        for part in names + [table["name"]]:
            if parts and part.startswith(parts[-1] + " "):
                part = part[len(parts[-1]) + 1:]
            if not any(part.lower() in p.lower() for p in parts):
                parts.append(part)
        ORACLE_NAMES[table["_id"]] = ": ".join(parts)
    return tables


TABLES = walk_oracles()
TABLES_BY_ID = {table["_id"]: table for _, table in TABLES}


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\(id:[^)]+\)", r"\1", text or "")
    text = re.sub(r"\{\{table:([^}]+)\}\}", lambda m: table_markdown(m.group(1)), text)
    return text.strip()


def row_text(row):
    parts = [plain(row.get("text") or "")]
    if row.get("text2"):
        parts.append(plain(row["text2"]))
    if row.get("text3"):
        parts.append(plain(row["text3"]))
    return " - ".join(p for p in parts if p)


def table_markdown(table_id):
    table = TABLES_BY_ID.get(table_id)
    if not table:
        return ""
    lines = []
    for row in table.get("rows", []):
        if row.get("min") is None:
            continue
        span = str(row["min"]) if row["min"] == row["max"] else f"{row['min']}-{row['max']}"
        lines.append(f"  * {span}: {row_text(row)}")
    return "\n".join(lines)


def frules_text(text):
    return plain(text).replace('"', "'").replace("\n", " ").replace("#", "")


def entity(type_, name, description, implementation):
    return {
        "type": type_,
        "name": name,
        "description": plain(description),
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def roll_stats(move):
    stats = []
    for condition in (move.get("trigger") or {}).get("conditions") or []:
        for option in condition.get("roll_options") or []:
            name = option.get("stat") or option.get("condition_meter") or ""
            if option.get("using") == "progress_track" or option.get("using") == "special_track":
                name = ""
            if name and name.capitalize() not in stats:
                stats.append(name.capitalize())
    return ", ".join(stats)


ROLL_TYPES = {"action_roll": "Action roll", "progress_roll": "Progress roll", "special_track": "Legacy roll", "no_roll": "No roll"}


def short_category(name):
    return re.sub(r"\s+Moves$", "", name)


def moves():
    result = []
    for category in data["moves"].values():
        for move in category["contents"].values():
            result.append(entity("Moves", move["name"], move.get("text", ""), {
                "sfMoveStats": {"Stats": {
                    "Category": short_category(category["name"]),
                    "Roll": ROLL_TYPES.get(move.get("roll_type"), "No roll"),
                    "Stats": roll_stats(move),
                }}
            }))
    return result


def asset_text(asset):
    parts = []
    if asset.get("requirement"):
        parts.append(plain(asset["requirement"]))
    for ability in asset.get("abilities", []):
        mark = "[x]" if ability.get("enabled") else "[ ]"
        name = f"**{ability['name']}:** " if ability.get("name") else ""
        parts.append(f"- {mark} {name}{plain(ability['text'])}")
    return "\n\n".join(parts)


def asset_meter(asset):
    for control in (asset.get("controls") or {}).values():
        if control.get("field_type") == "condition_meter":
            return control.get("label", "").capitalize(), str(control.get("max", ""))
    return "", ""


def assets():
    result = []
    for category in data["assets"].values():
        for asset in category["contents"].values():
            meter, size = asset_meter(asset)
            result.append(entity("Assets", asset["name"], asset_text(asset), {
                "sfAssetStats": {"Stats": {
                    "Category": asset.get("category", category["name"]),
                    "Meter": meter,
                    "Max": size,
                    "Shared": "Yes" if asset.get("shared") else "No",
                    "Abilities": len(asset.get("abilities", [])),
                    "Marked": sum(1 for ability in asset.get("abilities", []) if ability.get("enabled")),
                }}
            }))
    return result


def npc_description(npc):
    parts = []
    if npc.get("summary"):
        parts.append(f"*{plain(npc['summary'])}*")
    if npc.get("description"):
        parts.append(plain(npc["description"]))
    for variant in (npc.get("variants") or {}).values():
        rank = RANKS.get(variant.get("rank"), "")
        parts.append(f"**{variant['name']}** ({rank} {variant.get('nature', '').lower()}): {plain(variant.get('description', ''))}")
    return "\n\n".join(parts)


def foes():
    result = []
    for category in data["npcs"].values():
        for npc in category["contents"].values():
            result.append(entity("Creature", npc["name"], npc_description(npc), {
                "sfFoe": {
                    "Foe": {"Rank": RANKS.get(npc.get("rank"), "Dangerous"), "Nature": npc.get("nature", "")},
                    "Notes": {
                        "Features": "\n".join(plain(x) for x in npc.get("features", [])),
                        "Drives": "\n".join(plain(x) for x in npc.get("drives", [])),
                        "Tactics": "\n".join(plain(x) for x in npc.get("tactics", [])),
                        "Quest Starter": plain(npc.get("quest_starter", "")),
                    },
                }
            }))
    return result


def table_entry(table, row):
    entry = {"from": row["min"], "to": row["max"], "text": row_text(row)}
    rolls = row.get("oracle_rolls") or []
    own = [r for r in rolls if r.get("oracle") in (None, table["_id"])]
    other = [r for r in rolls if r.get("oracle") not in (None, table["_id"]) and r["oracle"] in ORACLE_NAMES]
    if own:
        entry["again"] = sum(r.get("number_of_rolls") or 1 for r in own)
    elif other:
        entry["table"] = {"name": ORACLE_NAMES[other[0]["oracle"]]}
    return entry


def oracle_tables():
    result = []
    for _, table in TABLES:
        rows = [row for row in table.get("rows", []) if row.get("min") is not None]
        if not rows:
            continue
        result.append({
            "type": "Tables",
            "name": ORACLE_NAMES[table["_id"]],
            "description": plain(table.get("summary") or table.get("description") or ""),
            "images": {},
            "rulesets": [],
            "table": {"dice": table.get("dice") or "1d100", "entries": [table_entry(table, row) for row in rows]},
        })
    return result


SHEET_ORACLES = [
    ("sfAction", "starforged/oracles/core/action"),
    ("sfTheme", "starforged/oracles/core/theme"),
    ("sfDescriptor", "starforged/oracles/core/descriptor"),
    ("sfFocus", "starforged/oracles/core/focus"),
    ("sfPayThePrice", "starforged/oracles/moves/pay_the_price"),
    ("sfGivenName", "starforged/oracles/characters/name/given"),
    ("sfFamilyName", "starforged/oracles/characters/name/family_name"),
    ("sfCallsign", "starforged/oracles/characters/name/callsign"),
    ("sfCharacterRole", "starforged/oracles/characters/role"),
    ("sfCharacterGoal", "starforged/oracles/characters/goal"),
    ("sfStarshipName", "starforged/oracles/starships/starship_name"),
    ("sfSettlementName", "starforged/oracles/settlements/name"),
    ("sfSpacePeril", "starforged/oracles/space/peril"),
    ("sfSpaceOpportunity", "starforged/oracles/space/opportunity"),
    ("sfCombatAction", "starforged/oracles/misc/combat_action"),
    ("sfStoryComplication", "starforged/oracles/misc/story_complication"),
    ("sfStoryClue", "starforged/oracles/misc/story_clue"),
]


def oracle_list(table):
    entries = [""] * 100
    for row in table["rows"]:
        if row.get("min") is None:
            continue
        for roll in range(row["min"], row["max"] + 1):
            entries[roll - 1] = frules_text(row_text(row))
    return entries


def oracles_frules():
    lines = []
    for name, table_id in SHEET_ORACLES:
        entries = oracle_list(TABLES_BY_ID[table_id])
        lines.append(f"{name} = [" + ", ".join(f'"{e}"' for e in entries) + "]")
        lines.append("")
    return "\n".join(lines)


library = {
    "name": "Ironsworn: Starforged",
    "description": "Moves, assets, sample foes and oracle tables from the Ironsworn: Starforged Rulebook and Ironsworn: Starforged Assets by Shawn Tomkin, licensed under the Creative Commons Attribution 4.0 International licence (https://creativecommons.org/licenses/by/4.0/). Converted from the Datasworn project (https://github.com/rsek/datasworn).",
    "url": URL,
    "gamemaster": "",
    "entities": moves() + assets() + foes() + oracle_tables(),
}

with open(f"{OUT}/starforged.json", "w") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")

with open(f"{OUT}/oracles.frules", "w") as f:
    f.write(oracles_frules())
