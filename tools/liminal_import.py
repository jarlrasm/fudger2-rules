"""Builds the Liminal Horror library from the game's open SRD.

Goblin Archives publishes the Liminal Horror System Reference Document v3.0
(2025-08-02) under Creative Commons Attribution 4.0 International, all on one
page at https://liminalhorrorrpg.com/srd-one-page/. This reads a saved copy of
that page and writes equipment, Rituals, Fallout, Conditions, Resonant
Artifacts, backgrounds and archetypes, item tags, and the open-licence Horrors
and example NPCs.

    curl -sL -o srd.html https://liminalhorrorrpg.com/srd-one-page/
    python3 -I tools/liminal_import.py srd.html systems/liminal/liminal.json
"""

import html
import json
import re
import sys
from html.parser import HTMLParser

SOURCE = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "LiminalHorror"


class Blocks(HTMLParser):
    """Flattens the page into (tag, text) blocks: headings, paragraphs and list items.

    Bold text is wrapped in ** so labels such as STR or Activation can be found;
    line breaks are kept as newlines."""

    BLOCK = {"h1", "h2", "h3", "h4", "p", "li"}

    def __init__(self):
        super().__init__()
        self.blocks = []
        self.stack = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg", "nav"):
            self.skip += 1
        elif tag in self.BLOCK:
            if self.stack:
                self.close()
            self.stack.append([tag, ""])
        elif tag == "br" and self.stack:
            self.stack[-1][1] += "\n"
        elif tag == "strong" and self.stack:
            self.stack[-1][1] += "**"

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg", "nav"):
            self.skip = max(0, self.skip - 1)
        elif tag == "strong" and self.stack:
            self.stack[-1][1] += "**"
        elif tag in self.BLOCK and self.stack and self.stack[-1][0] == tag:
            self.close()

    def handle_data(self, data):
        if self.stack and not self.skip:
            self.stack[-1][1] += data

    def close(self):
        tag, text = self.stack.pop()
        lines = [re.sub(r"\s+", " ", line).strip() for line in html.unescape(text).split("\n")]
        text = "\n".join(line for line in lines if line.replace("*", "").strip())
        text = text.replace("****", "")
        if text.replace("*", "").strip():
            self.blocks.append((tag, text))


def plain(text):
    return re.sub(r"\s+", " ", text.replace("**", "")).strip()


def section(blocks, start, end):
    """The blocks after the heading whose text is `start`, up to the heading `end`."""
    out, inside = [], False
    for tag, text in blocks:
        if tag.startswith("h") and plain(text).upper() == start.upper():
            inside = True
            continue
        if inside and tag.startswith("h") and plain(text).upper() == end.upper():
            break
        if inside:
            out.append((tag, text))
    return out


def entity(kind, name, description, ruleset, stats):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: stats}}],
    }


def label_split(text):
    """'**Name**: text' or '**Name.** text' into (name, text)."""
    m = re.match(r"\*\*(.+?)\*\*\s*[:.]?\s*(.*)", text, re.S)
    if m:
        name = m.group(1).strip().rstrip(":.").strip()
        return name, plain(m.group(2)).lstrip(":. ").strip()
    m = re.match(r"([^:]+):\s*(.*)", plain(text))
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return plain(text), ""


def title(name):
    small = {"of", "the", "and", "a", "an", "to", "in", "on"}
    words = name.lower().split()
    return " ".join(w if i and w in small else w[:1].upper() + w[1:] for i, w in enumerate(words))


# ---------- Equipment ----------

KINDS = {
    "Protection": "Protection",
    "Weapons": "Weapon",
    "Explosives": "Explosive",
    "Pharmaceuticals": "Pharmaceutical",
    "Investigator Gear": "Gear",
}

RANGED = ("pistol", "rifle", "shotgun", "sniper")


def item_stats(name, inner, cost, kind):
    stats = {"Kind": kind}
    tags = []
    for part in [p.strip() for p in inner.split(",")] if inner else []:
        low = part.lower()
        if m := re.fullmatch(r"\+(\d) armor", low):
            stats["Armor"] = int(m.group(1))
        elif m := re.fullmatch(r"\+(\d) stability", low):
            stats["Stability"] = int(m.group(1))
        elif low == "bulky":
            stats["Bulky"] = True
        elif part:
            tags.append(part)
    damage = re.match(r"(d\d+)\b", inner or "")
    if kind in ("Weapon", "Explosive") and damage:
        stats["Damage"] = damage.group(1)
        rest = (inner[len(damage.group(1)):]).strip(" ,")
        tags = [t for t in [p.strip() for p in rest.split(",")] if t and t.lower() != "bulky"]
    if tags:
        stats["Tags"] = ", ".join(tags)
    if kind == "Weapon":
        stats["Use"] = "Ranged" if any(w in name.lower() for w in RANGED) else "Melee"
    elif kind == "Explosive" and "Damage" in stats:
        stats["Use"] = "Thrown"
    if cost:
        stats["Cost"] = cost
    return stats


def items(blocks):
    out = []
    kind = None
    for tag, text in section(blocks, "EQUIPMENT", "ENCOUNTER PROCEDURES"):
        if tag == "p" and plain(text) in KINDS:
            kind = KINDS[plain(text)]
            continue
        if tag != "li" or not kind:
            continue
        line = plain(text)
        m = re.match(r"(.+?)\s*(?:\((.*)\))?\s*(\$[\d,]+)?\s*$", line)
        name, inner, cost = m.group(1).strip(), m.group(2), (m.group(3) or "").strip()
        inner = (inner or "").strip()
        if name.startswith("Hand Weapons:"):
            names = [n.strip() for n in name.split(":", 1)[1].split(",")]
        else:
            names = [name]
        for n in names:
            out.append(entity("Items", n, line, "lhItem", {"Stats": item_stats(n, inner, cost, kind)}))
    return out


# ---------- Rituals, Fallout, Conditions, tags ----------


def rituals(blocks):
    out, seen = [], set()
    part = section(blocks, "RITUALS", "CREATING HORRORS")
    started = False
    for tag, text in part:
        if tag == "p" and "Open license Rituals" in text:
            started = True
            continue
        if not started or tag != "li":
            continue
        name, effect = label_split(text)
        if name in seen:
            name = name + " (minor)"
        seen.add(name)
        stats = {"Cost": "d6"}
        if "blood instead of Stress" in effect:
            stats["Cost"] = "Blood"
        out.append(entity("Rituals", name, effect, "lhRitual", {"Stats": stats}))
    return out


def fallout(blocks):
    out = []
    for tag, text in section(blocks, "GENERAL FALLOUT", "RITUALS"):
        if tag == "li":
            name, effect = label_split(text)
            out.append(entity("Fallout", name, effect, "lhFallout", {"Stats": {"Source": "General"}}))
    return out


def conditions(blocks):
    out = []
    for tag, text in section(blocks, "CONDITIONS", "ITEM TAGS"):
        if tag == "li":
            name, effect = label_split(text)
            out.append(entity("Conditions", name, effect, "lhCondition", {"Stats": {"Instances": 1}}))
    return out


def item_tags(blocks):
    out = []
    for tag, text in section(blocks, "TAGS", "WHISPER CARDS (THE MALL)"):
        if tag == "li":
            name, effect = label_split(text)
            out.append({"type": "Item Tags", "name": name, "description": effect, "images": {}, "rulesets": []})
    return out


def artifacts(blocks):
    out, current = [], None
    for tag, text in section(blocks, "EXAMPLE RESONANT ARTIFACTS", "NPCs"):
        if tag == "p" and re.match(r"\*\*[A-Z][A-Z \-']+\*\*", text):
            lines = text.split("\n")
            current = {"name": title(plain(lines[0])), "description": plain(" ".join(lines[1:])), "Activation": "", "Effect": ""}
            out.append(current)
        elif tag == "li" and current:
            name, effect = label_split(text)
            if name in ("Activation", "Effect"):
                current[name] = effect
    return [
        entity("Resonant Artifacts", a["name"], a["description"], "lhArtifact", {"Stats": {"Activation": a["Activation"], "Effect": a["Effect"]}})
        for a in out
    ]


def backgrounds(blocks):
    out = []
    for tag, text in section(blocks, "BACKGROUNDS", "ARCHETYPES"):
        if tag == "li":
            name, gear = label_split(text)
            out.append(entity("Backgrounds", name, "Starting gear: " + gear.rstrip(", "), "lhBackground", {"Stats": {"Kind": "Background", "Gear": gear.rstrip(", ")}}))
    for tag, text in section(blocks, "ARCHETYPES", "CREATING AN INVESTIGATOR PROCEDURE"):
        if tag == "li":
            name, rest = label_split(text)
            story, _, gear = rest.partition("Take:")
            out.append(entity("Backgrounds", name, story.strip(), "lhBackground", {"Stats": {"Kind": "Archetype", "Gear": gear.strip().rstrip(".")}}))
    return out


# ---------- Horrors ----------

GROUPS = {
    "Grunt": "Template", "Brute": "Template", "Ghoul": "Template", "Tyrant": "Template",
    "Bureau Agent": "The Bureau", "Bureau Operator": "The Bureau", "Bureau Sonorous": "The Bureau",
    "Panopticon Analyst": "Panopticon", "Panopticon Junior Executive": "Panopticon", "Panopticon Upper Management": "Panopticon",
    "Company Man": "Greater horror", "Drone": "Lesser horror", "Cultist": "Ritual user", "Pact Warlock": "Ritual user",
    "Ritualist": "Ritual user", "Practitioner": "Ritual user", "Fading": "Dead God", "Mother": "Greater horror",
}

NPCS = {"Cathy Law", "Trem", "Roger Castle", "Sam Hansen", "William Emmerson"}

STAT = r"\**{}\**\s*:?\s*\**\s*:?\s*(\d+)"


def stat(text, name):
    m = re.search(STAT.format(name), text, re.I)
    return int(m.group(1)) if m else None


def attacks(line):
    """'Bite (d6), Scratch (d6), or Projectile Vomit' into attack rows."""
    rows = []
    for m in re.finditer(r"([A-Za-z’'][A-Za-z’' \-/]*?)\s*\(([^)]*)\)", line):
        name = re.sub(r"^(or|and)\s+", "", m.group(1).strip(" ,"), flags=re.I).strip()
        inner = m.group(2)
        die = re.search(r"\b[db](\d+)", inner)
        if not die:
            continue
        harm = "Stress" if "stress" in inner.lower() else "Damage"
        tags = re.sub(r"^\s*[db]\d+(\s*[-+]\s*d\d+)?\s*(stress)?", "", inner, flags=re.I).strip(" ,")
        row = {"Name": name or "Attack", "Die": "d" + die.group(1), "Harm": harm}
        if tags:
            row["Tags"] = tags
        rows.append(row)
    m = re.search(r"Attack:\s*(d\d+)", line)
    if not rows and m:
        rows.append({"Name": line.split(":")[0].strip(), "Die": m.group(1), "Harm": "Damage"})
    return rows


def creature_name(text, heading):
    first = text.split("\n")[0]
    if not re.search(r"\bSTR\b", first) and first.startswith("**"):
        return title(plain(first).rstrip(":"))
    return title(heading.rstrip(":"))


def horrors(blocks):
    part = section(blocks, "BASIC HORROR TEMPLATES", "SPECIAL ABILITIES")
    part += section(blocks, "EXAMPLE NPCs", "FACTIONS")
    found, heading, current = [], "", None
    skip_heading = {"DEAD GODS", "HORRORS WITH AN OPEN LICENSE"}
    for tag, text in part:
        if tag.startswith("h"):
            heading = plain(text)
            current = None
            continue
        if heading.upper() in skip_heading:
            continue
        if tag == "p" and stat(text, "STR") is not None and stat(text, "HP") is not None:
            lines = text.split("\n")
            name = creature_name(text, heading)
            if name.upper() == "WITCHES":
                name = "Practitioner"
            name = {"Orcs": "ORC", "Sonorous": "Bureau Sonorous", "O.r.c. Priest": "ORC Priest", "Ritualists": "Ritualist", "Cultist": "Cultist", "Puppets": "Puppet", "Shades": "Shade", "Ghosts": "Ghost", "Gremlins": "Gremlin", "Dark Ones": "Dark One", "Dissonant Artifacts": "Dissonant Artifact", "Frog-men": "Frog-Man", "Goloch": "Goloch"}.get(name, name)
            hp_index = max(i for i, l in enumerate(lines) if re.search(r"\bHP\b", l))
            str_index = min(i for i, l in enumerate(lines) if re.search(r"\bSTR\b", l))
            intro = [plain(l) for l in lines[1:str_index]] if not re.search(r"\bSTR\b", lines[0]) else []
            hp_line = plain(lines[hp_index])
            tail = re.sub(r".*\bHP\b\s*:?\s*\d+\s*(Armor\s*:?\s*\d+)?\s*(Stability\s*:?\s*\d+)?,?", "", hp_line).strip()
            after = [plain(l) for l in lines[hp_index + 1:]]
            attack_lines = [tail] if tail else after[:1]
            intro += after if tail else after[1:]
            current = {
                "name": name,
                "STR": stat(text, "STR"), "DEX": stat(text, "DEX"), "CTRL": stat(text, "CTRL"),
                "HP": stat(text, "HP"), "Armor": stat(text, "Armor") or 0, "Stability": stat(text, "Stability") or 0,
                "attack_text": " ".join(attack_lines), "abilities": [], "lore": list(intro), "critical": "",
            }
            found.append(current)
            continue
        if current is None:
            continue
        if tag == "li":
            name, effect = label_split(text)
            line = plain(text)
            if not current["attack_text"] and not current["abilities"] and not effect and "(" in line:
                current["attack_text"] = line
                continue
            if name.lower().startswith("critical damage"):
                current["critical"] = effect
            current["abilities"].append("- " + line)
        elif tag == "p":
            line = plain(text)
            if line.upper().startswith("FALLOUT:") or line.upper().startswith("CREEPING FALLOUT"):
                current = None
                continue
            if re.fullmatch(r"[A-Z0-9 .&\-]+", line) or line in ("Variants", "VARIANTS"):
                current["abilities"].append(title(line) + ":")
                continue
            head = text.split("\n")[0]
            if "\n" in text and re.fullmatch(r"\*\*[A-Z0-9 .&\-]+\*\*", head):
                current["abilities"].append(title(plain(head)) + ": " + plain(" ".join(text.split("\n")[1:])))
                continue
            current["lore"].append(line)
    out = []
    for c in found:
        if c["name"] in ("Possessed Appendage",):
            continue
        rows = attacks(c["attack_text"])
        lore = " ".join(c["lore"]).strip()
        bullets = list(c["abilities"])
        if not rows and c["attack_text"]:
            bullets.insert(0, "- Attacks: " + c["attack_text"])
        if not lore and bullets:
            lore = bullets[0][2:]
        group = GROUPS.get(c["name"], "NPC" if c["name"] in NPCS else "Horror")
        stats = {"STR": c["STR"] or 10, "DEX": c["DEX"] or 10, "CTRL": c["CTRL"] or 10, "HP": c["HP"], "Armor": c["Armor"], "Stability": c["Stability"], "Group": group}
        data = {
            "Stats": stats,
            "Horror Attacks": rows,
            "Abilities": {"Abilities": "\n".join(bullets), "On Critical Damage": c["critical"]},
        }
        out.append(entity("Creature", c["name"], lore, "lhHorror", data))
    return out


def main():
    parser = Blocks()
    parser.feed(open(SOURCE, encoding="utf-8").read())
    blocks = parser.blocks
    entities = items(blocks) + rituals(blocks) + fallout(blocks) + conditions(blocks) + artifacts(blocks) + backgrounds(blocks) + item_tags(blocks) + horrors(blocks)
    library = {
        "name": "Liminal Horror SRD",
        "description": "Equipment, Rituals, Fallout, Conditions, Resonant Artifacts, backgrounds, archetypes, item tags, Horrors and example NPCs from the Liminal Horror System Reference Document v3.0 by Goblin Archives LLC (https://liminalhorrorrpg.com/srd/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Converted into Fudger library items; see LICENSE-liminal.md for the changes.",
        "url": "/systems/liminal/liminal.json",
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


main()
