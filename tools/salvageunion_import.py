#!/usr/bin/env python3
"""Build systems/salvageunion/salvageunion.json from the SU-SRD game dataset.

The data comes from https://github.com/SalvageUnion-io/SU-SRD, the files in
packages/salvageunion-reference/data/, at commit COMMIT below. That dataset is
published under the Salvage Union Open Game Licence 1.0b
(https://leyline.press/pages/salvage-union-open-game-licence-1-0b), which lets
Virtual Tabletop Content copy text from the Salvage Union Core Book, the 1.5
Quickstart and the published adventure modules. Only items whose source is the
Workshop Manual (the core book) or one of the adventure modules the licence
names (We Were Here First!, False Flag, Rainmaker) are kept; Starter Set items
are left out because the licence does not name the Starter Set. No art.

Each Ability also gets its tree's kind (Core, Advanced, Hybrid, Legendary or
Generic), the trees that open it (any one of them, all its Abilities learnt)
and its Training Point cost (1, 2, 2, 3, none), for the Train wizard.

Download the data files into a folder of their own, then run:
    python3 -I tools/salvageunion_import.py <folder with the SU-SRD data/*.json>
"""
import json
import os
import re
import sys

COMMIT = "5c77e350c5799d923655670b9a835dfc1c6b3ea1"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "systems", "salvageunion", "salvageunion.json")
SYSTEM = "SalvageUnion"
ALLOWED = {
    "Salvage Union Workshop Manual": "Workshop Manual",
    "We Were Here First!": "We Were Here First!",
    "False Flag": "False Flag",
    "Rainmaker": "Rainmaker",
}
ACTION_TYPES = {"Turn": "Turn", "Passive": "Passive", "Free": "Free", "Short": "Short",
                "Reaction": "Reaction", "Long": "Long", "DownTime": "Downtime"}


def load(folder, name):
    with open(os.path.join(folder, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def allowed(x):
    return x.get("source") in ALLOWED


def clean(text, chassis=""):
    text = text.replace("[(CHASSIS)]", chassis or "this Mech")
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    return text.strip()


def trait_text(t):
    name = t.get("type", "")
    name = " ".join(w.capitalize() for w in name.split(" "))
    name = "-".join(p[:1].upper() + p[1:] for p in name.split("-"))
    if t.get("amount") is not None:
        return f"{name} ({t['amount']})"
    return name


def traits_of(traits):
    return ", ".join(trait_text(t) for t in traits or [])


def blocks(content, chassis=""):
    out = []
    for b in content or []:
        if not isinstance(b, dict):
            continue
        kind = b.get("type")
        value = b.get("value")
        if kind == "datavalues" or not isinstance(value, str):
            continue
        value = clean(value, chassis)
        if not value:
            continue
        if kind == "list-item":
            out.append("- " + value)
        elif kind == "heading":
            out.append("**" + value + "**")
        elif kind in ("hint", "flavor"):
            out.append("*" + value + "*")
        else:
            out.append(value)
    text = ""
    for line in out:
        if text:
            text += "\n" if line.startswith("- ") and text.split("\n")[-1].startswith("- ") else "\n\n"
        text += line
    return text


def damage_of(a):
    d = a.get("damage")
    if not d:
        return ""
    return f"{d.get('amount')} {d.get('damageType', 'SP')}"


def range_of(a):
    r = a.get("range") or []
    return r[0] if r else ""


def action_type(a):
    t = a.get("actionType")
    if t in ACTION_TYPES:
        return ACTION_TYPES[t]
    return "Turn" if a.get("damage") or a.get("range") else "Passive"


def cost_of(a, currency):
    c = a.get("activationCost")
    if c is None:
        return ""
    return f"{c} {a.get('activationCurrency') or currency}"


def action_line(a, currency):
    bits = [action_type(a) + (" Action" if action_type(a) not in ("Passive", "Downtime") else "")]
    for b in (range_of(a), damage_of(a), traits_of(a.get("traits")), cost_of(a, currency)):
        if b:
            bits.append(b)
    return ", ".join(bits)


def where(x):
    return f"*{ALLOWED.get(x.get('source'), x.get('source'))} p. {x.get('page')}*"


class Actions:
    def __init__(self, actions):
        self.by_name = {}
        for a in actions:
            self.by_name.setdefault(a["name"], []).append(a)

    def get(self, name, source=None):
        found = self.by_name.get(name, [])
        for a in found:
            if source is None or a.get("actionSource") == source:
                return a
        return found[0] if found else None


def main_action(acts):
    for a in acts:
        if a.get("damage"):
            return a
    return acts[0] if acts else {}


def describe_actions(acts, currency, chassis="", single_name=None):
    parts = []
    for a in acts:
        text = blocks(a.get("content"), chassis)
        head = action_line(a, currency)
        name = a.get("displayName") or a["name"]
        if len(acts) == 1 and (single_name is None or name == single_name):
            parts.append(f"*{head}.*" + ("\n\n" + text if text else ""))
        else:
            parts.append(f"**{name}** *({head})*" + ("\n\n" + text if text else ""))
    return "\n\n".join(parts)


def item(kind, name, description, ruleset=None, values=None):
    e = {"type": kind, "name": name, "description": description, "images": {}}
    e["rulesets"] = [{"system": SYSTEM, "implementation": {ruleset: values}}] if ruleset else []
    return e


def part_items(kind, rows, actions, source):
    out = []
    for p in rows:
        if not allowed(p):
            continue
        acts = [a for a in (actions.get(n, source) for n in p.get("actions", [])) if a]
        main = main_action(acts)
        intro = blocks(p.get("content"))
        desc = "\n\n".join(x for x in (intro, describe_actions(acts, "EP", single_name=p["name"]), where(p)) if x)
        out.append(item(kind, p["name"], desc, "partStats", {"Stats": {
            "Tech Level": p.get("techLevel") or 1,
            "Slots": p.get("slotsRequired") if p.get("slotsRequired") is not None else 1,
            "Salvage Value": p.get("salvageValue") if p.get("salvageValue") is not None else 1,
            "Action": action_type(main) if main else "Passive",
            "Range": range_of(main),
            "Damage": damage_of(main),
            "Traits": traits_of(main.get("traits") or p.get("traits")),
            "EP Cost": cost_of(main, "EP"),
        }}))
    return out


def level_of(level):
    return {"L": "Legendary", "G": "Generic"}.get(str(level), str(level))


TP_COSTS = {"Core": 1, "Advanced": 2, "Hybrid": 2, "Legendary": 3, "Generic": 0}


def tree_types(folder):
    """Each Ability tree's kind and the trees that open it, from the classes and ability-tree-requirements files."""
    hybrids = {c.get("advancedTree") for c in load(folder, "classes") if c.get("hybrid")}
    kinds, requires = {}, {}
    for r in load(folder, "ability-tree-requirements"):
        name = r["name"]
        kinds[name] = "Legendary" if name.startswith("Legendary") else "Hybrid" if name in hybrids else "Advanced"
        requires[name] = ", ".join(r.get("requirement") or [])
    return kinds, requires


def ability_items(rows, actions, folder):
    kinds, requires = tree_types(folder)
    out = []
    for p in rows:
        if not allowed(p):
            continue
        acts = [a for a in (actions.get(n, "abilities") for n in p.get("actions", [])) if a]
        main = main_action(acts)
        desc = "\n\n".join(x for x in (f"*{p.get('description', '')}*" if p.get("description") else "", blocks(p.get("content")), describe_actions(acts, "AP", single_name=p["name"]), where(p)) if x)
        tree = p.get("tree", "")
        kind = "Generic" if str(p.get("level")) == "G" else kinds.get(tree, "Core")
        out.append(item("Abilities", p["name"], desc, "abilityStats", {"Stats": {
            "Tree": tree,
            "Level": level_of(p.get("level", 1)),
            "Tree Type": kind,
            "Requires": requires.get(tree, ""),
            "TP Cost": TP_COSTS[kind],
            "Action": action_type(main) if main else "Passive",
            "Range": range_of(main),
            "Damage": damage_of(main),
            "Traits": traits_of(main.get("traits")),
            "AP Cost": cost_of(main, "AP"),
        }}))
    return out


def equipment_items(rows, actions):
    out = []
    for p in rows:
        if not allowed(p):
            continue
        acts = [a for a in (actions.get(n, "equipment") for n in p.get("actions", [])) if a]
        main = main_action(acts)
        stats = [f"{label} {p[key]}" for key, label in (("structurePoints", "SP"), ("energyPoints", "EP"), ("heatCapacity", "Heat Capacity"), ("systemSlots", "System Slots"), ("moduleSlots", "Module Slots"), ("cargoCapacity", "Cargo"), ("salvageValue", "Salvage Value")) if p.get(key) is not None]
        desc = "\n\n".join(x for x in (blocks(p.get("content")), ("*" + ", ".join(stats) + ".*") if stats else "", describe_actions(acts, "AP", single_name=p["name"]), where(p)) if x)
        out.append(item("Pilot Equipment", p["name"], desc, "equipmentStats", {"Stats": {
            "Tech Level": p.get("techLevel") or 1,
            "Action": action_type(main) if main else "Passive",
            "Range": range_of(main),
            "Damage": damage_of(main),
            "Traits": traits_of(main.get("traits") or p.get("traits")),
            "AP Cost": cost_of(main, "AP"),
        }}))
    return out


def chassis_items(rows, actions):
    out = []
    for c in rows:
        if not allowed(c):
            continue
        abilities = [a for a in (actions.get(n, "chassis") for n in c.get("chassisAbilities", [])) if a]
        ability_text = "\n\n".join(f"**{a['name']}:** " + blocks(a.get("content"), c["name"]).replace("\n\n", " ") for a in abilities)
        patterns = []
        for p in c.get("patterns", []):
            if not allowed(p):
                continue
            kit = ", ".join(s["name"] for s in p.get("systems", []))
            mods = ", ".join(m["name"] for m in p.get("modules", []))
            line = f"- **{p['name']}**" + (" (starting)" if p.get("legalStarting") else "") + f": {kit}" + (f"; modules {mods}" if mods else "")
            patterns.append(line)
        desc = "\n\n".join(x for x in (blocks(c.get("content")), ability_text, ("**Patterns**\n\n" + "\n".join(patterns)) if patterns else "", where(c)) if x)
        mech = {"Chassis": c["name"], "Tech Level": c.get("techLevel") or 1, "Salvage Value": c.get("salvageValue") or 0, "Chassis Ability": ability_text}
        status = {}
        for key, field in (("structurePoints", "Max SP"), ("energyPoints", "Max EP"), ("heatCapacity", "Heat Capacity")):
            if c.get(key) is not None:
                status[field] = c[key]
        slots = {}
        for key, field in (("systemSlots", "System Slots"), ("moduleSlots", "Module Slots"), ("cargoCapacity", "Cargo Capacity")):
            if c.get(key) is not None:
                slots[field] = c[key]
        out.append(item("Mechs", c["name"], desc, "mechTable", {"Mech": mech, "Status": status, "Slots": slots}))
    return out


def creature_items(folder, actions, systems_by_name):
    out = []
    kinds = [("npcs", "Person"), ("squads", "Squad"), ("creatures", "Creature"), ("vehicles", "Vehicle"),
             ("drones", "Drone"), ("bio-titans", "Bio-Titan"), ("meld", "Meld")]
    for file, kind in kinds:
        for c in load(folder, file):
            if not allowed(c):
                continue
            names = list(c.get("actions", []))
            for s in c.get("systems", []):
                sys_row = systems_by_name.get(s)
                names += sys_row.get("actions", [s]) if sys_row else [s]
            acts = [a for a in (actions.get(n) for n in names) if a]
            attacks = []
            others = []
            for a in acts:
                if a.get("damage"):
                    attacks.append({"Name": a.get("displayName") or a["name"], "Range": range_of(a) or "Close", "Damage": damage_of(a), "Traits": traits_of(a.get("traits"))})
                else:
                    text = blocks(a.get("content")).replace("\n\n", " ")
                    others.append(f"**{a.get('displayName') or a['name']}** *({action_line(a, 'EP')})*" + (f": {text}" if text else ""))
            npc = {"Kind": kind, "Tech Level": c.get("techLevel") or 1,
                   "Salvage Value": c.get("salvageValue") or c.get("bioSalvageValue") or 0,
                   "Traits": traits_of(c.get("traits"))}
            if c.get("hitPoints") is not None:
                npc["Max HP"] = c["hitPoints"]
            if c.get("structurePoints") is not None:
                npc["Max SP"] = c["structurePoints"]
            desc = "\n\n".join(x for x in (blocks(c.get("content")), where(c)) if x)
            out.append(item("Creature", c["name"], desc, "creatureTable", {
                "NPC": npc,
                "Attacks": attacks,
                "Notes": {"Abilities": "\n\n".join(others), "Description": blocks(c.get("content"))},
            }))
    return out


def crawler_items(folder, actions):
    out = []
    for c in load(folder, "crawlers"):
        if not allowed(c):
            continue
        npc = c.get("npc", {})
        acts = [a for a in (actions.get(n, "crawlers") for n in c.get("actions", [])) if a]
        desc = "\n\n".join(x for x in (blocks(c.get("content")), describe_actions(acts, "Scrap"), ("**" + npc.get("position", "") + ":** " + blocks(npc.get("content")).replace("\n\n", " ")) if npc else "", where(c)) if x)
        out.append(item("Crawler Types", c["name"], desc, "crawlerTypeStats", {"Stats": {"Special NPC": npc.get("position", "")}}))
    for b in load(folder, "crawler-bays"):
        if not allowed(b):
            continue
        npc = b.get("npc") or {}
        desc = "\n\n".join(x for x in (blocks(b.get("content")), ("**" + npc["position"] + "** runs it, with " + str(npc.get("hitPoints", 4)) + " HP.") if npc.get("position") else "", where(b)) if x)
        out.append(item("Crawler Bays", b["name"], desc, "bayStats", {"Stats": {"NPC Position": npc.get("position", ""), "If Damaged": b.get("damagedEffect", "")}}))
    return out


def class_items(folder):
    out = []
    for c in load(folder, "classes"):
        if not allowed(c):
            continue
        core = ", ".join(c.get("coreTrees") or [])
        desc = "\n\n".join(x for x in (blocks(c.get("content")), where(c)) if x)
        out.append(item("Classes", c["name"], desc, "classStats", {"Stats": {
            "Kind": "Hybrid" if c.get("hybrid") else "Core",
            "Core Trees": core,
            "Advanced Tree": c.get("advancedTree") or "",
            "Legendary Tree": c.get("legendaryTree") or "",
            "Max Abilities": c.get("maxAbilities") or 10,
        }}))
    return out


def glossary_items(folder, file, kind):
    out = []
    seen = set()
    for t in load(folder, file):
        if not allowed(t):
            continue
        name = " ".join(w[:1].upper() + w[1:] for w in t["name"].split(" "))
        if name in seen:
            continue
        seen.add(name)
        out.append(item(kind, name, "\n\n".join(x for x in (blocks(t.get("content")), where(t)) if x)))
    return out


def range_key(key):
    m = re.match(r"^(\d+)(?:-(\d+))?$", key)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or m.group(1))


def table_items(folder):
    out = []
    for t in load(folder, "roll-tables"):
        if not allowed(t):
            continue
        entries = []
        for key, v in t.get("table", {}).items():
            r = range_key(key)
            if r is None:
                continue
            if isinstance(v, dict):
                text = clean(v.get("value", ""))
                label = v.get("label")
                text = f"**{label}:** {text}" if label else text
            else:
                text = clean(str(v))
            entries.append({"text": text, "from": r[0], "to": r[1]})
        if not entries:
            continue
        top = max(e["to"] for e in entries)
        dice = "1d20" if top <= 20 else f"1d{top}"
        entries.sort(key=lambda e: e["from"])
        desc = "\n\n".join(x for x in (blocks(t.get("content")), where(t)) if x)
        e = item("Tables", t["name"], desc)
        e["table"] = {"dice": dice, "entries": entries, "secret": False}
        out.append(e)
    return out


def dedupe(entities):
    seen = set()
    out = []
    for e in entities:
        key = (e["type"], e["name"])
        if key in seen:
            continue
        seen.add(key)
        out.append(e)
    return out


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    folder = sys.argv[1]
    actions = Actions(load(folder, "actions"))
    systems = load(folder, "systems")
    systems_by_name = {s["name"]: s for s in systems}
    entities = []
    entities += chassis_items(load(folder, "chassis"), actions)
    entities += part_items("Systems", systems, actions, "systems")
    entities += part_items("Modules", load(folder, "modules"), actions, "modules")
    entities += ability_items(load(folder, "abilities"), actions, folder)
    entities += equipment_items(load(folder, "equipment"), actions)
    entities += crawler_items(folder, actions)
    entities += class_items(folder)
    entities += creature_items(folder, actions, systems_by_name)
    entities += glossary_items(folder, "traits", "Traits")
    entities += glossary_items(folder, "keywords", "Keywords")
    entities += table_items(folder)
    entities = dedupe(entities)
    library = {
        "name": "Salvage Union",
        "description": "Mech chassis, Systems, Modules, Pilot Abilities and Equipment, Classes, Crawler types and Bays, NPCs, creatures, Bio-Titans, traits, keywords and roll tables from the Salvage Union Workshop Manual and the adventure modules We Were Here First!, False Flag and Rainmaker, converted from the SU-SRD dataset (https://github.com/SalvageUnion-io/SU-SRD, commit " + COMMIT[:7] + "). Salvage Union is copyrighted by Leyline Press. Salvage Union and the Powered by Salvage logo are used with permission of Leyline Press, under the Salvage Union Open Game Licence 1.0b. Not an official Leyline Press product; no art is included.",
        "url": "/systems/salvageunion/salvageunion.json",
        "gamemaster": "",
        "entities": entities,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    counts = {}
    for e in entities:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
