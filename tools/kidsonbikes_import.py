#!/usr/bin/env python3
"""Build systems/kidsonbikes/kidsonbikes.json: the tropes and strengths the
Kids on Bikes creation wizard offers.

Kids on Bikes has no open licence, so this holds only names, stat dice and
short summaries in our own words, no text from the book. The trope stat lines,
their ages and the strength list follow a fan character creator
(https://ttrpglist.com/kids-on-bikes-character-creation, read 2026-12-13);
check them against the 2nd edition book.

Run: python3 -I tools/kidsonbikes_import.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "systems", "kidsonbikes", "kidsonbikes.json")
SYSTEM = "KidsOnBikes"
STATS = ["Brains", "Brawn", "Fight", "Flight", "Charm", "Grit"]

TROPES = [
    ("Adventurous Scout", "Kid, Teen", "d20 d12 d4 d6 d8 d10"),
    ("Brilliant Mathlete", "Kid, Teen", "d20 d4 d6 d12 d8 d10"),
    ("Conspiracy Theorist", "Teen, Adult", "d20 d6 d12 d10 d4 d8"),
    ("Cunning Detective", "Kid, Teen, Adult", "d20 d6 d8 d4 d12 d10"),
    ("Blue-Collar Worker", "Adult", "d8 d20 d12 d4 d6 d10"),
    ("Daring Athlete", "Teen", "d4 d20 d8 d12 d6 d10"),
    ("Dedicated Farmer", "Kid, Teen, Adult", "d6 d20 d10 d8 d4 d12"),
    ("Laidback Slacker", "Teen, Adult", "d4 d20 d8 d10 d12 d6"),
    ("Funny Sidekick", "Kid, Teen", "d4 d12 d6 d10 d20 d8"),
    ("Overeager Enthusiast", "Kid, Teen, Adult", "d12 d8 d6 d4 d20 d10"),
    ("Popular Kid", "Kid, Teen", "d10 d6 d4 d12 d20 d8"),
    ("Prom Royalty", "Teen", "d6 d4 d10 d8 d20 d12"),
    ("Animal Lover", "Kid, Teen", "d6 d12 d20 d8 d10 d4"),
    ("Mysterious Transfer", "Kid, Teen", "d10 d6 d20 d12 d4 d8"),
    ("Overprotective Parent", "Adult", "d12 d10 d20 d6 d8 d4"),
    ("Unlikely Ally", "Teen, Adult", "d8 d10 d20 d4 d6 d12"),
    ("Aspiring Wannabe", "Teen", "d6 d4 d8 d20 d10 d12"),
    ("Freakazoid", "Kid, Teen", "d4 d10 d12 d20 d8 d6"),
    ("Goody Goody", "Kid, Teen", "d10 d8 d4 d20 d12 d6"),
    ("Silver Spoon", "Kid, Teen", "d12 d6 d10 d20 d8 d4"),
    ("Reclusive Eccentric", "Adult", "d10 d8 d6 d12 d4 d20"),
    ("Seasoned Babysitter", "Teen", "d8 d4 d6 d10 d12 d20"),
    ("Stoic Professional", "Adult", "d12 d8 d4 d6 d10 d20"),
    ("Young Provider", "Teen", "d8 d12 d6 d4 d10 d20"),
]

STRENGTHS = [
    ("Cool Under Pressure", "", "Can take half the die's highest face on a snap decision too, as if the action were planned."),
    ("Easygoing", "", "Gets an extra Adversity Token when a roll fails."),
    ("Gross", "", "Can do something disgusting with their body whenever they like."),
    ("Heroic", "Adversity Tokens", "Can spend Adversity Tokens to face a fear without asking the GM."),
    ("Intuitive", "", "Can ask the GM about a place or a person, and gets an honest answer."),
    ("Loyal", "", "Gives a bigger bonus when spending Adversity Tokens to help a friend."),
    ("Lucky", "", "Can roll a stat check again."),
    ("Prepared", "", "Happens to have a common item at hand."),
    ("Protective", "", "Better at defending friends."),
    ("Quick Healing", "", "Gets over injuries fast, with no lasting harm. Every kid has it."),
    ("Rebellious", "", "Hard to talk into anything, by kids or grown-ups. Every teen has it; a kid can't take it."),
    ("Skilled at", "", "Name one skill: moderately hard checks with it succeed. Every adult has one."),
    ("Tough", "", "Loses less when a fight goes badly."),
    ("Treasure Hunter", "", "Can find something useful nearby."),
    ("Unassuming", "", "Within reason, goes unnoticed."),
    ("Wealthy", "", "Spends money like someone of an older age group."),
]


def trope(name, ages, dice):
    values = dict(zip(STATS, dice.split()))
    line = ", ".join(f"{stat} {die}" for stat, die in values.items())
    return {
        "type": "Tropes",
        "name": name,
        "description": f"{line}. For a {ages.lower().replace(', ', ' or ')}.",
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"kobTropeStats": {"Stats": dict(values, Ages=ages)}}}],
    }


def strength(name, cost, summary):
    return {
        "type": "Strengths",
        "name": name,
        "description": summary,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"kobStrength": {"Stats": {"Cost": cost}}}}],
    }


def main():
    library = {
        "name": "Kids on Bikes tropes and strengths",
        "description": "Trope stat dice and strength names for the creation wizard, with summaries in our own words. Not official Kids on Bikes content.",
        "url": "/systems/kidsonbikes/kidsonbikes.json",
        "gamemaster": "",
        "documents": [],
        "entities": [trope(*t) for t in TROPES] + [strength(*s) for s in STRENGTHS],
    }
    with open(OUT, "w") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
