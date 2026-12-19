import glob
import html
import json
import os
import re
import sys

SRC = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Fellowship"
PACKS = os.path.join(SRC, "src", "packs")
LANG = json.load(open(os.path.join(SRC, "lang", "en.json")))

STATS = {"blood": "Blood", "courage": "Courage", "grace": "Grace", "sense": "Sense", "wisdom": "Wisdom", "iron": "Iron", "doom": "Doom"}
THREAT_PACKS = ["barriers", "beasts", "elite", "hordes", "innocents", "organizations", "scourges", "titans"]
THREAT_TYPES = {"Barrier", "Beast", "Horde", "Innocent", "Machine", "Organization", "Scourge", "Titan"}
SLOTS = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth"]
REBELLION_GEAR_FOLDER = "Os6PJSvQlU3hpjK1"


def lang(key):
    node = LANG
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return key.split(".")[-2]
        node = node[part]
    return node


def text(raw):
    s = raw or ""
    s = re.sub(r"@UUID\[[^\]]*\]\{([^}]*)\}", r"\1", s)
    s = re.sub(r"@UUID\[[^\]]*\]", "", s)
    s = re.sub(r"<span class=\"Apple-converted-space\">[^<]*</span>", " ", s)
    s = re.sub(r"<h[1-6][^>]*>(.*?)</h[1-6]>", lambda m: "\n\n**" + re.sub(r"<[^>]+>", "", m.group(1)).strip() + "**\n\n", s, flags=re.S)
    s = re.sub(r"<(strong|b)>\s*(.*?)\s*</(strong|b)>", lambda m: "**" + m.group(2) + "** " if m.group(2).strip() else "", s, flags=re.S)
    s = re.sub(r"<(em|i)>\s*(.*?)\s*</(em|i)>", lambda m: "*" + m.group(2) + "* " if m.group(2).strip() else "", s, flags=re.S)
    s = re.sub(r"<li[^>]*>", "\n- ", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</p>|</div>|</ul>|</ol>", "\n\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace(" ", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" +([.,;:!?)])", r"\1", s)
    s = re.sub(r"\*\* +\*\*", " ", s)
    s = "\n".join(line.strip() for line in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def title(name):
    name = re.sub(r"^THE ", "", name.strip())
    return " ".join(w.capitalize() if w.isupper() else w for w in name.split())


def entity(type_, name, description, implementation):
    return {
        "type": type_,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": implementation}],
    }


def load(path):
    return json.load(open(path))


def pack_files(pack, prefix):
    return sorted(glob.glob(os.path.join(PACKS, pack, prefix + "_*.json")))


def folders(pack):
    return {load(f)["_id"]: load(f)["name"] for f in pack_files(pack, "folders")}


def book_of(pack):
    return "In Rebellion" if pack.startswith("in-rebellion") else "Fellowship"


def move_text(system):
    parts = [text(system.get("description"))]
    results = system.get("moveResults") or {}
    for key, band in [("success", "10+"), ("partial", "7-9"), ("failure", "6-")]:
        value = text((results.get(key) or {}).get("value"))
        if value:
            parts.append("**" + band + ":** " + value)
    return "\n\n".join(p for p in parts if p)


def pack_owner(pack):
    for prefix in ("playbook", "fellowship-pbta.destiny"):
        files = pack_files(pack, prefix)
        if files:
            return title(load(files[0])["name"])
    return ""


def move_kind(pack, item, folder_names):
    if pack == "basic-moves":
        return "Basic"
    if pack == "bond-moves":
        return "Bond"
    if pack in ("special-moves", "other-moves"):
        return "Special"
    if pack == "fellowship-moves":
        return "Fellowship"
    if pack == "overlord-moves":
        return "Overlord " + (item["system"].get("moveType") or "basic").lower()
    if pack_files(pack, "fellowship-pbta.destiny"):
        return "Destiny"
    folder = folder_names.get(item.get("folder") or "", "")
    return "Core" if "CORE" in folder.upper() else "Custom"


def moves():
    for pack in sorted(os.listdir(PACKS)):
        folder_names = folders(pack)
        owner = "" if pack in ("basic-moves", "bond-moves", "special-moves", "other-moves", "fellowship-moves") else ("Overlord" if pack == "overlord-moves" else pack_owner(pack))
        for f in pack_files(pack, "move") + pack_files(pack, "npcMove"):
            item = load(f)
            system = item["system"]
            yield entity("Moves", title(item["name"]), move_text(system), {
                "fellowshipMoveStats": {"Stats": {
                    "Kind": move_kind(pack, item, folder_names),
                    "Source": owner,
                    "Stat": STATS.get((system.get("rollType") or "").lower(), ""),
                    "Book": book_of(pack),
                }}
            })


def gear_sources():
    sources = {}
    for pack in sorted(os.listdir(PACKS)):
        owner = pack_owner(pack)
        if not owner:
            continue
        for f in pack_files(pack, "playbook") + pack_files(pack, "fellowship-pbta.destiny"):
            raw = open(f).read()
            for gid in re.findall(r"fellowship-pbta\.gear\.Item\.([A-Za-z0-9]+)", raw):
                sources.setdefault(gid, [])
                if owner not in sources[gid]:
                    sources[gid].append(owner)
    return sources


def tags_of(system):
    try:
        tags = json.loads(system.get("tags") or "[]")
    except json.JSONDecodeError:
        return ""
    return ", ".join(lang(t["value"]) if t["value"].startswith("FELLOWSHIP.") else t["value"] for t in tags)


def gear():
    sources = gear_sources()
    for pack, owner in [("gear", None), ("overlord-gear", "Overlord")]:
        for f in pack_files(pack, "equipment"):
            item = load(f)
            system = item["system"]
            rebellion = item.get("folder") == REBELLION_GEAR_FOLDER
            yield entity("Gear", item["name"].strip(), text(system.get("description")), {
                "fellowshipGearStats": {"Stats": {
                    "Tags": tags_of(system),
                    "Uses": int(system.get("uses") or 0),
                    "Source": owner or ", ".join(sources.get(item["_id"], [])),
                    "Book": "In Rebellion" if rebellion else "Fellowship",
                }}
            })


def companions():
    for pack in sorted(os.listdir(PACKS)):
        owner = pack_owner(pack)
        for f in pack_files(pack, "fellowship-pbta.companion"):
            item = load(f)
            system = item["system"]
            stats = ", ".join(s["name"] for s in system.get("stats", []))
            yield entity("Companions", title(item["name"]), text(system.get("typeDescription")), {
                "fellowshipCompanionStats": {"Stats": {
                    "Playbook": owner,
                    "Stats": stats,
                    "Book": book_of(pack),
                }}
            })


def playbooks():
    for pack in sorted(os.listdir(PACKS)):
        for f in pack_files(pack, "playbook"):
            item = load(f)
            system = item["system"]
            attrs = system.get("attributes", {})
            looks = []
            for key in ("lookOne", "lookTwo", "lookThree", "lookFour"):
                choices = [c["value"] for c in (attrs.get(key) or {}).get("choices", [])]
                if choices:
                    looks.append(", ".join(choices))
            agendas = [text(c["value"]) for c in (attrs.get("fourthAgenda") or {}).get("choices", [])]
            stats = system.get("stats", {})
            lead = [STATS[k] for k, v in stats.items() if v.get("value") == 2]
            special = "Iron" if (attrs.get("statsVisibility") or {}).get("options", {}).get("5", {}).get("value") else ("Doom" if lead == ["Doom"] else "None")
            yield entity("Playbooks", title(item["name"]), text(system.get("description")), {
                "fellowshipPlaybookStats": {"Stats": {
                    "Stats": system.get("statsDetail") or "",
                    "Lead stat": lead[0] if lead else "",
                    "Playbook stat": special,
                    "Looks": "\n".join(looks),
                    "Fourth agendas": "\n".join(agendas),
                    "Book": book_of(pack),
                }}
            })


def destinies():
    for pack in sorted(os.listdir(PACKS)):
        for f in pack_files(pack, "fellowship-pbta.destiny"):
            item = load(f)
            system = item["system"]
            description = text(system.get("description"))
            requirement = ""
            m = re.search(r"\*\*REQUIREMENTS\*\*\s*(.*?)\n\n", description + "\n\n", re.S)
            if m:
                requirement = m.group(1).strip()
            advancements = "\n".join("- " + text(a.get("name")) for a in system.get("advancements", []))
            yield entity("Destinies", title(item["name"]), description, {
                "fellowshipDestinyStats": {"Stats": {
                    "Requirements": requirement,
                    "Advancements": advancements,
                    "Book": book_of(pack),
                }}
            })


def threat_harm(effects):
    joined = " ".join(effects).lower()
    if "takes two damage" in joined or "take two damage" in joined:
        return 2
    return 1


def threats():
    for pack in THREAT_PACKS:
        for f in pack_files(pack, "npc"):
            item = load(f)
            system = item["system"]
            attrs = system.get("attributes", {})
            kind = (attrs.get("threatType") or {}).get("value") or "Other"
            kind = kind if kind in THREAT_TYPES else "Other"
            stats = [i for i in item.get("items", []) if i["type"] == "fellowship-pbta.stat"]
            slots = {}
            effects = []
            for slot, stat in zip(SLOTS, stats):
                effect = text(stat["system"].get("description"))
                effects.append(effect)
                slots[slot] = {"Name": stat["name"].strip(), "Effect": effect}
            description = text(system.get("details", {}).get("biography", {}).get("value"))
            threat = {
                "Type": kind,
                "Subtype": (attrs.get("threatSubtype") or {}).get("value") or "",
                "Source of Power": bool((attrs.get("isSourcePower") or {}).get("value")),
                "Secret": bool((attrs.get("isSecret") or {}).get("value")),
            }
            harm = threat_harm(effects)
            if harm != 1:
                threat["Harm"] = harm
            yield entity("Creature", item["name"].strip(), description, {
                "threatTable": {
                    "Threat": threat,
                    "Truths": slots,
                    "Notes": {"Description": description},
                }
            })


entities = list(playbooks()) + list(destinies()) + list(moves()) + list(gear()) + list(companions()) + list(threats())
library = {
    "name": "Fellowship 2e",
    "description": "Playbooks, destinies, moves, gear, companions and threats from Fellowship 2nd Edition and Fellowship Book 3: In Rebellion by Vel Mini (Liberi Gothica Games), licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Converted from the unofficial Fellowship 2E Foundry module data (https://github.com/philote/fellowship-pbta); this library is shared under the same licence.",
    "url": "/systems/fellowship/fellowship.json",
    "gamemaster": "",
    "entities": entities,
}
with open(OUT, "w") as out:
    json.dump(library, out, indent=1, ensure_ascii=False)
    out.write("\n")
print(len(entities), "entries")
