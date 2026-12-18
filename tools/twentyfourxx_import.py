"""Builds systems/twentyfourxx/twentyfourxx.json from the 24XX SRD.

    curl -sL https://24xx-srd.carrd.co/ -o 24xx-srd.html
    python3 -I tools/twentyfourxx_import.py 24xx-srd.html systems/twentyfourxx/twentyfourxx.json

The 24XX SRD (version 1.4) by Jason Tocci is released under the Creative
Commons Attribution 4.0 licence. This takes its gear (the specialty and origin
items, armor, cybernetics, tools and weapons), its starship upgrades and its
table of contacts, clients, rivals and targets. Each item's text is checked
against the page, so a changed SRD stops the script instead of shipping text
that isn't in it. Ranges, skills and bulk flags are read from the item lists;
ranges in metres are our own, since the SRD gives none.
"""

import html
import json
import re
import sys

PAGE = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "24XX"
SOURCE = "From the 24XX SRD v1.4 by Jason Tocci (CC BY 4.0)."

raw = open(PAGE, encoding="utf-8").read()
raw = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S)
raw = re.sub(r"<br\s*/?>|</p>|</h\d>|</li>|</div>", "\n", raw)
raw = re.sub(r"<[^>]+>", "", raw)
text = re.sub(r"\s+", " ", html.unescape(raw))

if "Version 1.4" not in text:
    raise SystemExit("not the 24XX SRD v1.4")


def need(snippet):
    if snippet not in text:
        raise SystemExit("not in the SRD: " + snippet)
    return snippet


def gear(name, kind, snippet, description, cost=1, bulky=False, breaks=0, skill="", rng=0, upgrades=""):
    need(snippet)
    stats = {"Kind": kind, "Cost": cost}
    if bulky:
        stats["Bulky"] = True
    if breaks:
        stats["Breaks"] = breaks
    if skill:
        stats["Skill"] = skill
    if rng:
        stats["Range"] = rng
    if upgrades:
        stats["Upgrades"] = upgrades
    return {
        "type": "Gear",
        "name": name,
        "description": description + "\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"txxGear": {"Stats": stats}}}],
    }


entities = [
    gear("Comm", "Gear", "Take a comm (smartphone)", "A smartphone. Every character takes one.", cost=0),
    gear("Disguise wardrobe", "Gear", "Take an extensive disguise wardrobe", "An extensive disguise wardrobe; the Face's starting gear."),
    gear("Sword", "Weapons", "Take a sword, firearm, or cyber-arm", "A blade; the Muscle can start with one.", skill="Hand to hand"),
    gear("Bottle of PsychOut", "Gear", "Take a bottle of PsychOut (amplify powers; addictive)", "Amplifies psychic powers; addictive. The Psychic's starting gear."),
    gear("Medkit", "Tools", "Take a medkit and cyber-surgery tools (bulky)", "Supplies for treating injuries; the Medic's starting gear."),
    gear("Cyber-surgery tools", "Tools", "Take a medkit and cyber-surgery tools (bulky)", "Tools for fitting and fixing cybernetics. Bulky.", bulky=True),
    gear("Climbing gear", "Tools", "Take climbing gear and night vision goggles", "Ropes, harness and anchors; the Sneak's starting gear."),
    gear("Night vision goggles", "Tools", "Take climbing gear and night vision goggles", "See in the dark; the Sneak's starting gear."),
    gear("Custom computer", "Tools", "Take repair tools and a custom computer (bulky)", "The Tech's own rig. Bulky.", bulky=True),
    gear("Synth skin", "Cybernetics", "Take synth skin (looks human)", "An android's skin that looks human."),
    gear("Case", "Cybernetics", "a case (break harmlessly for defense)", "An android's hard shell; it can break harmlessly for defense.", breaks=1),
    gear("Vest", "Armor", "Vest (break once for defense)", "Breaks once for defense.", breaks=1),
    gear("Battle armor", "Armor", "battle armor (₡2, bulky, break up to 3×)", "Breaks up to 3 times for defense. Bulky.", cost=2, bulky=True, breaks=3),
    gear("Hardsuit", "Armor", "hardsuit (₡3, bulky, break up to 3×, vacuum-rated, mag boots)", "Breaks up to 3 times for defense; vacuum-rated, with mag boots. Bulky.", cost=3, bulky=True, breaks=3),
    gear("Cyber-ear", "Cybernetics", "Cyber-ear (upgrade with echolocation, vocal stress detector)", "An artificial ear. Upgrade with echolocation or a vocal stress detector.", upgrades="Echolocation, vocal stress detector"),
    gear("Cyber-eye", "Cybernetics", "cyber-eye (upgrade with infrared, telescopic, x-ray)", "An artificial eye. Upgrade with infrared, telescopic or x-ray vision.", upgrades="Infrared, telescopic, x-ray"),
    gear("Cyber-limb", "Cybernetics", "cyber-limb (upgrade with fast, strong, compartments, tool or weapon implant)", "An artificial arm or leg. Upgrade it to be fast or strong, with compartments, or with a tool or weapon implant.", upgrades="Fast, strong, compartments, tool or weapon implant"),
    gear("Cranial jack", "Cybernetics", "cranial jack (upgrade with sensory data backup, skill increase)", "A socket in the skull. Upgrade with a sensory data backup or a skill increase.", upgrades="Sensory data backup, skill increase"),
    gear("Healing nanobots", "Cybernetics", "healing nanobots", "Tiny machines in the blood that help injuries heal."),
    gear("Toxin filter", "Cybernetics", "toxin filter", "Filters poisons and drugs out of the body."),
    gear("Voice mimic", "Cybernetics", "voice mimic", "Copies other people's voices."),
    gear("Flamethrower", "Tools", "Flamethrower (bulky)", "Sprays fire at close range. Bulky.", bulky=True, skill="Shooting", rng=10),
    gear("Low-G jetpack", "Tools", "low-G jetpack", "Flight in low gravity."),
    gear("Med scanner", "Tools", "med scanner", "Reads vital signs and finds injuries."),
    gear("Mini drone", "Tools", "mini drone", "A small remote-controlled flying camera."),
    gear("Repair tools", "Tools", "repair tools", "Tools for fixing machines and broken gear; the Tech's starting gear."),
    gear("Survey pack", "Tools", "survey pack (climbing gear, flare gun, tent; bulky)", "Climbing gear, a flare gun and a tent. Bulky.", bulky=True),
    gear("Grenades", "Weapons", "Grenades (4, any of fragmentation, flashbang, smoke, EMP)", "Four grenades, any mix of fragmentation, flashbang, smoke and EMP.", skill="Explosives", rng=20),
    gear("Pistol", "Weapons", "pistol", "A handgun.", skill="Shooting", rng=30),
    gear("Rifle", "Weapons", "rifle (bulky)", "A long gun. Bulky.", bulky=True, skill="Shooting", rng=200),
    gear("Shotgun", "Weapons", "shotgun (bulky)", "A scattergun for close range. Bulky.", bulky=True, skill="Shooting", rng=20),
    gear("Stun baton", "Weapons", "stun baton", "A shock stick that stuns.", skill="Hand to hand"),
    gear("Tranq gun", "Weapons", "tranq gun", "Fires darts that put the target to sleep.", skill="Shooting", rng=30),
]

need("Starships have basic versions of these functions; upgrades cost ₡10 each.")

UPGRADES = [
    ("Comms", "Upgrade with eavesdropper, jammer, tachyon burst (no lag in-system).", [
        ("Eavesdropper", "Listens in on other ships' communications."),
        ("Jammer", "Blocks other ships' communications."),
        ("Tachyon burst", "Messages with no lag in-system."),
    ]),
    ("Crafts", "Comes with escape pod. Upgrade with fighter, shuttle (reentry-rated).", [
        ("Fighter", "A small attack craft carried aboard."),
        ("Shuttle", "A reentry-rated shuttle for landing on planets."),
    ]),
    ("Drive", "FTL jump and sublight speeds. Upgrade with longer jumps, faster speed, greater agility.", [
        ("Longer jumps", "FTL jumps reach further."),
        ("Faster speed", "Faster at sublight speeds."),
        ("Greater agility", "Turns and dodges better."),
    ]),
    ("Equipment", "Vac suits for crew. Upgrade with armory, heavy loader, mining gear, tow cable.", [
        ("Armory", "Weapons and armor for the crew."),
        ("Heavy loader", "A powered loader for heavy cargo."),
        ("Mining gear", "Equipment for mining asteroids."),
        ("Tow cable", "Tows other ships and wrecks."),
    ]),
    ("Hull armor", "Hull armor: Break harmlessly for defense. Upgrade with reentry-rated, sun shielding.", [
        ("Reentry-rated hull", "The ship can enter a planet's atmosphere."),
        ("Sun shielding", "Protects the ship close to a star."),
    ]),
    ("Sensors", "Upgrade with deep-space, life-sign scan, planetary survey, tactical vessel scan.", [
        ("Deep-space sensors", "Scans far into deep space."),
        ("Life-sign scan", "Finds living beings."),
        ("Planetary survey", "Maps and studies planets."),
        ("Tactical vessel scan", "Reads other ships' weapons and weak points."),
    ]),
    ("Weapons", "Deflector turrets. Upgrade with laser cutter, military-grade turret, torpedos.", [
        ("Laser cutter", "Cuts through hulls and rock."),
        ("Military-grade turret", "A heavy gun turret."),
        ("Torpedos", "Guided torpedos."),
    ]),
]

for function, snippet, items in UPGRADES:
    need(snippet)
    for name, description in items:
        entities.append({
            "type": "Ship upgrades",
            "name": name,
            "description": description + " A " + function + " upgrade.\n\n" + SOURCE,
            "images": {},
            "rulesets": [{"system": SYSTEM, "implementation": {"txxUpgrade": {"Stats": {"Function": function, "Cost": 10}}}}],
        })

table = need("contact, client, rival, or target")
start = text.index(table) + len(table)
end = text.index("> Roll d6 to try to find a job")
parts = re.split(r"(?<![0-9])([0-9]{1,2}) (?=[“\"A-Z])", text[start:end].strip())
contacts = [(parts[i], parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]
if len(contacts) != 20:
    raise SystemExit("expected 20 contacts, found %d" % len(contacts))
for number, entry in contacts:
    entry = entry.replace("“X,”", "X,")
    name, role = entry.split(", ", 1) if ", " in entry else entry.split(",", 1)
    name = name.strip("“”\" ")
    entities.append({
        "type": "Creature",
        "name": name,
        "description": "A contact, client, rival or target: " + role + ".\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"txxNpc": {"Threat": {"Role": role[0].upper() + role[1:]}}}}],
    })

library = {
    "name": "24XX SRD",
    "url": "/systems/twentyfourxx/twentyfourxx.json",
    "gamemaster": "",
    "description": "Gear, starship upgrades and contacts from the 24XX System Reference Document v1.4 by Jason Tocci, released under the Creative Commons Attribution 4.0 licence (https://creativecommons.org/licenses/by/4.0/). 24XX rules are CC BY Jason Tocci. Descriptions are shortened and reworded; ranges in metres are ours. See LICENSE-twentyfourxx.md.",
    "documents": [],
    "entities": entities,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(entities), "entries")
