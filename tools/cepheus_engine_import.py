"""Builds the Cepheus Engine library (weapons, armour, equipment and careers) from the Cepheus Engine SRD (OGL 1.0a).

Usage: python3 -I tools/cepheus_engine_import.py <cepheus-srd checkout>/src systems/cepheus/cepheus.json
The SRD source is https://github.com/orffen/cepheus-srd (Markdown).
"""

import json
import re
import sys
from pathlib import Path

RAW = Path(sys.argv[1])
OUT = sys.argv[2]
SYSTEM = "Cepheus Engine"
URL = "/systems/cepheus/cepheus.json"

equipment = (RAW / "book1" / "equipment.md").read_text(encoding="utf-8")
creation = (RAW / "book1" / "character-creation.md").read_text(encoding="utf-8")

CATEGORIES = {
    "close quarters": "Close Quarters",
    "extended reach": "Extended Reach",
    "thrown": "Thrown",
    "pistol": "Pistol",
    "rifle": "Rifle",
    "shotgun": "Shotgun",
    "assault weapon": "Assault Weapon",
    "rocket": "Rocket",
}

MELEE_SKILL = {"B": "Bludgeoning Weapons", "P": "Piercing Weapons", "S": "Slashing Weapons", "P/S": "Slashing Weapons"}


def unlink(cell):
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell).replace("\\", "").strip()


def tables(text):
    """Each Markdown table with the heading it is under."""
    heading, rows, header, result = "", [], None, []
    for line in text.split("\n") + [""]:
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        if line.strip().startswith("|"):
            cells = [unlink(c) for c in line.strip().strip("|").split("|")]
            if header is None:
                header = cells
            elif not all(set(c) <= set("-: ") for c in cells):
                rows.append(cells)
        elif header is not None:
            result.append((heading, header, rows))
            header, rows = None, []
    return result


def descriptions():
    """Bold-named paragraphs, such as **Ablat (TL 9):** text."""
    found = {}
    for name, body in re.findall(r"^\*\*([^*]+?):?\*\*:?\s*(.+)$", equipment, re.M):
        found[re.sub(r"\s*\(TL\s*\d+\)", "", name).strip()] = unlink(body.strip())
    return found


def entity(type_, name, description, implementation):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def category_of(range_text):
    found = [CATEGORIES[key] for key in CATEGORIES if key in range_text.lower()]
    return found


def number(text):
    match = re.search(r"-?\d+", text or "")
    return int(match.group(0)) if match else 0


def mass(text):
    return text + "kg" if re.fullmatch(r"[0-9.]+", text or "") else text


def ranged_skill(name, category):
    lower = name.lower()
    if lower in ("bow", "crossbow"):
        return "Archery"
    if "laser" in lower:
        return "Energy Pistol" if "pistol" in lower else "Energy Rifle"
    if category == "Shotgun" and "shotgun" in lower:
        return "Shotgun"
    if category == "Pistol":
        return "Slug Pistol"
    return "Slug Rifle"


def weapon(name, skill, category, thrown, row, found, damage_key, heading):
    cost = row.get("Cost", row.get("Cost per Case", ""))
    if cost and not cost.startswith("Cr") and cost not in ("—",):
        cost = "Cr" + cost + (" per case of 6" if "Cost per Case" in row else "")
    return entity(
        "Weapons",
        name,
        found.get(name, ""),
        {
            "cepWeaponStats": {
                "Stats": {
                    "Skill": skill,
                    "Category": category,
                    "Thrown": thrown,
                    "Damage": row.get(damage_key, ""),
                    "Type": row.get("Type", "E" if "laser" in name.lower() else ("" if heading == "grenades" or "grenade" in name.lower() else "P")),
                    "RoF": row.get("RoF", ""),
                    "Recoil": row.get("Recoil", ""),
                    "TL": number(row.get("TL", "")),
                    "LL": number(row.get("LL", "")),
                    "Mass": mass(row.get("Wgt", "")),
                    "Cost": cost,
                }
            }
        },
    )


def gear():
    found = descriptions()
    result = []
    for heading, header, rows in tables(equipment):
        lower_heading = heading.lower()
        records = [dict(zip(header, row)) for row in rows]
        if header[0] == "Weapon" and "Radius" not in header and ("Damage" in header or "Dmg" in header):
            damage_key = "Damage" if "Damage" in header else "Dmg"
            for row in records:
                name = row["Weapon"]
                if name == "Unarmed Strike":
                    continue
                if "melee" in lower_heading:
                    found_categories = category_of(row.get("Range", ""))
                    melee = [c for c in found_categories if c in ("Close Quarters", "Extended Reach")]
                    result.append(weapon(name, MELEE_SKILL.get(row.get("Type", ""), "Piercing Weapons"), melee[0] if melee else "Close Quarters", "Thrown" in found_categories, row, found, damage_key, lower_heading))
                elif "grenade" in lower_heading:
                    result.append(weapon(name, "Athletics", "Thrown", True, row, found, damage_key, "grenades"))
                elif "heavy" in lower_heading:
                    categories = category_of(row.get("Range", ""))
                    result.append(weapon(name, "Heavy Weapons", categories[0] if categories else "Rifle", False, row, found, damage_key, lower_heading))
                else:
                    categories = category_of(row.get("Range", ""))
                    category = categories[0] if categories else "Rifle"
                    result.append(weapon(name, ranged_skill(name, category), category, False, row, found, damage_key, lower_heading))
        elif header[0] == "Armor":
            for row in records:
                name = row["Armor"]
                ar = row.get("AR", "").replace("*", "")
                parts = ar.split("/")
                skill = row.get("Skill Required", "")
                result.append(
                    entity(
                        "Armour",
                        name,
                        found.get(name, ""),
                        {
                            "cepArmourStats": {
                                "Stats": {
                                    "AR": number(parts[0]),
                                    "AR vs lasers": number(parts[-1]),
                                    "Skill": "" if skill == "—" else skill,
                                    "TL": number(row.get("TL", "")),
                                    "Mass": row.get("Wgt", ""),
                                    "Cost": row.get("Cost", ""),
                                }
                            }
                        },
                    )
                )
        elif header[0] == "Weapon" and "Radius" in header:
            for row in records:
                name = row["Weapon"]
                result.append(
                    entity(
                        "Equipment",
                        name,
                        "\n\n".join(part for part in ["*Explosives*", f"Damage {row['Damage']}, radius {row['Radius']}. The Effect of the Demolitions check multiplies the damage (at least x1).", found.get(name, "")] if part),
                        {"cepEquipmentStats": {"Stats": {"Kind": "Explosives", "TL": number(row.get("TL", "")), "Mass": "", "Cost": "Cr" + row.get("Cost (Cr)", "")}}},
                    )
                )
        elif "TL" in header and any(h.startswith("Cost") for h in header) and header[0] not in ("Vehicle", "Weapon", "Software"):
            cost_key = next(h for h in header if h.startswith("Cost"))
            for row in records:
                name = row[header[0]]
                extra = ", ".join(f"{h}: {row[h]}" for h in header[1:] if h not in ("TL", cost_key, "Wgt") and row.get(h))
                result.append(
                    entity(
                        "Equipment",
                        name,
                        "\n\n".join(part for part in [f"*{heading}*", extra, found.get(name, "")] if part),
                        {"cepEquipmentStats": {"Stats": {"Kind": heading, "TL": number(row.get("TL", "")), "Mass": row.get("Wgt", ""), "Cost": row[cost_key]}}},
                    )
                )
    return result


CHECKS = {"Qualifications": "Qualification", "Survival": "Survival", "Commission": "Commission", "Advancement": "Advancement", "Re-enlistment": "Reenlistment"}

SECTIONS = ["Ranks and Skills", "Material Benefits", "Cash Benefits", "Personal Development", "Service Skills", "Specialist", "Adv Education"]


def careers():
    start = creation.index("## Career Tables")
    end = creation.index("## Final Details")
    result = []
    for _, header, rows in tables(creation[start:end]):
        if header[0] != "Career":
            continue
        names = header[1:]
        data = [{"checks": {}, "sections": {s: [] for s in SECTIONS}} for _ in names]
        section = None
        for row in rows:
            label = row[0]
            if label in CHECKS:
                for i in range(len(names)):
                    value = row[i + 1] if i + 1 < len(row) else ""
                    data[i]["checks"][CHECKS[label]] = "" if value == "—" else value
            elif label in SECTIONS:
                section = label
            elif section and label.strip():
                for i in range(len(names)):
                    value = row[i + 1] if i + 1 < len(row) else ""
                    data[i]["sections"][section].append((label, value))
        for name, info in zip(names, data):
            lines = []
            for section_name in SECTIONS:
                entries = [(roll, value) for roll, value in info["sections"][section_name] if value and value != "—"]
                if entries:
                    lines.append(f"**{section_name}**")
                    lines.append("\n".join(f"- {roll}: {value}" for roll, value in entries))
            service = ", ".join(value for _, value in info["sections"]["Service Skills"] if value)
            result.append(
                entity(
                    "Careers",
                    name,
                    "\n\n".join(lines),
                    {
                        "cepCareerStats": {
                            "Stats": {
                                "Qualification": info["checks"].get("Qualification", ""),
                                "Survival": info["checks"].get("Survival", ""),
                                "Commission": info["checks"].get("Commission", ""),
                                "Advancement": info["checks"].get("Advancement", ""),
                                "Reenlistment": info["checks"].get("Reenlistment", ""),
                                "Service Skills": service,
                            }
                        }
                    },
                )
            )
    return result


library = {
    "name": "Cepheus Engine SRD",
    "description": "Weapons, armour, equipment and the twenty-four careers from the Cepheus Engine System Reference Document, Open Game Content under the Open Game License 1.0a (see LICENSE-cepheus.md). Cepheus Engine and Samardan Press are the trademarks of Jason \"Flynn\" Kemp; this library is not affiliated with Jason \"Flynn\" Kemp or Samardan Press. Converted from https://github.com/orffen/cepheus-srd.",
    "url": URL,
    "gamemaster": "",
    "entities": gear() + careers(),
}

json.dump(library, open(OUT, "w"), ensure_ascii=False, indent=1)
print(len(library["entities"]), "entities")
