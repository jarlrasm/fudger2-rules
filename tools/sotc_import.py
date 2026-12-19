"""Builds systems/sotc/sotc.json from the Spirit of the Century SRD.

    curl -sL -o sotc-srd.html https://fate-srd.com/downloads/fate-3/sotc-srd.html
    python3 -I tools/sotc_import.py sotc-srd.html systems/sotc/sotc.json

Takes every stunt of the Stunts chapter (chapter 6), with its skill, its
thematic group, its prerequisites and whether it costs a fate point. The SRD
says the whole document is Open Game Content under the OGL 1.0a, with the stunt
names used by permission of the authors. The "<quote>" and "<Example>"
placeholders of the SRD are left out.
"""

import html
import json
import re
import sys
from html.parser import HTMLParser

SOURCE = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Spirit of the Century"

SKILLS = ["Academics", "Alertness", "Art", "Athletics", "Burglary", "Contacting", "Deceit", "Drive", "Empathy", "Endurance",
          "Engineering", "Fists", "Gambling", "Guns", "Intimidation", "Investigation", "Leadership", "Might", "Mysteries", "Pilot",
          "Rapport", "Resolve", "Resources", "Science", "Sleight of Hand", "Stealth", "Survival", "Weapons"]


class Blocks(HTMLParser):
    """Turns the page into a list of (tag, text) blocks: headings, paragraphs, list items and table cells."""

    WANTED = {"h1", "h2", "h3", "h4", "h5", "p", "li", "dt", "dd", "td", "th"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag in self.WANTED:
            self.stack.append([tag, ""])

    def handle_endtag(self, tag):
        if tag in self.WANTED and self.stack and self.stack[-1][0] == tag:
            name, text = self.stack.pop()
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                if self.stack:
                    self.stack[-1][1] += " " + text
                else:
                    self.blocks.append((name, text))

    def handle_data(self, data):
        if self.stack:
            self.stack[-1][1] += data


def clean(text):
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", " - ").replace(" ", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"\s+([.,;:])", r"\1", text)


def heading(text):
    return clean(re.sub(r"^[0-9.]+\s*", "", text.replace("✪", "")))


parser = Blocks()
parser.feed(open(SOURCE, encoding="utf-8").read())
blocks = parser.blocks

start = next(i for i, (tag, text) in enumerate(blocks) if tag == "h1" and heading(text) == "Stunts")
end = next(i for i, (tag, text) in enumerate(blocks) if tag == "h1" and i > start)

entities = []
skill = ""
group = ""
current = None


def finish():
    if current is None:
        return
    paragraphs = [p for p in current["text"] if p not in ("<quote>", "<Example>", "<Examples>")]
    requires = ""
    if paragraphs and re.match(r"Requires\b", paragraphs[0]):
        requires = re.sub(r"^Requires:?\s*", "", paragraphs[0]).rstrip(".")
        requires = requires[0].upper() + requires[1:] if requires else ""
    if not paragraphs:
        raise SystemExit("stunt without text: " + current["name"])
    description = "\n\n".join(paragraphs)
    entities.append({
        "type": "Stunts",
        "name": current["name"],
        "description": description + "\n\nA stunt from the Spirit of the Century SRD.",
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"sotcStuntStats": {"Stats": {
            "Skill": current["skill"],
            "Group": current["group"],
            "Requires": requires,
            "Costs": "Fate point" if re.search(r"spend(s|ing)? (a|one|two|half)\b[^.]{0,40}fate points?|costs? (a|one) fate point|fate point (is spent|to activate)|for a fate point|pays? a fate point|must pay a fate point", description, re.I) else "Free"
        }}}}]
    })


for tag, raw in blocks[start + 1:end]:
    text = clean(raw)
    if tag == "h2":
        finish()
        current = None
        skill = heading(raw)
        group = ""
        if skill not in SKILLS:
            if skill != "What Stunts Do":
                raise SystemExit("unknown skill section: " + skill)
            skill = ""
    elif tag == "h3":
        finish()
        current = None
        group = heading(raw)
    elif tag in ("h4", "h5"):
        finish()
        current = None
        title = heading(raw)
        m = re.match(r"(.+?)\s*\[([A-Za-z ]+)\]\s*$", title)
        if m and skill:
            name = m.group(1).strip()
            entities_skill = m.group(2).strip()
            if entities_skill not in SKILLS:
                raise SystemExit("unknown stunt skill: " + title)
            current = {"name": name, "skill": entities_skill, "group": group, "text": []}
        elif skill:
            group = title
    elif current is not None and tag in ("p", "li", "dt", "dd", "td", "th"):
        if tag == "li":
            text = "- " + text
        current["text"].append(text)
finish()

names = [e["name"] for e in entities]
duplicates = sorted({n for n in names if names.count(n) > 1})
for n in duplicates:
    for e in entities:
        if e["name"] == n:
            e["name"] = n + " (" + e["rulesets"][0]["implementation"]["sotcStuntStats"]["Stats"]["Skill"] + ")"

library = {
    "name": "Spirit of the Century stunts",
    "url": "/systems/sotc/sotc.json",
    "gamemaster": "",
    "description": "The stunts of the Spirit of the Century System Reference Document (Evil Hat Productions, 2006), with their skill, group and prerequisites. The SRD is Open Game Content under the Open Game License v1.0a; the stunt names are used with the authors' permission, as the SRD says. Spirit of the Century (c) 2006, Evil Hat Productions LLC. Authors Robert Donoghue, Fred Hicks, and Leonard Balsera. See LICENSE-sotc.md.",
    "entities": entities,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(entities), "stunts")
