"""Builds systems/fae/fae.json from the Fate Accelerated Edition SRD.

    python3 -I tools/fae_import.py systems/fate/Fate-Accelerated-SRD.pdf systems/fae/fae.json

Takes the example stunts (the two stunt templates' examples and the sample
characters' stunts), the example mooks and group of mooks, and the four sample
characters as main NPCs. The SRD says all of its content is open content.
"""

import json
import re
import subprocess
import sys

PDF = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Fate Accelerated"

text = subprocess.run(["pdftotext", "-layout", PDF, "-"], capture_output=True, text=True, check=True).stdout
pages = text.split("\f")


def flat(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("—", " - ").replace("￼", "")).strip()


def page_of(needle):
    for number, page in enumerate(pages, 1):
        if needle in flat(page):
            return number
    raise SystemExit("not found: " + needle)


whole = flat(text)

ADVERBS = {"Carefully": "Careful", "Cleverly": "Clever", "Flashily": "Flashy", "Forcefully": "Forceful", "Quickly": "Quick", "Sneakily": "Sneaky", "Flashy": "Flashy", "Forcefully": "Forceful"}


def stunt_stats(sentence):
    approach = "Any"
    action = ""
    m = re.search(r"(Carefully|Cleverly|Flashily|Forcefully|Quickly|Sneakily|Flashy) (attacks?|defend|create (?:an )?advantages?(?: or overcome an obstacle)?|overcome(?: obstacles)?)", sentence)
    if m:
        approach = ADVERBS[m.group(1)]
        action = m.group(2)
        action = {"attacks": "attack", "create advantages": "create an advantage", "overcome obstacles": "overcome"}.get(action, action)
        action = action[0].upper() + action[1:]
    kind = "Once per session" if re.search(r"once per (game )?session", sentence) else ("Bonus +2" if "+2" in sentence else "Other")
    return {"Approach": approach, "Action": action, "Kind": kind}


def stunt(name, sentence, source):
    return {
        "type": "Stunts",
        "name": name,
        "description": sentence + "\n\n" + source,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"faeStuntStats": {"Stats": stunt_stats(sentence)}}}],
        "references": [{"document": "fae", "page": page_of(sentence[:60])}],
    }


entities = []

TEMPLATE_EXAMPLES = [
    ("Smooth Talker", "Because I am a Smooth Talker,"),
    ("Lover of Puzzles", "Because I am a Lover of Puzzles,"),
    ("World-Class Duelist", "Because I am a World-Class Duelist,"),
    ("Big Kite Shield", "Because I have a Big Kite Shield,"),
    ("Well Connected", "Because I am Well Connected,"),
    ("Quick on the Draw", "Because I am Quick on the Draw,"),
    ("Run Circles Around a Leopard", "Because I can Run Circles Around a Leopard,"),
]
for name, start in TEMPLATE_EXAMPLES:
    m = re.search(re.escape(start) + r"[^.]*\.", whole)
    if not m:
        raise SystemExit("stunt not found: " + name)
    entities.append(stunt(name, m.group(0), "An example stunt from the Fate Accelerated SRD."))

CHARACTER_STUNTS = [
    ("Stance of the Defiant Sun", "Reth"),
    ("Swashbuckling Swordswoman", "Voltaire"),
    ("Teacher's Favorite", "Abigail Zhao"),
    ("Experimental Helo Pack", "Bethesda Flushing"),
    ("Gadgeteer", "Bethesda Flushing"),
]
for name, who in CHARACTER_STUNTS:
    m = re.search(re.escape(name) + r": ((?:Because|When) [^.]*\.)", whole)
    if not m:
        raise SystemExit("stunt not found: " + name)
    entities.append(stunt(name, m.group(1), "The stunt of the sample character " + who + " in the Fate Accelerated SRD."))


def creature(name, description, values, page):
    return {
        "type": "Creature",
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"faeNpc": values}}],
        "references": [{"document": "fae", "page": page}],
    }


MOOKS = [("CYCLOPS HOUSE BULLY", "Cyclops House Bully", "Mook"), ("STEEL ASSASSIN", "Steel Assassin", "Mook"), ("SKY SHARK", "Sky Shark", "Mook"), ("GANG OF THUGS", "Gang of Thugs", "Group of mooks")]
for heading, name, kind in MOOKS:
    m = re.search(heading + r" (.*?) Skilled \(\+2\) at: (.*?) Bad \(-2\) at: (.*?) Stress: ((?:O ?)+|None[^)]*\))", whole)
    if not m:
        raise SystemExit("mook not found: " + name)
    aspects = [a.strip() for a in m.group(1).split(",")] if kind == "Mook" else [m.group(1).strip()]
    boxes = m.group(4).count("O")
    values = {
        "Threat": {"Kind": kind},
        "Aspects": {"High Concept": aspects[0], "Other Aspects": ", ".join(aspects[1:])},
        "Mook Rolls": {"Skilled At": m.group(2).strip(), "Bad At": m.group(3).strip()},
        "Stress": {"Stress Boxes": boxes},
    }
    note = " A group of four thugs, acting as one." if kind == "Group of mooks" else ""
    entities.append(creature(name, "An example " + kind.lower() + " from the Fate Accelerated SRD: +2 at " + m.group(2).strip().lower() + ", -2 at " + m.group(3).strip().lower() + "." + note, values, page_of(heading)))

PCS = [("Reth", "RETH", "Reth of the Andrali Resistance"), ("Voltaire", "VOLTAIRE", "Voltaire Voltaire is captain"), ("Abigail Zhao", "ABIGAIL ZHAO", "Abigail Zhao Abigail is a student"), ("Bethesda Flushing", "BETHESDA FLUSHING", "Bethesda Flushing, PhD")]
APPROACHES = ["Careful", "Clever", "Flashy", "Forceful", "Quick", "Sneaky"]
for name, heading, intro in PCS:
    i = whole.index(intro)
    m = re.search(re.escape(heading) + r" High Concept: (.*?) Trouble: (.*?) Other Aspects: (.*?) APPROACHES:? (.*?) STUNTS (.*?) STRESS", whole[i:])
    if not m:
        raise SystemExit("character not found: " + name)
    bio = whole[i:i + m.start()]
    bio = re.sub(r"^" + re.escape(intro.split(" ")[0]) + r"( of the Andrali Resistance| Flushing, PhD| Zhao)? ", "", bio).strip()
    ratings = {a: int(re.search(a + r": \w+ \(\+(\d)\)", m.group(4)).group(1)) for a in APPROACHES}
    stunts = re.sub(r" \(May take .*?\)", "", m.group(5)).strip()
    values = {
        "Threat": {"Kind": "Main NPC"},
        "Aspects": {"High Concept": m.group(1).strip(), "Other Aspects": "Trouble: " + m.group(2).strip() + "; " + m.group(3).strip()},
        "Approaches": ratings,
        "Stress": {"Stress Boxes": 3},
        "Stunts": {"Stunts and Notes": stunts + " Refresh 3."},
    }
    entities.append(creature(name, bio + "\n\nA sample character from the Fate Accelerated SRD, as a main NPC or a ready-made player character.", values, page_of(heading + " High Concept")))

library = {
    "name": "Fate Accelerated stunts and characters",
    "url": "/systems/fae/fae.json",
    "gamemaster": "",
    "description": "The example stunts, mooks and sample characters of the Fate Accelerated Edition System Reference Document by Evil Hat Productions, LLC, which says all of its content is open content (OGL version; the same text is also offered under the Creative Commons Attribution 3.0 Unported licence). Fate Accelerated Edition (c) 2013 by Evil Hat Productions, LLC. Developed, authored, and edited by Leonard Balsera, Brian Engard, Jeremy Keller, Ryan Macklin, Mike Olson, Clark Valentine, Amanda Valentine, Fred Hicks, and Rob Donoghue. See LICENSE-fae.md. Fate is a trademark of Evil Hat Productions, LLC.",
    "documents": [{"key": "fae", "name": "Fate Accelerated SRD", "url": "/systems/fate/Fate-Accelerated-SRD.pdf", "public": True}],
    "entities": entities,
}

with open(OUT, "w") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(entities), "entries")
