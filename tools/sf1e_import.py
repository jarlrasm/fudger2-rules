"""Builds the Starfinder 1st edition library from the Foundry VTT Starfinder system.

The Foundry Starfinder system (https://github.com/foundryvtt-starfinder/foundryvtt-starfinder)
keeps its compendium items as one JSON file each under src/items, released as
Open Game Content under the Open Game License v1.0a (its OGL file). This takes
only the items whose source is the Starfinder Core Rulebook ("CRB"): races,
themes, classes, weapons, armor, other equipment, spells and feats, and the creatures of Alien Archive 1
("AA1"). A creature's skill bonuses are read from its ranks, which hold the
stat block's total in this data.

    python3 -I tools/sf1e_import.py <checkout>/src/items systems/sf1e/sf1e.json
"""

import html
import json
import re
import sys
from pathlib import Path

ITEMS = Path(sys.argv[1])
OUT = sys.argv[2]
SYSTEM = "Starfinder1e"

WEAPON_TYPES = {
    "basicM": "Basic melee",
    "advancedM": "Advanced melee",
    "smallA": "Small arm",
    "longA": "Longarm",
    "heavy": "Heavy weapon",
    "sniper": "Sniper",
    "grenade": "Grenade",
    "special": "Special",
    "solarian": "Special",
}

DAMAGE_TYPES = [
    ("acid", "A"), ("cold", "C"), ("electricity", "E"), ("fire", "F"), ("sonic", "So"),
    ("bludgeoning", "B"), ("piercing", "P"), ("slashing", "S"), ("radiation", "radiation"), ("nonlethal", "nonlethal"),
]

SCHOOLS = {
    "abj": "Abjuration", "con": "Conjuration", "div": "Divination", "enc": "Enchantment",
    "evo": "Evocation", "ill": "Illusion", "nec": "Necromancy", "trs": "Transmutation", "uni": "Universal",
}

CLASSES = [("myst", "Mystic"), ("tech", "Technomancer"), ("wysh", "Witchwarper"), ("precog", "Precog")]

ARMOR_TYPES = {"light": "Light", "heavy": "Heavy", "power": "Powered"}

EQUIPMENT_KINDS = {
    "technological": "Technological", "magic": "Magic", "hybrid": "Hybrid", "augmentation": "Augmentation",
    "consumable": "Consumable", "goods": "Goods", "ammunition": "Ammunition", "upgrade": "Armor upgrade",
    "fusion": "Weapon fusion", "shield": "Shield", "weaponAccessory": "Weapon accessory", "container": "Container",
}


def text(fragment):
    if not fragment:
        return ""
    fragment = re.sub(r"@\w+\[[^\]]*\]\{([^}]*)\}", r"\1", fragment)
    fragment = re.sub(r"@\w+\[([^\]]*)\]", lambda m: m.group(1).split(".")[-1], fragment)
    fragment = re.sub(r"\[\[/r\s*([^\]]*)\]\]", r"\1", fragment)
    fragment = re.sub(r"<(b|strong)>(.*?)</\1>", r"**\2**", fragment, flags=re.S)
    fragment = re.sub(r"<(i|em)>(.*?)</\1>", r"*\2*", fragment, flags=re.S)
    fragment = re.sub(r"<li>", "\n- ", fragment)
    fragment = re.sub(r"</p>|<br\s*/?>|</tr>|</h\d>|<hr\s*/?>", "\n\n", fragment)
    fragment = re.sub(r"</t[dh]>", " | ", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    fragment = html.unescape(fragment).replace("–", "-").replace("—", "-").replace("×", "x").replace("’", "'")
    fragment = re.sub(r"\*\*\s*\*\*", "", fragment)
    fragment = re.sub(r"[ \t]+", " ", fragment)
    fragment = re.sub(r"\n\s*\n\s*(\n\s*)+", "\n\n", fragment)
    return fragment.strip()


def entity(kind, name, description, ruleset, values):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: {"Stats": values}}}],
    }


def items(folder):
    for path in sorted((ITEMS / folder).glob("*.json")):
        item = json.loads(path.read_text())
        if isinstance(item, dict) and "system" in item and str(item["system"].get("source", "")).startswith(("CRB", "Core Rulebook")):
            yield item


def number(value):
    return "" if value in (None, "", 0, "0") else str(value)


def price(value):
    return "" if not value else str(value)


def formula(text):
    """A damage formula without Foundry's Strength term, which the sheet adds to melee attacks itself."""
    return re.sub(r"\s*\+\s*@abilities\.str\.mod", "", text or "")


def damage(system):
    parts = []
    for part in system.get("damage", {}).get("parts", []):
        kinds = [code for name, code in DAMAGE_TYPES if (part.get("types") or {}).get(name)]
        parts.append(formula(part.get("formula")) + (" " + " & ".join(kinds) if kinds else ""))
    return "; ".join(p.strip() for p in parts if p.strip())


def weapon_range(system):
    rng = system.get("range") or {}
    value = rng.get("value")
    if value and str(value) not in ("0", ""):
        return str(value) + " ft."
    return ""


def properties(system):
    names = []
    for key, value in (system.get("properties") or {}).items():
        if isinstance(value, dict) and value.get("value"):
            names.append(key + (" " + value["extension"] if value.get("extension") else ""))
        elif value is True:
            names.append(key)
    return ", ".join(names)


def weapon(item):
    s = item["system"]
    critical = s.get("critical") or {}
    usage = s.get("usage") or {}
    capacity = s.get("capacity") or {}
    return entity("Weapons", item["name"], text(s["description"]["value"]), "sf1Weapon", {
        "Category": WEAPON_TYPES.get(s.get("weaponType"), "Special"),
        "Level": number(s.get("level")) or "0",
        "Price": price(s.get("price")),
        "Damage": damage(s),
        "Target": (s.get("actionTarget") or "").upper() if s.get("actionTarget") in ("eac", "kac") else "",
        "Range": weapon_range(s),
        "Critical": critical.get("effect") or "",
        "Capacity": number(capacity.get("max")),
        "Usage": number(usage.get("value")) + ((" per " + usage["per"]) if usage.get("value") and usage.get("per") else ""),
        "Bulk": str(s.get("bulk") or ""),
        "Special": properties(s),
    })


def upgrade_slots(system):
    for storage in (system.get("container") or {}).get("storage", []):
        if storage.get("subtype") == "armorUpgrade":
            return str(storage.get("amount", ""))
    return ""


def armor(item):
    s = item["system"]
    a = s["armor"]
    return entity("Armor", item["name"], text(s["description"]["value"]), "sf1Armor", {
        "Type": ARMOR_TYPES.get(a.get("type"), "Light"),
        "Level": number(s.get("level")) or "0",
        "Price": price(s.get("price")),
        "EAC Bonus": str(a.get("eac") or 0),
        "KAC Bonus": str(a.get("kac") or 0),
        "Max Dex": "" if a.get("dex") in (None, "") else str(a.get("dex")),
        "Check Penalty": str(a.get("acp") or 0),
        "Speed Adjustment": number(a.get("speedAdjust")),
        "Upgrade Slots": upgrade_slots(s),
        "Bulk": str(s.get("bulk") or ""),
    })


def equipment(item):
    s = item["system"]
    usage = s.get("usage") or {}
    capacity = s.get("capacity") or {}
    return entity("Equipment", item["name"], text(s["description"]["value"]), "sf1Item", {
        "Kind": EQUIPMENT_KINDS.get(item["type"], "Equipment"),
        "Level": number(s.get("level")) or "0",
        "Price": price(s.get("price")),
        "Bulk": str(s.get("bulk") or ""),
        "Capacity": number(capacity.get("max")),
        "Usage": number(usage.get("value")) + ((" per " + usage["per"]) if usage.get("value") and usage.get("per") else ""),
    })


def spell_range(system):
    rng = system.get("range") or {}
    units = rng.get("units") or ""
    if units == "ft":
        return str(rng.get("value", "")) + " ft."
    return {"close": "Close (25 ft. + 5 ft./2 levels)", "medium": "Medium (100 ft. + 10 ft./level)", "long": "Long (400 ft. + 40 ft./level)",
            "touch": "Touch", "personal": "Personal", "planetary": "Planetary", "system": "System-wide", "plane": "Plane", "unlimited": "Unlimited", "none": ""}.get(units, units)


def per_level(value, units):
    """A duration that Foundry writes as a formula of the caster level, as the book writes it."""
    plural = units + "s"
    if value == "@details.cl.value":
        return f"1 {units}/level"
    times = re.fullmatch(r"@details\.cl\.value\*(\d+)", value)
    if times:
        return f"{times.group(1)} {plural}/level"
    every = re.fullmatch(r"(\d+) \+ 1\*floor\(@details\.cl\.value/(\d+)\)", value)
    if every:
        return f"{every.group(1)} {units} + 1 {units} per {every.group(2)} levels"
    return None


def duration(system):
    d = system.get("duration") or {}
    units = d.get("units") or ""
    value = str(d.get("value") or "")
    if units in ("", "instantaneous"):
        return "Instantaneous" if units else ""
    return per_level(value, units) or (value + " " if value else "") + units


def save_text(system):
    save = system.get("save") or {}
    kind = {"fort": "Fortitude", "reflex": "Reflex", "will": "Will"}.get(save.get("type") or "", "")
    return (kind + " " + (save.get("descriptor") or "")).strip() if kind else "None"


def target(system):
    t = (system.get("target") or {}).get("value") or ""
    area = system.get("area") or {}
    if area.get("value"):
        return (str(area.get("value")) + " " + (area.get("units") or "") + " " + (area.get("shape") or "")).strip()
    return str(t)


def spell(item):
    s = item["system"]
    classes = [label + " " + str(s.get("level", 0)) for key, label in CLASSES if (s.get("allowedClasses") or {}).get(key)]
    activation = s.get("activation") or {}
    casting = ((str(activation.get("cost")) + " ") if activation.get("cost") else "") + (activation.get("type") or "")
    return entity("Spells", item["name"], text(s["description"]["value"]), "sf1Spell", {
        "Level": ", ".join(classes),
        "School": SCHOOLS.get(s.get("school"), s.get("school") or ""),
        "Casting Time": casting.replace("action", "standard action") if casting.endswith(" action") and casting.startswith("1 ") else casting,
        "Range": spell_range(s),
        "Targets": target(s),
        "Duration": duration(s),
        "Saving Throw": save_text(s),
        "Spell Resistance": "Yes" if s.get("sr") else "No",
    })


ABILITY_NAMES = {"str": "Str", "dex": "Dex", "con": "Con", "int": "Int", "wis": "Wis", "cha": "Cha",
                 "strength": "Str", "dexterity": "Dex", "constitution": "Con", "intelligence": "Int", "wisdom": "Wis", "charisma": "Cha"}


def ordinal(text):
    return int(re.match(r"\d+", text).group(0))


def prerequisites(wording, feat_names):
    """The prerequisites a wizard can check: abilities, skill ranks, base attack bonus, character level and other feats."""
    found = {"Min level": 0, "Min BAB": 0, "Ability minimums": [], "Rank minimums": [], "Feat prerequisites": []}
    for part in [p.strip() for p in wording.split(",")]:
        ability = re.fullmatch(r"(Str|Dex|Con|Int|Wis|Cha|Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) (\d+)", part)
        ranks = re.fullmatch(r"(" + "|".join(SKILLS.values()) + r") (\d+) ranks?", part)
        bab = re.fullmatch(r"[Bb]ase attack bonus \+(\d+)", part)
        level = re.fullmatch(r"[Cc]haracter level (\d+)\w\w", part)
        if ability:
            found["Ability minimums"].append(ABILITY_NAMES[ability.group(1).lower()] + " " + ability.group(2))
        elif ranks:
            found["Rank minimums"].append(ranks.group(1) + " " + ranks.group(2))
        elif bab:
            found["Min BAB"] = int(bab.group(1))
        elif level:
            found["Min level"] = int(level.group(1))
        elif part in feat_names:
            found["Feat prerequisites"].append(feat_names[part])
    return {k: ", ".join(v) if isinstance(v, list) else v for k, v in found.items()}


def feat(item, feat_names):
    s = item["system"]
    description = s["description"]["value"]
    found = re.search(r"Prerequisites?\s*</strong>\s*:?\s*(.*?)</p>", description, flags=re.S) or re.search(r"Prerequisites?:\s*</strong>\s*(.*?)</p>", description, flags=re.S)
    wording = text(found.group(1)).strip(" :.") if found else ""
    return entity("Feats", item["name"], text(description), "sf1Feat", {
        "Combat": "Yes" if (s.get("details") or {}).get("combat") else "No",
        "Prerequisites": wording,
        **prerequisites(wording, feat_names),
    })


def signed(n):
    return ("+" if n >= 0 else "") + str(n)


LINK_HEADING = r"@UUID\[[^\]]*\]\{([^}]*)\}"


def race_traits(description):
    """The race's own traits: the linked headings before its alternate traits."""
    before = re.split(r"Alternate (?:Racial|Species) Traits|Alternate Ability Adjustments", description)[0]
    return [name for name in re.findall(r"<h\d>\s*" + LINK_HEADING + r"\s*</h\d>", before)]


def race(item):
    s = item["system"]
    description = s["description"]["value"]
    parts = (s.get("abilityMods") or {}).get("parts") or []
    adjustments = ", ".join(("Any" if key == "any" else ABILITY_NAMES[key]) + " " + signed(n) for n, key in sorted(parts, key=lambda p: -p[0]))
    speed = re.search(r"land speed of (\d+) feet", description)
    traits = race_traits(description)
    return entity("Races", item["name"], text(description), "sf1Race", {
        "Size": (s.get("size") or "medium").capitalize(),
        "Speed": int(speed.group(1)) if speed else 30,
        "HP": int((s.get("hp") or {}).get("value") or 0),
        "Ability adjustments": adjustments,
        "Bonus feats": 1 if "Bonus Feat" in traits else 0,
        "Bonus skill ranks": 1 if "Skilled" in traits else 0,
        "Traits": ", ".join(traits),
    })


THEME_SKILLS = {"Scholar": "Life Science or Physical Science", "Themeless": "Any"}


def theme(item):
    s = item["system"]
    description = s["description"]["value"]
    features = []
    for heading in re.findall(r"<h2>(.*?)</h2>", description):
        found = re.search(r"(?:\{)?([^{}]*?)\s*\((\d+)\w\w\)\}?$", heading.strip())
        if found:
            features.append(str(int(found.group(2))) + ": " + found.group(1).strip().title())
    ability = (s.get("abilityMod") or {}).get("ability") or ""
    return entity("Themes", item["name"], text(description), "sf1Theme", {
        "Ability": "Any" if item["name"] == "Themeless" else ABILITY_NAMES.get(ability, ""),
        "Class skill": THEME_SKILLS.get(item["name"], SKILLS.get(s.get("skill"), "")),
        "Features": "; ".join(features),
    })


KEY_ABILITIES = {"Soldier": "Str, Dex"}

ARMOR_PROFICIENCIES = [("lgt", "light armor"), ("hvy", "heavy armor"), ("pwr", "powered armor"), ("shl", "shields")]

WEAPON_PROFICIENCIES = [("bmelee", "basic melee"), ("amelee", "advanced melee"), ("sarms", "small arms"), ("larms", "longarms"),
                        ("hweap", "heavy weapons"), ("snipe", "sniper weapons"), ("gren", "grenades"), ("spec", "special weapons")]


def class_features(description):
    """Each class feature with the levels it comes at, from the linked headings of the class's description."""
    parts = re.split(LINK_HEADING, description)
    levels = {}
    order = []
    for i in range(1, len(parts), 2):
        heading = re.fullmatch(r"(.*?) - (\d+)\w\w Level", parts[i].strip())
        if not heading:
            continue
        name = re.sub(r"\s*\((?:Ex|Su|Sp)\)", "", heading.group(1)).strip()
        name = re.sub(r"\s*\((?:Envoy|Mechanic|Mystic|Operative|Solarian|Soldier|Technomancer)\)$", "", name)
        start = int(heading.group(2))
        body = re.sub(r"<[^>]+>", " ", parts[i + 1])[:800]
        found = {start}
        for again in re.finditer(r"(?:[Aa]t|[Bb]eginning at) (\d+)\w\w level,? and every (\d+) levels? thereafter", body):
            if int(again.group(1)) >= start:
                found |= set(range(int(again.group(1)), 21, int(again.group(2))))
        for again in re.finditer(r"at (\d+)\w\w level, and you learn an additional (?:(?! at )[^.])*? every (\d+) levels thereafter", body):
            found |= set(range(int(again.group(1)) + int(again.group(2)), 21, int(again.group(2))))
        for again in re.finditer(r"and again at (\d+)\w\w level", body):
            found.add(int(again.group(1)))
        if name not in levels:
            order.append(name)
            levels[name] = set()
        levels[name] |= found
    return levels, order


def by_level(table, last):
    rows = []
    for level in range(1, 21):
        counts = (table or {}).get(str(level)) or {}
        values = [counts.get(str(n)) for n in range(0 if last == 0 else 1, 7)]
        values = [v for v in values if v is not None]
        if values:
            rows.append(str(level) + ": " + ", ".join(str(v) for v in values))
    return "; ".join(rows)


def character_class(item):
    s = item["system"]
    description = s["description"]["value"]
    levels, order = class_features(description)
    features = []
    for level in range(1, 21):
        names = [n for n in order if level in levels[n]]
        if names:
            features.append(str(level) + ": " + ", ".join(names))
    bonus_feats = sorted(set().union(*[levels[n] for n in order if n in ("Combat Feat", "Bonus Feat")]) or set())
    proficiencies = s.get("proficiencies") or {}
    armor_names = [label for key, label in ARMOR_PROFICIENCIES if (proficiencies.get("armor") or {}).get(key)]
    weapon_names = [label for key, label in WEAPON_PROFICIENCIES if (proficiencies.get("weapon") or {}).get(key)]
    caster = bool(s.get("isCaster"))
    return entity("Classes", item["name"], text(description), "sf1Class", {
        "HP": int((s.get("hp") or {}).get("value") or 0),
        "SP": int((s.get("sp") or {}).get("value") or 0),
        "Skill ranks": int((s.get("skillRanks") or {}).get("value") or 0),
        "Key ability": KEY_ABILITIES.get(item["name"], ABILITY_NAMES.get(s.get("kas") or "", "")),
        "BAB": "Full" if s.get("bab") == "full" else "Three quarters",
        "Fortitude": "Good" if s.get("fort") == "fast" else "Poor",
        "Reflex": "Good" if s.get("ref") == "fast" else "Poor",
        "Will": "Good" if s.get("will") == "fast" else "Poor",
        "Class skills": ", ".join(SKILLS[k] for k, v in sorted((s.get("csk") or {}).items(), key=lambda kv: SKILLS.get(kv[0], "")) if v and k in SKILLS),
        "Proficiencies": "; ".join(x for x in [", ".join(armor_names), ", ".join(weapon_names)] if x),
        "Spellcasting": ABILITY_NAMES.get(s.get("spellAbility") or "", "") if caster else "",
        "Spells known": by_level(s.get("spellsKnown"), 0) if caster else "",
        "Spells per day": by_level(s.get("spellsPerDay"), 1) if caster else "",
        "Features": "; ".join(features),
        "Bonus feat levels": ", ".join(str(n) for n in bonus_feats),
    })


SKILLS = {
    "acr": "Acrobatics", "ath": "Athletics", "blu": "Bluff", "com": "Computers", "cul": "Culture", "dip": "Diplomacy",
    "dis": "Disguise", "eng": "Engineering", "int": "Intimidate", "lsc": "Life Science", "med": "Medicine",
    "mys": "Mysticism", "per": "Perception", "phs": "Physical Science", "pil": "Piloting", "pro": "Profession",
    "sen": "Sense Motive", "sle": "Sleight of Hand", "ste": "Stealth", "sur": "Survival",
}

XP = {"1/8": 50, "1/6": 65, "1/4": 100, "1/3": 135, "1/2": 200, "1": 400, "2": 600, "3": 800, "4": 1200, "5": 1600,
      "6": 2400, "7": 3200, "8": 4800, "9": 6400, "10": 9600, "11": 12800, "12": 19200, "13": 25600, "14": 38400,
      "15": 51200, "16": 76800, "17": 102400, "18": 153600, "19": 204800, "20": 307200, "21": 409600, "22": 614400,
      "23": 819200, "24": 1228800, "25": 1638400}


def challenge(value):
    for fraction, number in (("1/8", 0.125), ("1/6", 1 / 6), ("1/4", 0.25), ("1/3", 1 / 3), ("1/2", 0.5)):
        if abs(float(value or 0) - number) < 0.01:
            return fraction
    return str(int(float(value or 0)))


def speed(attributes):
    sp = attributes.get("speed") or {}
    parts = [f"{sp['land']['base']} ft."] if (sp.get("land") or {}).get("base") else []
    for key, label in (("burrowing", "burrow"), ("climbing", "climb"), ("flying", "fly"), ("swimming", "swim")):
        if (sp.get(key) or {}).get("base"):
            parts.append(f"{label} {sp[key]['base']} ft.")
    return ", ".join(parts) or "0 ft."


def trait(traits, key):
    value = traits.get(key) or {}
    return ", ".join([*(v for v in value.get("value", []) if isinstance(v, str)), *([value["custom"]] if value.get("custom") else [])])


def creature_attack(weapon):
    s = weapon["system"]
    critical = (s.get("critical") or {}).get("effect") or ""
    return {"Name": weapon["name"], "Attack": int(s.get("attackBonus") or 0), "Damage": damage(s) + (f"; critical {critical}" if critical else "")}


def without_copies(weapons):
    """A creature's weapons without the gear copies Foundry keeps of an attack, which have no attack bonus."""
    attacking = {w["name"] for w in weapons if w["system"].get("attackBonus")}
    return [w for w in weapons if w["system"].get("attackBonus") or w["name"] not in attacking]


def creature(actor):
    s = actor["system"]
    d = s["details"]
    a = s["attributes"]
    t = s["traits"]
    cr = challenge(d.get("cr"))
    weapons = without_copies([i for i in actor.get("items", []) if i["type"] == "weapon"])
    abilities = [i for i in actor.get("items", []) if i["type"] == "feat"]
    skills = ", ".join(f"{SKILLS.get(k, k)} {signed(v.get('ranks', 0) + v.get('misc', 0))}" for k, v in s.get("skills", {}).items() if v.get("enabled"))
    gear = ", ".join(i["name"] for i in actor.get("items", []) if i["type"] not in ("weapon", "feat", "spell"))
    perception = s.get("skills", {}).get("per", {})
    return {
        "type": "Creature",
        "name": actor["name"],
        "description": text(d.get("biography", {}).get("value", "")),
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"creatureTable": {
            "Stats": {
                "CR": cr,
                "XP": XP.get(cr, 0),
                "Alignment": d.get("alignment") or "N",
                "Size": (t.get("size") or "medium").capitalize(),
                "Type": (d.get("type") or "") + (f" ({d['subtype']})" if d.get("subtype") else ""),
                "Initiative": int((a.get("init") or {}).get("value") or 0),
                "Perception": int(perception.get("ranks", 0) + perception.get("misc", 0)) if perception.get("enabled") else 0,
                "Senses": t.get("senses") or "",
            },
            "Defense": {
                "Max HP": int((a.get("hp") or {}).get("max") or 1),
                "HP": int((a.get("hp") or {}).get("max") or 1),
                "EAC": int((a.get("eac") or {}).get("base") or 10),
                "KAC": int((a.get("kac") or {}).get("base") or 10),
                "Fort": int((a.get("fort") or {}).get("base") or 0),
                "Ref": int((a.get("reflex") or {}).get("base") or 0),
                "Will": int((a.get("will") or {}).get("base") or 0),
                "Immunities": trait(t, "ci") + (", " if trait(t, "ci") and trait(t, "di") else "") + trait(t, "di"),
                "Weaknesses": trait(t, "dv"),
                "SR": int(t.get("sr") or 0),
            },
            "Offense": {"Speed": speed(a)},
            "Attacks": [creature_attack(w) for w in weapons if w["system"].get("actionType") == "mwak"],
            "Ranged attacks": [creature_attack(w) for w in weapons if w["system"].get("actionType") == "rwak"],
            "Statistics": {k.capitalize(): int((s["abilities"].get(k) or {}).get("base") or 0) for k in ("str", "dex", "con", "int", "wis", "cha")},
            "Notes": {
                "Skills": skills,
                "Languages": trait(t, "languages"),
                "Gear": gear,
                "Special abilities": "\n\n".join(f"**{i['name']}** " + text((i["system"].get("description") or {}).get("value", "")) for i in abilities),
                "Ecology": "; ".join(x for x in [d.get("environment"), d.get("organization")] if x),
            },
        }}}],
    }


def main():
    entities = []
    for item in items("equipment"):
        if item["type"] == "weapon":
            entities.append(weapon(item))
        elif item["type"] == "equipment" and item["system"].get("armor"):
            entities.append(armor(item))
        elif item["type"] in EQUIPMENT_KINDS:
            entities.append(equipment(item))
    entities += [spell(i) for i in items("spells")]
    feats = [i for i in items("feats") if i["type"] == "feat"]
    feat_names = {}
    for f in feats:
        feat_names[f["name"]] = f["name"]
        feat_names.setdefault(re.sub(r"\s*\(Combat\)$", "", f["name"]), f["name"])
    entities += [feat(i, feat_names) for i in feats]
    entities += [race(i) for i in items("races")]
    entities += [theme(i) for i in items("themes")]
    entities += [character_class(i) for i in items("classes")]
    for path in sorted((ITEMS / "alien-archives").glob("*.json")):
        actor = json.loads(path.read_text())
        if isinstance(actor, dict) and str(actor.get("system", {}).get("details", {}).get("source", "")).startswith("AA1"):
            entities.append(creature(actor))
    seen = set()
    unique = []
    for e in sorted(entities, key=lambda e: (e["type"], e["name"].lower())):
        if (e["type"], e["name"]) not in seen:
            seen.add((e["type"], e["name"]))
            unique.append(e)
    library = {
        "name": "Starfinder 1e core (OGL)",
        "description": "Races, themes, classes, weapons, armor, equipment, spells and feats from the Starfinder Roleplaying Game Core Rulebook and creatures from Starfinder Alien Archive, Open Game Content under the Open Game License v1.0a. Converted from the Foundry VTT Starfinder system (https://github.com/foundryvtt-starfinder/foundryvtt-starfinder). See the LICENSE file next to this library.",
        "url": "/systems/sf1e/sf1e.json",
        "gamemaster": "",
        "entities": unique,
    }
    Path(OUT).write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n")
    counts = {}
    for e in unique:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    print(counts)


main()
