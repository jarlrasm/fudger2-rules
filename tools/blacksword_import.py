#!/usr/bin/env python3
"""Build systems/blacksword/blacksword.json from the Black Sword Hack:
Ultimate Chaos Edition SRD 1.0.2 (https://blackswordhack.github.io, CC BY 4.0).

Usage: python3 -I tools/blacksword_import.py <srd-dir> [out.json]

<srd-dir> holds the SRD's HTML pages as downloaded (3character.html,
4equipment.html, 5experience.html, 6darkpact.html, 7bestiary.html).
"""

import html
import json
import re
import sys

SYSTEM = "Black Sword Hack"


def page_text(path):
    text = open(path, encoding="utf8").read()
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", text, flags=re.S)
    text = re.sub(r"<(br|p|li|h[1-6]|tr|div|dd|dt)[^>]*>", "\n", text)
    text = re.sub(r"<t[dh][^>]*>", " | ", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-").replace("…", "...").replace(" ", " ")
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.split("\n")]
    return [line for line in lines if line]


def section(lines, start, end):
    """Lines after the heading that starts with `start`, up to the one that starts with `end`."""
    out = []
    inside = False
    for line in lines:
        if line.startswith(start):
            inside = True
            continue
        if inside and end and line.startswith(end):
            break
        if inside:
            out.append(line)
    return out


def entity(kind, name, description, ruleset, stats, extra=None):
    implementation = {ruleset: {"Stats": stats}} if stats is not None else {ruleset: extra}
    if stats is not None and extra:
        implementation[ruleset].update(extra)
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def tidy(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace(" ,", ",").replace("axlso", "also").replace("of of", "of")
    return text


def backgrounds(lines):
    out = []
    body = section(lines, "3.2.4. Backgrounds", "3.3. ")
    origin = None
    for line in body:
        if line in ("Barbarian", "Civilised", "Decadent"):
            origin = line
            continue
        if origin is None:
            continue
        m = re.match(r"^([A-Z][A-Za-z' \-]+?)( \(unique\))?: (.*)$", line)
        if not m:
            continue
        name, unique, text = m.group(1).strip(), bool(m.group(2)), m.group(3)
        attr = re.search(r"\+ ?1 (STR|DEX|CON|INT|WIS|CHA)\.?\s*$", text)
        attribute = attr.group(1) if attr else "STR"
        out.append(entity("Backgrounds", name, tidy(text + (" Unique." if unique else "")), "blackswordBackground",
                          {"Origin": origin, "Attribute": attribute, "Unique": unique}))
    return out


def gifts(lines):
    out = []
    for heading, power in (("5.2.1.", "Balance"), ("5.2.2.", "Chaos"), ("5.2.3.", "Law")):
        nxt = {"5.2.1.": "5.2.2.", "5.2.2.": "5.2.3.", "5.2.3.": "Legal Notice"}[heading]
        for line in section(lines, heading, nxt):
            m = re.match(r"^([A-Z][A-Za-z' \-]+?): (.*)$", line)
            if m:
                out.append(entity("Gifts", m.group(1).strip().capitalize() if False else m.group(1).strip(), tidy(m.group(2)), "blackswordGift", {"Power": power}))
    return out


def on_one(text):
    m = re.search(r"((?:On a|A) (?:roll|result|casting roll|spellcasting roll)? ?(?:of )?1[^.]*\.)", text)
    if not m:
        m = re.search(r"(On a 1[^.]*\.)", text)
    return tidy(m.group(1)) if m else ""


def demons(lines):
    out = []
    body = section(lines, "6.1.6. Demon Types", "6.1.7.")
    i = 0
    while i + 1 < len(body):
        name, text = body[i], body[i + 1]
        out.append(entity("Pacts", name.strip() + " demon", tidy(text), "blackswordPact", {"Kind": "Demon", "On a 1": on_one(text)}))
        i += 2
    return out


def spirits(lines):
    out = []
    body = section(lines, "6.2.2. Spirit Types", "6.2.3.")
    i = 0
    while i + 1 < len(body):
        name = body[i].rstrip(" :").strip()
        text = body[i + 1]
        out.append(entity("Pacts", name[0].upper() + name[1:], tidy(text), "blackswordPact", {"Kind": "Spirit", "On a 1": on_one(text)}))
        i += 2
    return out


def faerie(lines):
    out = []
    body = section(lines, "6.4. Faerie Ties", "6.5. ")
    body = body[1:]
    i = 0
    while i + 1 < len(body):
        out.append(entity("Pacts", body[i].strip(), tidy(body[i + 1]), "blackswordPact", {"Kind": "Faerie tie", "On a 1": ""}))
        i += 2
    return out


def spells(lines):
    out = []
    for line in section(lines, "6.3.5. Spell List", "6.3.6."):
        m = re.match(r"^(\d+(?:-\d+)?)\. ([^:]+): (.*)$", line)
        if m:
            roll = m.group(1)
            low = roll.split("-")[0].zfill(3)
            out.append(entity("Spells", m.group(2).strip(), tidy(m.group(3)), "blackswordSpell", {"Roll": low + " (" + roll + ")"}))
    return out


def marvels(lines):
    out = []
    for line in section(lines, "6.5.5. Twisted Science Marvels", "6.5.6."):
        m = re.match(r"^([A-Za-z' \-]+?) \[(\d+)\]( \[Single-use\])?: (.*)$", line)
        if m:
            single = bool(m.group(3))
            out.append(entity("Marvels", m.group(1).strip(), tidy(m.group(4)), "blackswordMarvel",
                              {"Cost": int(m.group(2)), "Single use": single, "Usage die": "None" if single else "d6"}))
    return out


RANGED = {"Bone bow", "Chakram", "Engraved longbow", "Crossbow"}
BLADED = {"Chakram", "Claymore", "Hunting knife", "Nomad scimitar", "Raider's great axe", "Dagger", "Executioner's cleaver",
          "Katana", "Legion gladius", "Rapier", "Blood metal sickle", "Inquisitor's long sword", "Scythe", "Shiv", "Serrated sword"}
METAL = {"Claymore", "Nomad scimitar", "Raider's great axe", "Warhammer", "Chakram", "Executioner's cleaver", "Flail", "Katana",
         "Legion gladius", "Rapier", "Blood metal sickle", "Inquisitor's long sword", "Maul", "Scythe", "Serrated sword"}


def weapons(lines):
    out = []
    for heading, origin, nxt in (("4.4.1.", "Barbarian", "4.4.2."), ("4.4.2.", "Civilised", "4.4.3."), ("4.4.3.", "Decadent", "*Two-handed")):
        for line in section(lines, heading, nxt):
            m = re.match(r"^(\d+)\. (.+?)(\*)?$", line)
            if not m:
                continue
            name = m.group(2).strip()
            two = bool(m.group(3))
            metal = name in METAL
            desc = origin + " weapon, " + m.group(1) + " on the d10." + (" Two-handed: damage rolled with advantage." if two else "")
            out.append(entity("Equipment", name, desc, "blackswordItem", {
                "Kind": "Weapon", "Cost": "d6 x 100 coins" if metal else "d6 x 10 coins", "Origin": origin,
                "Two handed": two, "Ranged": name in RANGED, "Bladed": name in BLADED, "Damage die": "", "Protection": 0}))
    return out


def armour(lines):
    out = []
    body = section(lines, "4.5. Armour & Shields", "Legal Notice")
    for kind, prot, cost in (("Light", 1, "d6 x 10 coins"), ("Medium", 2, "d6 x 100 coins"), ("Heavy", 3, "")):
        block = section(body, "4.5." + {"Light": "1", "Medium": "2", "Heavy": "3"}[kind] + ". " + kind, "4.5.")
        text = " ".join(line for line in block if not line.startswith("Protection"))
        out.append(entity("Equipment", kind + " armour", tidy("Protection " + str(prot) + ". " + text), "blackswordItem", {
            "Kind": "Armour", "Cost": cost, "Origin": "", "Two handed": False, "Ranged": False, "Bladed": False, "Damage die": "", "Protection": prot}))
    shield = section(body, "4.5.4. Shields", "Legal Notice")
    out.append(entity("Equipment", "Shield", tidy(" ".join(shield)), "blackswordItem", {
        "Kind": "Shield", "Cost": "d6 x 10 coins", "Origin": "", "Two handed": False, "Ranged": False, "Bladed": False, "Damage die": "", "Protection": 0}))
    return out


def gear(lines):
    out = []
    skip = {"Light armour", "Medium armour", "Simple weapons", "Metal weapons (sword, battle axe...)", "Drugs and poisons"}
    for heading, cost, nxt in (("4.2.1. d6 Coins", "d6 coins", "4.2.2."), ("4.2.2. d6 x 10 Coins", "d6 x 10 coins", "4.2.3."), ("4.2.3. d6 x 100 Coins", "d6 x 100 coins", "* The main")):
        for line in section(lines, heading, nxt):
            name = line.rstrip("*").strip()
            if name in skip:
                continue
            kind = "Mount" if name in ("Horse", "Cart or wagon") else "Gear"
            desc = "Costs " + cost + "; prices are rolled when you buy." + (" Peasants dress in white, grey or brown; bright colours or raven black show money." if "Clothes" in name else "")
            out.append(entity("Equipment", name, desc, "blackswordItem", {
                "Kind": kind, "Cost": cost, "Origin": "", "Two handed": False, "Ranged": False, "Bladed": False, "Damage die": "", "Protection": 0}))
    return out


def drugs(lines):
    out = []
    for line in section(lines, "4.3. Poisons & Drugs", "At the GM"):
        m = re.match(r"^([A-Za-z]+) \(([^)]*)\): (.*)$", line)
        if not m:
            continue
        for name in [n.strip() for n in m.group(3).split(",")]:
            out.append(entity("Equipment", name, tidy(m.group(1) + ": " + m.group(2) + "."), "blackswordItem", {
                "Kind": "Drug", "Cost": "d6 x 10 to d6 x 100 coins", "Origin": "", "Two handed": False, "Ranged": False, "Bladed": False, "Damage die": "", "Protection": 0}))
    return out


HEADER = re.compile(r"^-?\s*([A-Z][A-Z' \-]+?)\s*\[\s*LVL\s*(\d+)(?:\s*to\s*(\d+))?\s*\]$")
GROUP = re.compile(r"^([A-Z][A-Z' \-]{3,})$")
ATTRIBUTES = re.compile(r"^[A-Z]{3}(?: or [A-Z]{3})?$")


def parse_action(line):
    """(name, defence, ranged, effect) for an action line, or None."""
    m = re.match(r"^([A-Z][A-Za-z' ]+!)\*?\s+(.*)$", line)
    if m:
        return m.group(1), "", False, m.group(2)
    m = re.match(r"^([A-Z][A-Za-z' ,.\-]*?)\s*\(([^)]*)\)\s*,?\s*(ranged)?\s*:?\s*(.*)$", line)
    if m and len(m.group(1)) < 40:
        if ATTRIBUTES.match(m.group(2)):
            return m.group(1).strip(), m.group(2), bool(m.group(3)), m.group(4)
        return (m.group(1).strip() + " (" + m.group(2) + ")"), "", bool(m.group(3)), m.group(4)
    m = re.match(r"^([A-Z][A-Za-z' ,.\-]*?)\s*:\s*(.*)$", line)
    if m and len(m.group(1)) < 40:
        return m.group(1).strip(), "", False, m.group(2)
    return None


def creature(name, low, high, description, traits, actions, group_traits, vulnerability, resistance):
    words = name.title().replace("'S", "'s").split(" ")
    title = " ".join([words[0]] + [w.lower() if w in ("Of", "The", "And") else w for w in words[1:]])
    level = low
    stats = {
        "Level": level,
        "Max HP": 5 * level,
        "HP": 5 * level,
        "Damage": level + 3,
        "Armour": "None",
        "Vulnerability": vulnerability,
        "Resistance": resistance,
    }
    desc = tidy(description)
    if high and high != low:
        desc = "Level " + str(low) + " to " + str(high) + ". " + desc
    return {
        "type": "Creature",
        "name": title,
        "description": desc,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"creatureTable": {
            "Stats": stats,
            "Traits": group_traits + traits,
            "Actions": actions,
        }}}],
    }


def creatures(lines):
    body = section(lines, "7.2. Monsters List", "7.3. ")
    out = []
    group_desc = ""
    group_traits = []
    group_vuln = ""
    group_res = ""
    current = None

    def flush():
        if current:
            out.append(creature(current["name"], current["low"], current["high"], current["description"], current["traits"], current["actions"],
                                group_traits if current["grouped"] else [], current["vuln"] or (group_vuln if current["grouped"] else ""),
                                current["res"] or (group_res if current["grouped"] else "")))

    in_group = False
    for line in body:
        line = line.lstrip("﻿").strip()
        header = HEADER.match(line)
        if header:
            flush()
            grouped = line.startswith("-")
            if not grouped:
                in_group = False
                group_traits, group_vuln, group_res = [], "", ""
            current = {"name": header.group(1).strip(), "low": int(header.group(2)), "high": int(header.group(3)) if header.group(3) else None,
                       "description": "", "traits": [], "actions": [], "vuln": "", "res": "", "grouped": grouped, "stage": "description"}
            continue
        group = GROUP.match(line)
        if group and not line.startswith("-"):
            flush()
            current = None
            in_group = True
            group_traits, group_vuln, group_res = [], "", ""
            group_desc = ""
            continue
        target = current
        vr = re.match(r"^-?\s*(Vulnerability|Resistance)\s*:\s*(.*)$", line)
        if vr:
            value = tidy(vr.group(2))
            if target is None:
                if vr.group(1) == "Vulnerability":
                    group_vuln = value
                else:
                    group_res = value
            else:
                target["vuln" if vr.group(1) == "Vulnerability" else "res"] = value
                target["stage"] = "actions"
            continue
        if target is None:
            continue
        trait = re.match(r"^-\s*([A-Z][A-Za-z' \-]+?)\s*:\s*(.*)$", line)
        if trait:
            target["traits"].append({"Name": trait.group(1).strip(), "Description": tidy(trait.group(2))})
            target["stage"] = "actions"
            continue
        if target["stage"] == "description":
            action = parse_action(line)
            if action and target["description"]:
                target["stage"] = "actions"
            else:
                target["description"] += " " + line
                continue
        action = parse_action(line)
        if action:
            name, defence, ranged_mark, effect = action
            effect = tidy(effect)
            ranged = ranged_mark or "ranged" in effect.lower().split(",")[0] or name in ("Shoot", "True arrow", "Hurled rock", "Throw debris", "Acid spit", "Lightning", "Electric lance")
            target["actions"].append({"Name": name, "Defence": defence, "Effect": effect.replace("ranged, ", ""), "Ranged": ranged})
        elif target["actions"]:
            last = target["actions"][-1]
            last["Effect"] = tidy(last["Effect"] + " " + line)
        elif target["traits"]:
            last = target["traits"][-1]
            last["Description"] = tidy(last["Description"] + " " + line)
    flush()
    return out


def main():
    src = sys.argv[1]
    dest = sys.argv[2] if len(sys.argv) > 2 else "systems/blacksword/blacksword.json"
    character = page_text(src + "/3character.html")
    equipment = page_text(src + "/4equipment.html")
    experience = page_text(src + "/5experience.html")
    pacts = page_text(src + "/6darkpact.html")
    bestiary = page_text(src + "/7bestiary.html")
    entities = (backgrounds(character) + gifts(experience) + demons(pacts) + spirits(pacts) + faerie(pacts) + spells(pacts)
                + marvels(pacts) + weapons(equipment) + armour(equipment) + gear(equipment) + drugs(equipment) + creatures(bestiary))
    library = {
        "name": "Black Sword Hack SRD",
        "description": "Backgrounds, gifts, demons, spirits, faerie ties, spells, twisted science marvels, weapons, armour, gear, drugs and the bestiary from the Black Sword Hack: Ultimate Chaos Edition SRD 1.0.2 by Alexandre 'Kobayashi' Jeannette, published by the Merry Mushmen, under the Creative Commons Attribution 4.0 International licence (see LICENSE-blacksword.md). Weapon costs and flags, creature HP and damage are filled in from the SRD's general tables.",
        "url": "/systems/blacksword/blacksword.json",
        "gamemaster": "",
        "entities": entities,
    }
    with open(dest, "w", encoding="utf8") as f:
        json.dump(library, f, ensure_ascii=False, indent=1)
        f.write("\n")
    counts = {}
    for e in entities:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
