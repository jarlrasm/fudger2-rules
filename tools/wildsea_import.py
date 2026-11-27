#!/usr/bin/env python3
"""Build systems/wildsea/wildsea.json from the Wild Words Engine SRD (CC BY 4.0).

The SRD's Wildsea example (pages 30-37 of "Wild Words Wilderness SRD 006C",
https://wildwords-srd.com/) is laid out in columns that pdftotext scrambles, so
the items are transcribed here from those pages, with their page numbers. Only
material printed in the SRD is used, as its licence asks.

Run: python3 -I tools/wildsea_import.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "systems", "wildsea", "wildsea.json")
SYSTEM = "Wildsea"
DOC = "ww"

DAMAGE_TYPES = [
    ("Blunt", "Crushing", "stun and break"),
    ("Keen", "Cutting", "slice and bleed"),
    ("Spike", "Piercing", "penetrate and impale"),
    ("Hewing", "Chopping", "split and break"),
    ("Serrated", "Sawing", "rip and tear"),
    ("Toxin", "Poison", "sicken and confuse"),
    ("Acid", "Corrosive", "melt and sear"),
    ("Blast", "Explosive", "stun and shatter"),
    ("Volt", "Electrical", "shock and paralyze"),
    ("Frost", "Cold", "slow and freeze"),
    ("Salt", "Crystalline", "dry and banish"),
    ("Flame", "Burning", "melt and inspire fear"),
]

TAGS = [
    ("Sturdy", "Salvage", "Repairs an extra mark of damage."),
    ("Ornate", "Salvage", "Worth far more."),
    ("Broken", "Salvage", "Almost useless."),
    ("Pure", "Specimen", "Medicinal: heals an extra mark."),
    ("Heirloom", "Specimen", "Worth far more."),
    ("Rotten", "Specimen", "Makes you sick if you eat it."),
    ("Echoing", "Whisper", "Can be used twice before it fades."),
    ("Hungry", "Whisper", "Removes an element of the world rather than adding one."),
    ("Faded", "Chart", "Almost impossible to read."),
    ("Pre-Verdant", "Any", "Ancient, from before the forest."),
]

RESOURCES = [
    ("Pin-Limb", "Specimen", "Taken from a bested pinwolf."),
    ("Flexible Tongue", "Specimen", "Taken from a bested pinwolf."),
    ("Beast Bones", "Specimen", "Taken from a bested pinwolf."),
    ("Unsettling Movement", "Whisper", "Learned from a pinwolf encounter."),
    ("Approaching Pack", "Whisper", "Learned from a pinwolf encounter."),
]

PINWOLVES = {
    "Hazard": {
        "Size": "Medium",
        "Type": "Swift staccato predators",
        "Track Length": 6,
        "Resistances": "",
        "Weaknesses": "",
        "Immunities": "",
        "Description": "Vicious pack hunters with stiletto limbs, pinwolves are a seemingly omnipresent threat across the various reaches and territories of the wildsea. Their habits and cunning, combined with their natural speed and vicious natures, make them a serious threat to even experienced sailors.",
    },
    "Drives": [
        {"Name": "Hunt Incautious Sailors", "Description": "Of all the beasts of the rustling waves, pinwolves are perhaps the most adept at understanding and exploiting the habits of wildsailors."},
    ],
    "Presence": {
        "Sight": "Bursts of uncanny movement. Long twitching tongues.",
        "Sound": "The sharp impacts of their pin-like limbs. Scraping and skittering. Ominous hissing.",
        "Smell": "Musky - a mixture of sweat and blood.",
        "Taste": "",
        "Feel": "",
    },
    "Resources": {
        "Salvage": "",
        "Specimens": "Pin-Limb, Flexible Tongue, Beast Bones",
        "Whispers": "Unsettling Movement, Approaching Pack",
        "Charts": "",
    },
    "Aspects": [
        {"Name": "Pin-Limbs", "Rule": "Pinwolves can climb any surface their limbs can punch into, with the strongest able to puncture even metal. These limbs deal light to medium CQ Spike damage, and charges can deal medium Blunt damage.", "Distance": "CQ", "Damage": "Light to medium CQ Spike; charge medium Blunt", "Length": 0},
        {"Name": "Staccato Movement", "Rule": "Pinwolves move in swift, unpredictable bursts, making them difficult to evade. Add cut to actions taken to dodge or otherwise escape a pinwolf while it has full freedom of movement.", "Distance": "", "Damage": "", "Length": 0},
    ],
    "Quirks": [
        {"Name": "Armoured Hide", "Description": "The pinwolf's fur is matted and spiked, giving it resistance to Keen and Blunt damage."},
        {"Name": "Mottled", "Description": "The pinwolf's hide shifts and flickers, giving it efficient camouflage against the rustling waves."},
    ],
}


def item(kind, name, description, ruleset, values, page):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: values}}],
        "references": [{"document": DOC, "page": page}],
    }


def main():
    entities = []
    for name, kind, effects in DAMAGE_TYPES:
        entities.append(item("Damage Types", name, f"{kind} damage: {effects}.", "damageStats", {"Stats": {"Kind": kind, "Effects": effects}}, 35))
    for name, applies, text in TAGS:
        entities.append(item("Resource Tags", name, text, "tagStats", {"Stats": {"For": applies}}, 36))
    for name, category, text in RESOURCES:
        entities.append(item("Resources", name, text, "resourceStats", {"Stats": {"Category": category, "Tags": ""}}, 31))
    entities.append(item("Creature", "Pinwolves", "A cut-down version of a classic Wildsea hazard, from the Wild Words SRD.", "hazardTable", PINWOLVES, 31))
    library = {
        "name": "Wild Words SRD",
        "description": "Damage types, sample resource tags, the pinwolf hazard and its resources from the Wildsea example in the Wild Words Engine SRD by Felix Isaacs, Quillhound Studios and Mythworks (https://wildwords-srd.com/), licensed under CC BY 4.0. The SRD itself is included as a PDF with its images removed.",
        "url": "/systems/wildsea/wildsea.json",
        "gamemaster": "",
        "documents": [{"key": DOC, "name": "Wild Words Engine SRD", "url": "/systems/wildsea/wildwords-srd.pdf", "public": True}],
        "entities": entities,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
