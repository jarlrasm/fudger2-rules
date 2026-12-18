#!/usr/bin/env python3
"""Build systems/nimble/nimble.json from the compendium packs of the official
Nimble Foundry VTT system (https://github.com/Nimble-Co/FoundryVTT-Nimble,
code MIT, content under the Nimble 3rd Party Creator License v2.0).

Usage: python3 -I tools/nimble_import.py <FoundryVTT-Nimble>/packs [out.json]

The licence lets free online tools and VTTs use published Nimble text, with
the credit line and a notice to buy the official books (see
systems/nimble/LICENSE-nimble.md). Art, logos and Foundry icons are not used.
"""

import glob
import html
import json
import os
import re
import sys

SYSTEM = "Nimble"


def text(markup):
    markup = markup or ""
    markup = re.sub(r"\[\[/r ([^\]]+)\]\]", r"\1", markup)
    markup = re.sub(r"@UUID\[[^\]]*\]\{([^}]*)\}", r"\1", markup)
    markup = re.sub(r"<(br|/p|/li|/h[1-6]|hr)[^>]*>", "\n", markup)
    markup = re.sub(r"<li[^>]*>", "\n- ", markup)
    markup = re.sub(r"<[^>]+>", "", markup)
    markup = html.unescape(markup)
    markup = markup.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace(" ", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in markup.split("\n")]
    out = "\n".join(line for line in lines if line)
    return out.strip()


def entity(kind, name, description, implementation):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def load(packs, pattern):
    return [json.load(open(f, encoding="utf8")) for f in sorted(glob.glob(os.path.join(packs, pattern), recursive=True))]


def field(description, label):
    m = re.search(label + r":\s*([^\n]*)", description)
    return m.group(1).strip() if m else ""


def weapons(packs):
    out = []
    for d in load(packs, "items/core/weapons/*.json"):
        s = d["system"]
        desc = text(s["description"]["public"])
        damage = field(desc, "Damage")
        m = re.match(r"(\d*d\d+)\s*\+?\s*(STR|DEX)?\s*(.*)$", damage, re.I)
        dice = m.group(1) if m else "1d6"
        stat = (m.group(2) or "None").upper() if m else "STR"
        kind = (m.group(3) or "").strip().capitalize() if m else ""
        kind = {"Slashing/piercing": "Slashing or piercing"}.get(kind, kind)
        props = s.get("properties", {})
        selected = props.get("selected", [])
        props_text = field(desc, "Properties")
        rng = re.search(r"Range\s*(\d+)", props_text)
        reach = re.search(r"Reach\s*(\d+)", props_text)
        thrown = re.search(r"Thrown\s*(\d+)", props_text)
        req = re.search(r"Req\.\s*(\d+)\s*STR", props_text)
        stats = {
            "Damage": dice,
            "Stat": stat,
            "Damage Type": kind,
            "Range": int(rng.group(1)) if rng else 0,
            "Reach": int(reach.group(1)) if reach else 1,
            "Thrown": int(thrown.group(1)) if thrown else 0,
            "Two Handed": bool(re.search(r"2[- ]Handed", props_text)),
            "Vicious": "Vicious" in props_text or "vicious" in selected,
            "STR Required": int(req.group(1)) if req else 0,
            "Properties": "" if props_text in ("-", "") else props_text,
            "Cost": field(desc, "Cost"),
        }
        out.append(entity("Weapons", d["name"], desc, {"nimbleWeaponStats": {"Stats": stats}}))
    return out


def armors(packs):
    out = []
    for d in load(packs, "items/core/armors/*.json"):
        s = d["system"]
        desc = text(s["description"]["public"])
        kind = field(desc, "Type") or "Cloth"
        base = re.match(r"(\d+)", field(desc, "Armor"))
        req = re.match(r"(\d+)", field(desc, "Requirement"))
        stats = {"Type": kind, "Armor": int(base.group(1)) if base else 0, "STR Required": int(req.group(1)) if req else 0, "Cost": field(desc, "Cost")}
        out.append(entity("Armor", d["name"], desc, {"nimbleArmorStats": {"Stats": stats}}))
    return out


def gear(packs):
    out = []
    for kind, pattern in (("Gear", "items/core/misc/*.json"), ("Consumable", "items/core/consumables/*.json")):
        for d in load(packs, pattern):
            desc = text(d["system"]["description"]["public"])
            out.append(entity("Gear", d["name"], desc, {"nimbleGearStats": {"Stats": {"Kind": kind, "Cost": field(desc, "Cost")}}}))
    return out


def spells(packs):
    out = []
    for d in load(packs, "spells/**/*.json"):
        s = d["system"]
        desc = text(s["description"]["baseEffect"])
        for extra, label in ((s["description"].get("higherLevelEffect"), "Higher levels"), (s["description"].get("upcastEffect"), "Upcast")):
            if text(extra):
                desc += "\n" + label + ": " + text(extra)
        damage = ""
        m = re.search(r"Damage\s*:\s*(\d*d\d+(?:\s*[+-]\s*(?:\d+|KEY))?)", desc)
        if m and any(e.get("type") == "damage" for e in s["activation"]["effects"]):
            damage = re.sub(r"\s+", "", m.group(1))
        tens = re.match(r"d(44|66)$", damage)
        if tens:
            damage = ""
            desc += "\nRoll the d" + tens.group(1) + " by hand: two d" + tens.group(1)[0] + " read as tens and units."
        props = s.get("properties", {})
        selected = props.get("selected", [])
        rng = re.search(r"Range\s*:\s*(\d+)", desc)
        reach = re.search(r"Reach\s*:\s*(\d+)", desc)
        cost = s["activation"]["cost"]
        stats = {
            "School": s["school"].capitalize(),
            "Tier": s["tier"],
            "Actions": cost.get("quantity", 1) if cost.get("type") == "action" else 0,
            "Range": int(rng.group(1)) if rng else 0,
            "Reach": int(reach.group(1)) if reach else 1,
            "Damage": damage.replace("+KEY", ""),
            "Adds KEY": "+KEY" in damage,
            "Cannot Miss": bool(re.search(r"does not miss|cannot miss|can't miss", desc, re.I)),
            "Ignores Armor": bool(re.search(r"ignoring armor", desc, re.I)),
            "Vicious": "vicious" in selected,
            "Concentration": "concentration" in selected,
            "Utility": "utilitySpell" in selected,
        }
        out.append(entity("Spells", d["name"], desc, {"nimbleSpellStats": {"Stats": stats}}))
    return out


STAT = {"strength": "STR", "dexterity": "DEX", "intelligence": "INT", "will": "WIL"}


def classes(packs):
    out = []
    for d in load(packs, "classes/core/*.json"):
        s = d["system"]
        die = s["hitDieSize"]
        gear_names = [re.sub(r"^Starting (Gear|Item) - ", "", r.get("label", "")) for r in s["rules"] if r.get("type") == "grantItem"]
        stats = {
            "Key Stats": ", ".join(STAT[k] for k in s["keyAbilityScores"]),
            "Hit Die": "d" + str(die),
            "Starting HP": {6: 10, 8: 13, 10: 17, 12: 20}[die],
            "Saves": STAT[s["savingThrows"]["advantage"]] + "+, " + STAT[s["savingThrows"]["disadvantage"]] + "-",
            "Armor": ", ".join(a.capitalize() for a in s.get("armorProficiencies", [])) or "None",
            "Weapons": ", ".join(s.get("weaponProficiencies", [])),
            "Starting Gear": ", ".join(gear_names),
        }
        out.append(entity("Classes", d["name"], text(s["description"]), {"nimbleClassStats": {"Stats": stats}}))
    return out


def origins(packs):
    out = []
    for d in load(packs, "ancestries/**/*.json"):
        s = d["system"]
        out.append(entity("Ancestries", d["name"], text(s["description"]), {"nimbleOriginStats": {"Stats": {"Kind": "Exotic" if s.get("exotic") else "Common"}}}))
    for d in load(packs, "backgrounds/**/*.json"):
        out.append(entity("Backgrounds", d["name"], text(d["system"]["description"]), {"nimbleOriginStats": {"Stats": {"Kind": "Background"}}}))
    return out


def formula_text(formula):
    formula = re.sub(r"\s+", "", formula or "")
    return formula if re.fullmatch(r"\d*d\d+([+-]\d+)?|\d+", formula) else ""


def monsters(packs):
    out = []
    for d in load(packs, "monsters/**/*.json"):
        s = d["system"]
        attrs = s["attributes"]
        hp = (attrs.get("hp") or {}).get("max") or 1
        walk = (attrs.get("movement") or {}).get("walk") or 6
        minion = d.get("type") == "minion" or "minion" in d["name"].lower()
        actions, abilities = [], []
        for it in d["items"]:
            sub = it["system"]
            desc = text(sub.get("description"))
            name = it["name"].rstrip(".").strip()
            damage = [formula_text(e.get("formula")) for e in sub.get("activation", {}).get("effects", []) if e.get("type") == "damage"]
            damage = [x for x in damage if x]
            if damage:
                targets = sub["activation"].get("targets", {})
                rng = targets.get("distance") if targets.get("attackType") == "range" else 0
                m = re.search(r"Range\s*(\d+)", desc)
                if not rng and m:
                    rng = int(m.group(1))
                reach = re.search(r"Reach\s*(\d+)", desc)
                actions.append({
                    "Name": name,
                    "Damage": damage[0],
                    "Range": int(rng or 0),
                    "Reach": int(reach.group(1)) if reach else 1,
                    "Can Crit": not minion and "can't crit" not in desc.lower(),
                    "Effect": desc,
                })
            else:
                abilities.append({"Name": name, "Description": desc})
        saves = {}
        for key, stat in STAT.items():
            mode = s["savingThrows"].get(key, {}).get("defaultRollMode", 0)
            if mode:
                saves[stat] = {"Advantage": mode}
        resist = []
        for label, k in (("Resists", "damageResistances"), ("Vulnerable", "damageVulnerabilities"), ("Immune", "damageImmunities")):
            if attrs.get(k):
                resist.append(label + " " + ", ".join(attrs[k]))
        movement = attrs.get("movement") or {}
        other = ", ".join(f"{k} {v}" for k, v in movement.items() if k != "walk" and v)
        implementation = {
            "nimbleMonster": {
                "Monster": {
                    "Level": str(s["details"]["level"]),
                    "Type": s["details"].get("creatureType") or "",
                    "Size": (attrs.get("sizeCategory") or "medium").capitalize(),
                    "Armor": (attrs.get("armor") or "none").capitalize(),
                    "HP": hp,
                    "Max HP": hp,
                    "Speed": walk,
                    "Minion": minion,
                },
                "Saves": saves,
                "Actions": actions,
                "Abilities": abilities,
                "Notes": {"Resistances": "; ".join(resist + ([other] if other else []))},
            }
        }
        out.append(entity("Creature", d["name"], text(s.get("description")), implementation))
    return out


def main():
    packs = sys.argv[1]
    target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "systems", "nimble", "nimble.json")
    entities = weapons(packs) + armors(packs) + gear(packs) + spells(packs) + classes(packs) + origins(packs) + monsters(packs)
    library = {
        "name": "Nimble",
        "description": "Classes, ancestries, backgrounds, weapons, armor, gear, spells and monsters from Nimble's published text, taken from the official Nimble Foundry VTT system's compendiums under the Nimble 3rd Party Creator License v2.0 (free online tools and VTTs may use published Nimble text). Not affiliated with Nimble Co. Nimble © Nimble Co. Buy the official Core Rules, GM's Guide and Bestiary at nimbleRPG.com.",
        "url": "/systems/nimble/nimble.json",
        "gamemaster": "",
        "entities": entities,
    }
    with open(target, "w", encoding="utf8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(len(entities), "entities")


if __name__ == "__main__":
    main()
