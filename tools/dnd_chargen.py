import json
import re
import sys

SKILLS = [
    "Acrobatics", "Animal Handling", "Arcana", "Athletics", "Deception", "History", "Insight",
    "Intimidation", "Investigation", "Medicine", "Nature", "Perception", "Performance",
    "Persuasion", "Religion", "Sleight of Hand", "Stealth", "Survival",
]

GEAR_TYPES = ["Melee weapons", "Ranged weapons", "Armour", "Other items"]


def squashed(text):
    return re.sub(r"[^a-z']", "", text.lower())


def skill_named(text):
    return next((s for s in SKILLS if squashed(s) == squashed(text)), None)


def skill_choices(line):
    found = re.search(r"Choose any (\d+)", line)
    if found:
        return int(found.group(1)), ""
    found = re.search(r"Choose (\d+): (.*)", line)
    if not found:
        return 0, ""
    parts = re.split(r",\s*(?:or\s+)?|\s+or\s+", found.group(2).strip().rstrip("."))
    names = [skill_named(p) for p in parts if p.strip()]
    return int(found.group(1)), ", ".join(n for n in names if n)


def gear_names(entities):
    return {squashed(e["name"]): e["name"] for e in entities if e["type"] in GEAR_TYPES}


def gear_item(text, known):
    found = re.match(r"(\d+)\s+(.*)", text.strip())
    count, name = (int(found.group(1)), found.group(2)) if found else (1, text.strip())
    name = re.sub(r"\s*\(.*\)$", "", name)
    for candidate in [name, re.sub(r"es$", "", name), re.sub(r"s$", "", name)]:
        if squashed(candidate) in known:
            return [known[squashed(candidate)]] * min(count, 1)
    return []


def equipment_options(text, known):
    options = {}
    for letter, body in re.findall(r"\(([ABC])\)\s*(.*?)(?=;?\s*(?:or\s+)?\([ABC]\)|$)", text):
        body = body.strip().rstrip(";").strip()
        gold = re.search(r"(\d+)\s*GP\s*$", body)
        items = re.sub(r",?\s*(?:and\s+)?\d+\s*GP\s*$", "", body).strip()
        names = [] if re.fullmatch(r"\d+\s*GP", body) else [n for part in re.split(r",\s*(?:and\s+)?", items) if part for n in gear_item(part, known)]
        options[letter] = {
            "items": ", ".join(dict.fromkeys(names)),
            "gold": int(gold.group(1)) if gold else 0,
            "text": re.sub(r"\s+", " ", body),
        }
    return options


def level_table(line):
    return ", ".join(f"{level}:{value}" for level, value in re.findall(r"level (\d+): (\d+)", line))


def feature_line(features, suffix, prefix):
    for feature in features:
        if feature["Name"].endswith(suffix):
            for line in feature["Description"].split("\n"):
                if line.startswith(prefix):
                    return line
    return ""


def add_class(stats, known):
    features = stats.get("Features", [])
    count, options = skill_choices(feature_line(features, "Traits", "Skill Proficiencies"))
    stats["Skill choices"] = count
    stats["Skill options"] = options
    equipment = equipment_options(feature_line(features, "Traits", "Starting Equipment"), known)
    for letter in "ABC":
        option = equipment.get(letter, {"items": "", "gold": 0, "text": ""})
        stats[f"Equipment {letter}"] = option["items"]
        stats[f"Gold {letter}"] = option["gold"]
        stats[f"Equipment {letter} text"] = option["text"]
    stats["Cantrips"] = level_table(feature_line(features, "Features Table", "Cantrips"))
    stats["Prepared spells"] = level_table(feature_line(features, "Features Table", "Prepared Spells"))


def add_background(stats, description, known):
    line = next((l for l in description.split("\n") if l.startswith("Equipment:")), "")
    equipment = equipment_options(line.replace("*", ""), known)
    for letter in "AB":
        option = equipment.get(letter, {"items": "", "gold": 0, "text": ""})
        stats[f"Equipment {letter}"] = option["items"]
        stats[f"Gold {letter}"] = option["gold"]
        stats[f"Equipment {letter} text"] = option["text"]


def spell_classes(description):
    found = re.match(r"\*[^*]*\(([^)]*)\)\*", description)
    return found.group(1) if found else ""


def add_chargen(entities):
    known = gear_names(entities)
    for entity in entities:
        for ruleset in entity.get("rulesets", []):
            implementation = ruleset.get("implementation", {})
            if "classStats" in implementation:
                add_class(implementation["classStats"]["Stats"], known)
            if "backgroundStats" in implementation:
                add_background(implementation["backgroundStats"]["Stats"], entity.get("description", ""), known)
            if "spellStats" in implementation:
                implementation["spellStats"]["Stats"]["Classes"] = spell_classes(entity.get("description", ""))
    return entities


if __name__ == "__main__":
    path = sys.argv[1]
    library = json.load(open(path))
    library["entities"] = add_chargen(library["entities"])
    json.dump(library, open(path, "w"), ensure_ascii=False)
