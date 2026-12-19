"""Builds the Traveller library (equipment and careers) from the Cepheus Engine SRD (OGL 1.0a).

Usage: python3 -I tools/cepheus_import.py <cepheus-srd checkout>/src systems/traveller/cepheus.json
The SRD source is https://github.com/orffen/cepheus-srd (Markdown).
"""

import json
import re
import sys
from pathlib import Path

RAW = Path(sys.argv[1])
OUT = sys.argv[2]
SYSTEM = "Traveller"
URL = "/systems/traveller/cepheus.json"

RANGE_METRES = {"pistol": "50", "shotgun": "50", "assault weapon": "250", "rifle": "500", "rocket": "5000", "thrown": "12"}

text = (RAW / "book1" / "equipment.md").read_text(encoding="utf-8")
creation = (RAW / "book1" / "character-creation.md").read_text(encoding="utf-8")


def unlink(cell):
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell).replace("\\", "").strip()


def tables():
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
                rows.append(dict(zip(header, cells)))
        elif header is not None:
            result.append((heading, header, rows))
            header, rows = None, []
    return result


def descriptions():
    """Bold-named paragraphs, such as **Ablat:** text."""
    return {name.strip(): body.strip() for name, body in re.findall(r"^\*\*([^*]+?):?\*\*:?\s*(.+)$", text, re.M)}


def entity(type_, name, description, implementation):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def range_of(text_):
    for key, metres in RANGE_METRES.items():
        if key in text_.lower():
            return metres
    return ""


def build():
    found = descriptions()
    result = []
    for heading, header, rows in tables():
        if "Weapon" in header and ("Damage" in header or "Dmg" in header) and "Radius" not in header:
            melee = "melee" in heading.lower()
            for row in rows:
                name = row["Weapon"]
                result.append(
                    entity(
                        "Weapons",
                        name,
                        found.get(name, ""),
                        {
                            "weaponStats": {
                                "Stats": {
                                    "Skill": "Melee" if melee else ("Heavy Weapons" if "heavy" in heading.lower() else "Athletics" if "grenade" in heading.lower() else "Gun Combat"),
                                    "TL": row.get("TL", ""),
                                    "Range": "" if melee else (range_of(row.get("Range", "")) or ("12" if "grenade" in heading.lower() else "")),
                                    "Damage": row.get("Damage", row.get("Dmg", "")),
                                    "Magazine": "",
                                    "Traits": ", ".join(f"{key} {row[key]}" for key in ["RoF", "Type", "Recoil", "LL"] if row.get(key) and row.get(key) != "—"),
                                    "Mass": row.get("Wgt", ""),
                                    "Cost": row.get("Cost", ""),
                                }
                            }
                        },
                    )
                )
        elif header[:1] == ["Armor"]:
            for row in rows:
                name = row["Armor"]
                result.append(
                    entity(
                        "Armour",
                        name,
                        found.get(name, ""),
                        {"armourStats": {"Stats": {"Protection": row.get("AR", ""), "TL": row.get("TL", ""), "Rad": "", "Mass": row.get("Wgt", ""), "Cost": row.get("Cost", "")}}},
                    )
                )
        elif "TL" in header and any(h.startswith("Cost") for h in header) and header[0] not in ("Vehicle", "Weapon"):
            cost_key = next(h for h in header if h.startswith("Cost"))
            for row in rows:
                name = row[header[0]]
                extra = ", ".join(f"{h}: {row[h]}" for h in header[1:] if h not in ("TL", cost_key, "Wgt") and row.get(h))
                result.append(
                    entity(
                        "Equipment",
                        name,
                        "\n\n".join(part for part in [f"*{heading}*", extra, found.get(name, "")] if part),
                        {"equipmentStats": {"Stats": {"TL": row.get("TL", ""), "Mass": row.get("Wgt", ""), "Cost": row[cost_key]}}},
                    )
                )
    return result


SHEET_SKILLS = {
    "Aircraft": "Flyer",
    "Battle Dress": "Vacc Suit",
    "Bribery": "Persuade",
    "Carousing": "Carouse",
    "Comms": "Electronics",
    "Computer": "Electronics",
    "Demolitions": "Explosives",
    "Engineering": "Engineer",
    "Gambling": "Gambler",
    "Gravitics": "Engineer",
    "Gunnery": "Gunner",
    "Jack o' Trades": "Jack of all Trades",
    "Liaison": "Diplomat",
    "Liaision": "Diplomat",
    "Linguistics": "Language",
    "Mechanics": "Mechanic",
    "Medicine": "Medic",
    "Melee Combat": "Melee",
    "Perception": "Recon",
    "Piloting": "Pilot",
    "Prospecting": "Profession",
    "Sciences": "Science",
    "Vehicle": "Drive",
    "Watercraft": "Seafarer",
    "Zero-G": "Vacc Suit",
}

CHECKS = {"Qualifications": "Qualification", "Survival": "Survival", "Commission": "Commission", "Advancement": "Advancement", "Re-enlistment": "Reenlistment"}

TABLES = {"Material Benefits": "Material Benefits", "Cash Benefits": "Cash Benefits", "Cost Benefits": "Cash Benefits", "Personal Development": "Personal Development", "Service Skills": "Service Skills", "Specialist": "Specialist", "Adv Education": "Advanced Education"}


def sheet_entry(value):
    """A table entry in the sheet's words: skills by the Traveller sheet's names, characteristics in capitals."""
    value = value.strip()
    gain = re.match(r"^\+1 (Str|Dex|End|Int|Edu|Soc)$", value)
    if gain:
        return "+1 " + gain.group(1).upper()
    return SHEET_SKILLS.get(value, value)


def check(value):
    """'End 8+' as ('END', 8); '6+' as ('', 6); a dash as ('', 0)."""
    found = re.match(r"^(?:(\w+) )?(\d+)\+$", value.strip())
    if not found:
        return "", 0
    return (found.group(1) or "").upper(), int(found.group(2))


def rank(value):
    """'Squadron Leader [Leadership-1]' as ('Squadron Leader', 'Leadership')."""
    found = re.match(r"^(.*?)\s*(?:\[(.+)-1\])?$", value.strip())
    title = found.group(1).strip()
    return ("" if title == "—" else title), (sheet_entry(found.group(2)) if found.group(2) else "")


def careers():
    section_text = creation[creation.index("## Career Tables"):creation.index("## Final Details")]
    result = []
    header = None
    blocks = []
    for line in section_text.split("\n") + [""]:
        if line.strip().startswith("|"):
            cells = [unlink(c) for c in line.strip().strip("|").split("|")]
            if header is None:
                header = cells
                rows = []
            elif not all(set(c) <= set("-: ") for c in cells):
                rows.append(cells)
        elif header is not None:
            blocks.append((header, rows))
            header = None
    for header, rows in blocks:
        if header[0] != "Career":
            continue
        names = header[1:]
        data = [{"checks": {}, "tables": {t: [] for t in TABLES.values()}, "ranks": [], "raw": {}} for _ in names]
        section = None
        for row in rows:
            label = row[0]
            cells = [(row[i + 1] if i + 1 < len(row) else "").strip() for i in range(len(names))]
            if label in CHECKS:
                for info, value in zip(data, cells):
                    info["checks"][CHECKS[label]] = check(value)
                    info["raw"][label] = value
            elif label in TABLES or label == "Ranks and Skills" or label == "Skills and Training":
                section = "Cash Benefits" if label == "Cost Benefits" else label
            elif section and label.strip():
                for info, value in zip(data, cells):
                    info["raw"].setdefault(section, []).append((label, value))
                    if section == "Ranks and Skills":
                        info["ranks"].append(rank(value))
                    elif section in TABLES:
                        info["tables"][TABLES[section]].append("" if value == "—" else value)
        for name, info in zip(names, data):
            lines = [" ".join(f"{label} {info['raw'].get(label, '')}." for label in CHECKS if info["raw"].get(label, "—") != "—")]
            for section_name in ["Ranks and Skills", "Material Benefits", "Cash Benefits", "Personal Development", "Service Skills", "Specialist", "Adv Education"]:
                entries = [(roll, value) for roll, value in info["raw"].get(section_name, []) if value and value != "—"]
                if entries:
                    lines.append(f"**{section_name}**")
                    lines.append("\n".join(f"- {roll}: {value}" for roll, value in entries))
            checks = info["checks"]
            stats = {}
            for key in ["Qualification", "Survival", "Commission", "Advancement"]:
                stats[key] = checks.get(key, ("", 0))[0]
                stats[key + " target"] = checks.get(key, ("", 0))[1]
            stats["Reenlistment target"] = checks.get("Reenlistment", ("", 0))[1]
            tables_ = {}
            for table_name, entries in info["tables"].items():
                if table_name == "Cash Benefits":
                    tables_[table_name] = [int(e) if e.isdigit() else 0 for e in entries]
                else:
                    tables_[table_name] = [sheet_entry(e) for e in entries]
            result.append(
                entity(
                    "Careers",
                    name,
                    "\n\n".join(lines),
                    {
                        "careerStats": {
                            "Checks": stats,
                            "Ranks": {"Rank titles": [t for t, _ in info["ranks"]], "Rank skills": [s for _, s in info["ranks"]]},
                            "Tables": tables_,
                        }
                    },
                )
            )
    return result


library = {
    "name": "Cepheus Engine equipment and careers",
    "description": "Weapons, armour, equipment and the twenty-four careers from the Cepheus Engine System Reference Document, Open Game Content under the Open Game License 1.0a (see LICENSE-cepheus.md). Cepheus Engine and Samardan Press are the trademarks of Jason \"Flynn\" Kemp; this library is not affiliated with Jason \"Flynn\" Kemp or Samardan Press. Converted from https://github.com/orffen/cepheus-srd.",
    "url": URL,
    "gamemaster": "",
    "entities": build() + careers(),
}

json.dump(library, open(OUT, "w"), ensure_ascii=False, indent=1)
print(len(library["entities"]), "entities")
