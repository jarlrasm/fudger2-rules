"""Builds the Eclipse Phase Second Edition library and morph tables.

Posthuman Studios released Eclipse Phase Second Edition under Creative
Commons Attribution-NonCommercial-ShareAlike 4.0 International
(https://eclipsephase.com/cclicense, read 2026-11-27). The data comes from
EP2-Data by Arokha and contributors (https://github.com/Arokha/EP2-Data,
commit 232070fc0e078bd2486813c4860ec4ed6e3f9d94), a JSON transcription of the
core book under the same licence. Book page arrows are dropped and HTML is
turned into plain text; nothing else is changed. Run

    python3 -I tools/eclipsephase_import.py <EP2-Data folder> systems/eclipsephase

It writes eclipsephase.json (the library, with the backgrounds, careers,
interests, factions, aptitude templates and gear packs the creation wizard reads) and models.frules (the morph, bot
and vehicle tables the sheets' Model lists read).
"""

import html
import json
import os
import re
import sys

SRC = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "EclipsePhase"


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return json.load(f)


def text(value):
    if not value:
        return ""
    t = re.sub(r"\s*▶\s*\d+(\s*[-–]\s*\d+)?", "", value)
    t = re.sub(r"</p>\s*<p>", "\n\n", t)
    t = re.sub(r"<li>", "\n- ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    return re.sub(r"[ \t]+", " ", t).strip()


def plain(value):
    if value is None:
        return ""
    return str(value).replace("—", "-").replace("–", "-")


def entity(kind, name, description, ruleset, tables):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: tables}}],
    }


def movement(rates):
    return ", ".join(f"{r['movement_type']} {r['base']}/{r['full']}" for r in rates)


def frame_armor(notes):
    for n in notes:
        m = re.search(r"Armor (\d+)/(\d+)", n)
        if m:
            return int(m.group(1)), int(m.group(2))
    return 0, 0


def trait_text(traits):
    return ", ".join(t["name"] + (f" ({t['level']})" if t.get("level") else "") for t in traits)


entities = []
morphs = load("morphs.json")
for m in morphs:
    energy, kinetic = frame_armor(m["notes"])
    entities.append(entity("Morphs", m["name"], text(m["description"]), "epMorph", {"Stats": {
        "Type": m["type"],
        "MP": m["cost"],
        "Availability": m["availability"],
        "Durability": m["durability"],
        "Wound Threshold": m["wound_threshold"],
        "Death Rating": m["death_rating"],
        "Insight": m["pools"]["insight"],
        "Moxie": m["pools"]["moxie"],
        "Vigor": m["pools"]["vigor"],
        "Flex": m["pools"]["flex"],
        "Armor": f"{energy}/{kinetic}",
        "Movement": movement(m["movement_rate"]),
        "Ware": ", ".join(m["ware"]),
        "Traits": trait_text(m["morph_traits"]),
        "Notes": "; ".join(m["notes"] + m["common_extras"]),
    }}))

for t in load("traits.json"):
    applies = "Ego or Morph" if t["ego"] and t["morph"] else ("Ego" if t["ego"] else "Morph")
    entities.append(entity("Traits", t["name"], text(t["description"]), "epTrait", {"Stats": {
        "Type": t["type"],
        "Applies": applies,
        "Cost": "/".join(str(c) for c in t["cost"]),
        "Summary": text(t["summary"]),
    }}))

for s in load("sleights.json"):
    entities.append(entity("Sleights", s["name"], text(s["description"]), "epSleight", {"Stats": {
        "Level": s["level"],
        "Action": plain(s["action"]),
        "Duration": plain(s["duration"]),
        "Summary": text(s["summary"]),
    }}))

for w in load("weapons_melee.json"):
    entities.append(entity("Weapons", w["name"], text(w.get("description")), "epWeapon", {"Stats": {
        "Kind": "Melee",
        "Category": w["subcategory"],
        "DV": plain(w.get("damage")),
        "Fire Modes": "",
        "Range": 0,
        "Ammo": "",
        "Complexity": plain(w.get("complexity/gp")),
        "Notes": plain(w.get("notes")),
    }}))

weapon_mods = []
for w in load("weapons_ranged.json"):
    if w["subcategory"] == "Weapon Mods":
        weapon_mods.append(w)
        continue
    rng = w.get("range")
    entities.append(entity("Weapons", w["name"], text(w.get("description")), "epWeapon", {"Stats": {
        "Kind": "Ranged",
        "Category": w["subcategory"],
        "DV": plain(w.get("damage")),
        "Fire Modes": plain(w.get("firemodes")),
        "Range": rng if isinstance(rng, int) else 0,
        "Ammo": plain(w.get("ammo")),
        "Complexity": plain(w.get("complexity/gp")),
        "Notes": plain(w.get("notes")).strip() + ("" if isinstance(rng, int) or rng is None else f" Range {plain(rng)}."),
    }}))

for a in load("gear_armor.json"):
    entities.append(entity("Armor", a["name"], text(a["description"]), "epArmor", {"Stats": {
        "Category": a["subcategory"],
        "Energy": plain(a["energy"]),
        "Kinetic": plain(a["kinetic"]),
        "Stackable": "Yes" if a.get("stackable") else "No",
        "Complexity": plain(a.get("complexity/gp")),
        "Notes": plain(a["notes"]),
    }}))

WARE_KINDS = [("bioware", "B"), ("cyberware", "C"), ("hardware", "H"), ("meshware", "M"), ("nanoware", "N")]
for w in load("gear_ware.json"):
    entities.append(entity("Ware", w["name"], text(w.get("description")), "epWare", {"Stats": {
        "Category": w["subcategory"],
        "Kinds": "".join(code for key, code in WARE_KINDS if w.get(key)),
        "Complexity": plain(w.get("complexity/gp")),
        "Summary": text(w["summary"]),
    }}))


def gear(item, category, extra=""):
    entities.append(entity("Gear", item["name"], text(item["description"]), "epGear", {"Stats": {
        "Category": category,
        "Complexity": plain(item.get("complexity/gp")),
        "Summary": (text(item.get("summary")) + extra).strip(),
    }}))


for name in ["gear_items.json", "gear_comms.json", "gear_mission.json", "gear_nano.json", "gear_security.json", "gear_software.json", "gear_swarms.json", "services.json"]:
    for g in load(name):
        gear(g, g["category"] if g["category"] != "Tech" else g["subcategory"])
for d in load("gear_drugs.json"):
    gear(d, "Drugs", f" Application {plain(d['application'])}, duration {plain(d['duration'])}, addiction {plain(d['addiction'])}.")
for a in load("weapons_ammo.json"):
    entities.append(entity("Gear", a["name"], text(a["description"]), "epGear", {"Stats": {
        "Category": a["subcategory"],
        "Complexity": plain(a.get("complexity/gp")),
        "Summary": ("DV " + plain(a.get("damage")) + ". " if plain(a.get("damage")) not in ("-", "") else "") + plain(a["notes"]),
    }}))
for w in weapon_mods:
    gear(w, "Weapon Mods", plain(w.get("notes")))

APTS = [("COG", "cognition"), ("INT", "intuition"), ("REF", "reflexes"), ("SAV", "savvy"), ("SOM", "somatics"), ("WIL", "willpower")]
for c in load("gear_creatures.json"):
    a = c["attributes"]
    skills = []
    for s in c["skills"]:
        m = re.match(r"(.+?) (\d+)", s)
        if m:
            skills.append({"Name": m.group(1), "Target": int(m.group(2)), "Notes": s[m.end():].strip(" ()")})
    attacks = []
    melee = next((s["Target"] for s in skills if s["Name"] == "Melee"), 30)
    for m in re.finditer(r"([A-Z][A-Za-z/ ]+?) (?:DV|attack DV) (\d+d\d+(?:\+\d+)?)", c["notes"]):
        attacks.append({"Name": m.group(1).strip(), "Skill": melee, "DV": m.group(2), "Kind": "Melee"})
    entities.append(entity("Creature", c["name"], text(c.get("description")), "creatureTable", {
        "Stats": dict(
            [(short, a.get(long, 0)) for short, long in APTS]
            + [
                ("Initiative", a.get("initiative", 0)),
                ("Threat Pool", a.get("tp", 0)),
                ("Energy Armor", a.get("armor_energy", 0)),
                ("Kinetic Armor", a.get("armor_kinetic", 0)),
                ("Wound Threshold", a.get("wound_threshold", 0)),
                ("Durability", a.get("durability", 0)),
                ("Death Rating", a.get("death_rating", 0)),
                ("Lucidity", a.get("lucidity", 0)),
                ("Trauma Threshold", a.get("trauma_threshold", 0)),
                ("Movement", movement(c["movement_rate"])),
            ]
        ),
        "Skills": skills,
        "Attacks": attacks,
        "Notes": {"Ware": ", ".join(c["ware"]), "Traits": ", ".join(c["traits"]), "Notes": plain(c["notes"])},
    }))

FIELD_SKILLS = {"exotic skill": "Exotic Skill", "hardware": "Hardware", "know": "Know", "medicine": "Medicine", "pilot": "Pilot"}
FIELD_APTITUDE = {"Hardware": "COG", "Medicine": "COG", "Pilot": "REF", "Know": "COG", "Exotic Skill": "REF"}
SHORT_APTITUDE = {"Cognition": "COG", "Intuition": "INT", "Reflexes": "REF", "Savvy": "SAV", "Somatics": "SOM", "Willpower": "WIL"}
skill_data = load("skills.json")
know_arts = set(next(s for s in skill_data if s["name"] == "Know: Arts")["sample_fields"])
exotic_aptitude = {}
for f in next(s for s in skill_data if s["name"] == "Exotic Skill")["sample_fields"]:
    m = re.match(r"(.+) \((\w+)\)$", f)
    if m:
        exotic_aptitude[m.group(1)] = m.group(2)
active_aptitude = {s["name"]: SHORT_APTITUDE.get(s["aptitude"], "COG") for s in skill_data}


def package_row(s):
    name = s["name"].lower().split(" or ")[0].strip()
    options = [o for o in s["options"] if o != "Any"]
    if name in FIELD_SKILLS:
        skill = FIELD_SKILLS[name]
        aptitude = FIELD_APTITUDE[skill]
        if skill == "Know" and options and options[0] in know_arts:
            aptitude = "INT"
        if skill == "Exotic Skill" and options:
            aptitude = exotic_aptitude.get(options[0], aptitude)
        return {"Skill": skill, "Field": " or ".join(options), "Aptitude": aptitude, "Rating": s["rating"]}
    skill = name.title()
    return {"Skill": skill, "Field": "", "Aptitude": active_aptitude.get(skill, "COG"), "Rating": s["rating"]}


def skill_summary(rows):
    return ", ".join((r["Skill"] + (": " + r["Field"] if r["Field"] else (": any" if r["Skill"] in FIELD_APTITUDE else ""))) + " " + str(r["Rating"]) for r in rows)


library_names = {}
for e in entities:
    if e["type"] in ("Weapons", "Armor", "Ware", "Gear"):
        library_names.setdefault(e["name"].lower(), e["name"])


def gear_name(name):
    for pattern, repl in [(r" \(\d+ doses\)$", ""), (r" App$", ""), (r" Firearm$", ""), (r"^Assault Rifle Railgun$", "Assault Rifle"), (r" Nanoswarm$", " Swarm"), (r" Bot$", "")]:
        name = re.sub(pattern, repl, name)
    return name


def gear_lists(names):
    found, other = [], []
    for n in names:
        resolved = library_names.get(gear_name(n).lower())
        if resolved and resolved not in found:
            found.append(resolved)
        elif not resolved:
            other.append(gear_name(n))
    return found, other


def package(name, description, kind, rows=(), aptitudes=None, gear=None):
    tables = {
        "Stats": {"Kind": kind, "Summary": skill_summary(rows) if rows else ""},
        "Skill package": list(rows),
        "Aptitudes": aptitudes or {short: 0 for short, _ in APTS},
    }
    if gear:
        always, other1 = gear_lists(gear["gear"])
        bio, other2 = gear_lists(next((o["gear"] for o in gear["options"] if o["name"] == "Default"), []))
        synth, other3 = gear_lists(next((o["gear"] for o in gear["options"] if o["name"] == "Synthmorph"), []))
        tables["Gear pack"] = {"Gear": always, "Biomorph gear": bio, "Synthmorph gear": synth, "Other gear": other1 + other2 + other3}
        if kind == "Gear pack":
            tables["Stats"]["Summary"] = ", ".join(always + other1) + (". Biomorphs: " + ", ".join(bio) + ". Synthmorphs: " + ", ".join(synth) if bio or synth else "")
    entities.append(entity("Packages", name, text(description), "epPackage", tables))


gear_packs = load("gear_packs.json")
CAREER_PACK = {"Face": "Face/Dealer"}
for kind, source in [("Background", "backgrounds.json"), ("Career", "careers.json"), ("Interest", "interests.json")]:
    for p in load(source):
        pack = next((g for g in gear_packs if g["type"] == "Profession" and g["name"] == CAREER_PACK.get(p["name"], p["name"])), None) if kind == "Career" else None
        package(p["name"].replace("Jack-of-all-Trades", "Jack-of-All-Trades"), p["description"], kind, [package_row(s) for s in p["skills"]], gear=pack)
for p in load("factions.json"):
    package(p["name"], p["description"], "Faction", [{"Skill": "Know", "Field": p["name"], "Aptitude": "COG", "Rating": 30}])
for p in load("aptitude_templates.json"):
    a = p["aptitudes"]
    package(p["name"], p["description"], "Aptitude template", aptitudes={short: a[long] for short, long in APTS})
for p in gear_packs:
    if p["type"] == "Campaign":
        package(p["name"], "Gear for a " + p["name"] + " campaign, taken with your career's gear pack.", "Gear pack", gear=p)

library = {
    "name": "Eclipse Phase Second Edition",
    "description": "Morphs, traits, psi sleights, weapons, armor, ware, gear, drugs, creatures and the creation packages (backgrounds, careers, interests, factions, aptitude templates and gear packs) from Eclipse Phase Second Edition by Posthuman Studios (https://eclipsephase.com), licensed CC BY-NC-SA 4.0. Taken from the EP2-Data transcription by Arokha and contributors (CC BY-NC-SA 4.0); HTML turned into text, page arrows removed. This library carries the same licence: noncommercial use only, attribute Posthuman Studios, share alike.",
    "url": "/systems/eclipsephase/eclipsephase.json",
    "gamemaster": "",
    "entities": entities,
}
with open(os.path.join(OUT, "eclipsephase.json"), "w", encoding="utf-8") as f:
    json.dump(library, f, ensure_ascii=False, indent=1)
    f.write("\n")


def flist(values):
    return "[" + ", ".join(json.dumps(v, ensure_ascii=False) if isinstance(v, str) else str(v) for v in values) + "]"


def clean(s):
    return s.replace('"', "'")


lines = []
lines.append("morphNames = " + flist([m["name"] for m in morphs] + ["Custom"]))
lines.append("morphTypes = " + flist([m["type"] for m in morphs] + ["Biomorph"]))
for key, field in [("morphDurability", "durability"), ("morphWT", "wound_threshold"), ("morphDR", "death_rating")]:
    lines.append(key + " = " + flist([m[field] for m in morphs] + [30 if key == "morphDurability" else (6 if key == "morphWT" else 45)]))
for pool in ["insight", "moxie", "vigor", "flex"]:
    lines.append("morph" + pool.capitalize() + " = " + flist([m["pools"][pool] for m in morphs] + [0]))
lines.append("morphEnergy = " + flist([frame_armor(m["notes"])[0] for m in morphs] + [0]))
lines.append("morphKinetic = " + flist([frame_armor(m["notes"])[1] for m in morphs] + [0]))
lines.append("morphMovement = " + flist([movement(m["movement_rate"]) for m in morphs] + ["Walker 4/20"]))
lines.append("morphWare = " + flist([clean(", ".join(m["ware"])) for m in morphs] + [""]))
lines.append("morphTraits = " + flist([clean(trait_text(m["morph_traits"])) for m in morphs] + [""]))

for prefix, items in [("bot", load("gear_bots.json")), ("vehicle", load("gear_vehicles.json"))]:
    lines.append(prefix + "Names = " + flist([b["name"] for b in items] + ["Custom"]))
    lines.append(prefix + "Kinds = " + flist([b["subcategory"] for b in items] + ["Custom"]))
    lines.append(prefix + "Sizes = " + flist([plain(b.get("size")) or "M" for b in items] + ["M"]))
    for key, field, fallback in [("WT", "wound_threshold", 6), ("Durability", "durability", 30), ("DR", "death_rating", 60), ("Energy", "armor_energy", 6), ("Kinetic", "armor_kinetic", 4), ("Vigor", "vigor", 0), ("Flex", "flex", 0)]:
        lines.append(prefix + key + " = " + flist([b.get(field) or 0 for b in items] + [fallback]))
    lines.append(prefix + "Movement = " + flist([movement(b["movement_rate"]) for b in items] + [""]))
    lines.append(prefix + "Ware = " + flist([clean(", ".join(b["ware"]) + (". " + plain(b["notes"]) if b.get("notes") else "")) for b in items] + [""]))
    if prefix == "vehicle":
        lines.append("vehiclePassengers = " + flist([b.get("passengers") or 0 for b in items] + [0]))

with open(os.path.join(OUT, "models.frules"), "w", encoding="utf-8") as f:
    f.write("\n\n".join(lines) + "\n")

print(len(entities), "library items")
