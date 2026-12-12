#!/usr/bin/env python3
"""Write systems/everyoneisjohn/everyoneisjohn.json: ideas for obsessions and skills.

The three obsessions and two skills marked "book" are the examples in the
Everyone is John rules by Michael Sullivan (https://overlycommonname.github.io/john.html),
licensed under CC BY 4.0. Everything else is our own.
"""
import json
import pathlib

SYSTEM = "Everyone is John"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "everyoneisjohn" / "everyoneisjohn.json"

BOOK = "From the examples in the Everyone is John rules."

OBSESSIONS = [
    (1, "Pigging out on candy", BOOK),
    (2, "Dressing up in women's clothing and hitting on strangers", BOOK),
    (3, "Blowing up buildings", BOOK),
    (1, "Feeding the ducks", "Any bread, any ducks. Pigeons will do in a pinch."),
    (1, "Singing along to the radio", "Out loud, wherever a radio is playing."),
    (1, "Telling a stranger about the weather", "And how it compares to the winter of '96."),
    (1, "Riding an escalator the wrong way", "Up the down one, or down the up one."),
    (1, "Buying something from an infomercial", "Call now, operators are standing by."),
    (2, "Getting a free meal", "Without paying, without being thrown out first."),
    (2, "Joining a stranger's family photo", "Smile, and stay in frame."),
    (2, "Taking over a radio call-in show", "Get on the air and do not let go of the phone."),
    (2, "Adopting an animal", "It needs a name, and John needs to keep it."),
    (2, "Being mistaken for someone important", "And making the most of it."),
    (3, "Getting elected to anything", "Student council, city council, the board of a bowling league."),
    (3, "Meeting the governor", "In person, with a handshake."),
    (3, "Stealing a snowplow", "And plowing a road with it."),
    (3, "Getting John on the evening news", "As himself, on camera."),
]

SKILLS = [
    ("Practical", "Drives well", BOOK),
    ("Social", "Good at persuading people", BOOK),
    ("Physical", "Climbs anything", "Trees, fire escapes, the outside of the Foshay Tower."),
    ("Physical", "Runs fast", "Especially away."),
    ("Physical", "Throws accurately", "Snowballs, bricks, wedding bouquets."),
    ("Social", "Lies with a straight face", "Nobody suspects a thing."),
    ("Social", "Talks like a cop", "Sounds official, whatever is going on."),
    ("Social", "Charms old ladies", "Grandmothers love John."),
    ("Practical", "Picks locks", "Doors, padlocks, the odd bicycle."),
    ("Practical", "Cooks anything", "From whatever is in the fridge."),
    ("Practical", "Fixes machines", "Engines, vending machines, the radio."),
    ("Odd", "Knows bus routes", "Every line in the Twin Cities, by heart."),
    ("Odd", "Speaks to animals", "They seem to listen."),
    ("Odd", "Remembers trivia", "Useless facts, at the perfect moment."),
    ("Odd", "Sleeps anywhere", "Or stays awake through anything."),
]


def obsession(level, name, text):
    return {
        "type": "Obsessions",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"obsessionTable": {"Obsession": {"Level": level}}}}],
    }


def skill(kind, name, text):
    return {
        "type": "Skills",
        "name": name,
        "description": text,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"skillTable": {"Skill": {"Kind": kind}}}}],
    }


def main():
    library = {
        "name": "Everyone is John ideas",
        "description": "Ideas for obsessions and skills. The examples marked as from the rules are from Everyone is John by Michael Sullivan (https://overlycommonname.github.io/john.html), licensed under CC BY 4.0; the others are our own.",
        "url": "/systems/everyoneisjohn/everyoneisjohn.json",
        "gamemaster": "",
        "entities": [obsession(*o) for o in OBSESSIONS] + [skill(*s) for s in SKILLS],
    }
    OUT.write_text(json.dumps(library, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
