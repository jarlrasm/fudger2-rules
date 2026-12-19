"""Builds systems/ladyblackbird/ladyblackbird.json from the Lady Blackbird PDF.

    curl -sL http://www.onesevendesign.com/ladyblackbird/lady_blackbird.pdf -o lady_blackbird.pdf
    pdftotext -layout lady_blackbird.pdf lady_blackbird.txt
    python3 -I tools/ladyblackbird_import.py lady_blackbird.txt systems/ladyblackbird/ladyblackbird.json

Lady Blackbird (version 03.14.10) by John Harper is licensed under the
Creative Commons Attribution-NonCommercial-ShareAlike 3.0 United States
licence. This takes the five characters' traits, keys and secrets, the new
traits, keys and secrets, and the obstacles from "obstacles & difficulties".
Each entry names a snippet of the book that is checked against the text, so
a different version of the PDF stops the script instead of shipping text that
isn't in it. The PDF's two columns are interleaved by pdftotext, so snippets
are short pieces of one line.
"""

import json
import re
import sys

TEXT = sys.argv[1]
OUT = sys.argv[2]
SYSTEM = "Lady Blackbird"
SOURCE = "From Lady Blackbird by John Harper (CC BY-NC-SA 3.0 US)."

text = re.sub(r"\s+", " ", open(TEXT, encoding="utf-8").read())

if "version 03.14.10" not in text:
    raise SystemExit("not Lady Blackbird version 03.14.10")


def need(snippet):
    if re.sub(r"\s+", " ", snippet) not in text:
        raise SystemExit("not in the book: " + snippet)


def split_tags(line):
    have, buy = [], []
    for tag in [t.strip() for t in line.split(",") if t.strip()]:
        if tag.startswith("[") and tag.endswith("]"):
            buy.append(tag[1:-1])
        else:
            have.append(tag)
    return ", ".join(have), ", ".join(buy)


def trait(name, source, tags, snippet, description=""):
    need(snippet)
    have, buy = split_tags(tags)
    stats = {"Source": source}
    if have:
        stats["Tags"] = have
    if buy:
        stats["ToBuy"] = buy
    words = description or ("Tags: " + have + (". Tags to buy: " + buy if buy else "") + ".")
    return {
        "type": "Traits",
        "name": name,
        "description": words + "\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"lbTrait": {"Trait": stats}}}],
    }


def key(name, source, hit, buyoff, snippet):
    need(snippet)
    return {
        "type": "Keys",
        "name": name,
        "description": hit + " Buyoff: " + buyoff + "\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"lbKey": {"Key": {"Buyoff": buyoff, "Source": source}}}}],
    }


def secret(name, source, words, snippet, once=False, requires=""):
    need(snippet)
    stats = {"Source": source}
    if once:
        stats["Once per session"] = True
    if requires:
        stats["Requires"] = requires
    return {
        "type": "Secrets",
        "name": name,
        "description": words + ("\n\nRequires: " + requires if requires else "") + "\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"lbSecret": {"Secret": stats}}}],
    }


def obstacle(name, kind, wants, rows, escalation, snippet):
    need(snippet)
    return {
        "type": "Creature",
        "name": name,
        "description": wants + "\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"lbObstacle": {
            "Threat": {"Kind": kind, "Wants": wants, "Escalation": escalation},
            "Obstacles": [{"Obstacle": o, "Difficulty": d} for o, d in rows],
        }}}],
    }


LB, NB, CV, KA, SN, NEW = "Lady Blackbird", "Naomi Bishop", "Cyrus Vance", "Kale Arkam", "Snargle", "New"

entities = [
    trait("Imperial Noble", LB, "Etiquette, Dance, Educated, History, Science, Wealth, Connections, House Blackbird", "Etiquette, Dance, Educated, History, Science, Wealth, Connections,"),
    trait("Master Sorcerer", LB, "Spellcaster, Channeling, Stormblood, Wind, Lightning, [Fly], [Blast], [Sense]", "Spellcaster, Channeling, Stormblood, Wind, Lightning, [Fly],"),
    trait("Athletic", LB, "Run, Fencing, Rapier, Duels, Shooting, [Pistol], [Acrobatics]", "Run, Fencing, Rapier, Duels, Shooting, [Pistol], [Acrobatics]"),
    trait("Charm", LB, "Charisma, Presence, Command, Nobles, Servants, [Soldiers]", "Charisma, Presence, Command, Nobles, Servants, [Soldiers]"),
    trait("Cunning", LB, "Deception, Misdirection, Disguise, Codes, [Sneak], [Hide]", "Deception, Misdirection, Disguise, Codes, [Sneak], [Hide]"),
    trait("Pit-Fighter", NB, "Combat Tested, Brutal, Living Weapon, Fast, Hard, [Strong], [Bone-breaking], [Scary Look]", "Combat Tested, Brutal, Living Weapon, Fast, Hard, [Strong],"),
    trait("Bodyguard", NB, "Awareness, Threats, Defend, Disarm, Restrain, Carry, Delay, [Security], [First Aid]", "Awareness, Threats, Defend, Disarm, Restrain, Carry, Delay,"),
    trait("Ex-Slave", NB, "Sneak, Hide, Run, Tough, Endure, Scrounge, Nobles, [Hatred], [Iron Will]", "Sneak, Hide, Run, Tough, Endure, Scrounge, Nobles, [Hatred],"),
    trait("Keen", NB, "Insightful, Aware, Coiled, Liars, Traps, [Danger], [Sense Motives]", "Insightful, Aware, Coiled, Liars, Traps, [Danger], [Sense"),
    trait("Ex-Imperial Soldier", CV, "Tactics, Command, Soldiers, Rank, Connections, Maps, Imperial War Ships", "Tactics, Command, Soldiers, Rank, Connections, Maps, Imperial"),
    trait("Smuggler", CV, "Haggle, Deception, Sneak, Hide, Camouflage, Forgery, Pilot, Navigation, [Repair], [Gunnery]", "Haggle, Deception, Sneak, Hide, Camouflage, Forgery, Pilot,"),
    trait("Survivor", CV, "Tough, Run, Scrounge, Endure, Creepy Stare, Intimidate, [Medic]", "Tough, Run, Scrounge, Endure, Creepy Stare, Intimidate, [Medic]"),
    trait("Warrior", CV, "Battle-Hardened, Shooting, Two-Gun Style, Pistol, Fencing, Sword, [Brawl], [Hail of Lead]", "Battle-Hardened, Shooting, Two-Gun Style, Pistol, Fencing, Sword,"),
    trait("Burglar", KA, "Quiet, Sneak, Hide, Dextrous, Locks, Perceptive, Traps, Darkness, [Alarms], [Distractions]", "Quiet, Sneak, Hide, Dextrous, Locks, Perceptive, Traps, Darkness,"),
    trait("Tricky", KA, "Quick, Dirty Fighting, Tumbler, Escape, Contortionist, [Sleight of Hand], [Acrobatics], [Dagger]", "Quick, Dirty Fighting, Tumbler, Escape, Contortionist, [Sleight of"),
    trait("Petty Magic", KA, "Light spell, Dark spell, Jump spell, Shatter Spell, [Channeling], [Spellcaster]", "Light spell, Dark spell, Jump spell, Shatter Spell, [Channeling],",
          "Use one spell tag at a time. Tags: Light spell, Dark spell, Jump spell, Shatter Spell. Tags to buy: Channeling, Spellcaster."),
    trait("Mechanic", KA, "Repair, Engines, Efficiency, Spare Parts, Sabotage, [Enhancements], [Ship Weapons]", "Repair, Engines, Efficiency, Spare Parts, Sabotage, [Enhancements],"),
    trait("Pilot", SN, "Daring, Steady, Maneuvering, Evasion, Tricky flying, Navigation, Maps, Atmospherics, [The Owl], [Battle], [Ramming]", "Daring, Steady, Maneuvering, Evasion, Tricky flying, Navigation,"),
    trait("Sky Sailor", SN, "Gunnery, Aim, Maintenance, Observation, Signals, Empire, Pirates, Free Worlds, Haven, [Repair], [Connections]", "Gunnery, Aim, Maintenance, Observation, Signals, Empire,"),
    trait("Goblin", SN, "Warp shape, Glide, Nightvision, Agile, Quick, Tumbler, Teeth & Claws, [Mimic Shape], [Reckless], [Connections]", "Warp shape, Glide, Nightvision, Agile, Quick, Tumbler, Teeth &"),
    trait("Sly", SN, "Crafty, Sneaky, Distractions, Bluff, Languages, Trade Speak, [Sharp], [Disguise]", "Crafty, Sneaky, Distractions, Bluff, Languages, Trade Speak,"),
]

new_traits = [
    ("Reputation", "Trustworthy, Reliable, Fearless, Reckless, Ruthless, Underhanded, Dangerous, Deadly, Cruel, Unpredictable, Heroic, Honorable, Compassionate", "Trustworthy, Reliable, Fearless, Reckless, Ruthless, Underhanded,"),
    ("Crew", "Gunnery, Aim, Maintenance, Damage Control, Observation, Signals, The Owl, Cargo, Supplies, First Aid, Boarding Action", "Gunnery, Aim, Maintenance, Damage Control, Observation,"),
    ("Sky Pirate", "Vicious, Hack & Slash, Cutlass, Knife, Shooting, Boomstick, Gunner, Boarding Action, Crew, Loot, Capture, Drink, Hardy, Treacherous, Intimidating, Contacts, Underworld", "Vicious, Hack & Slash, Cutlass, Knife, Shooting, Boomstick,"),
    ("Explorer", "Curious, Aware, Nimble, Hardy, Ancient Lore, Languages, Ruins, Monsters, Myths, Maps", "Curious, Aware, Nimble, Hardy, Ancient Lore, Languages, Ruins,"),
    ("Investigator", "Search, Deduction, Perceptive, Seduce, Interrogate, Bribe, Coerce, Contacts, Sneak, Deception, Insight, Logic, Fisticuffs, Pistol", "Search, Deduction, Perceptive, Seduce, Interrogate, Bribe, Coerce,"),
    ("Miner", "Tunnels, Labor, Strong, Pickaxe, Dim Light, Hold Breath, Ores, Resist Cold, Endure", "Tunnels, Labor, Strong, Pickaxe, Dim Light, Hold Breath, Ores,"),
    ("Ghostblood", "Fly, Possess, Insubstantial, Control Technology, Electrical, Dominate, Terrify, Sneak, Overload", "Fly, Possess, Insubstantial, Control Technology, Electrical,"),
    ("Stoneblood", "Harden, Make Heavy, Meld Into Stone, Petrify, Immovable, Mauler, Move Through Stone, Shape Rock, Tough", "Harden, Make Heavy, Meld Into Stone, Petrify, Immovable,"),
    ("Voidblood", "Invisibility, Vacuum, Make Weightless, Pass Through, Erase Mind, Counterspell, Disintegrate", "Invisibility, Vacuum, Make Weightless, Pass Through, Erase"),
    ("Dreamblood", "Sedate, Manipulate Dream, Enter Dream, Hallucination, Blind Fighting, Read Mind", "Sedate, Manipulate Dream, Enter Dream, Hallucination, Blind"),
    ("Bloodhunter", "Gather Information, Interrogate, Intimidate, Incognito, Recognize Blood, Reflexes, Authority, Firefights", "Gather Information, Interrogate, Intimidate, Incognito, Recognize"),
    ("Bold", "Brave, Daring, Heroic, Rescue, Falling, Fire, Reckless, Explosions, Escapes, Outnumbered, Underdog", "Brave, Daring, Heroic, Rescue, Falling, Fire, Reckless, Explosions,"),
]

need("when you buy a new trait, you don’t start with any tags")
for name, tags, snippet in new_traits:
    need(snippet)
    entities.append({
        "type": "Traits",
        "name": name,
        "description": "A new trait to buy with an advance. You start it with no tags and buy them with advances. Tags to buy: " + tags + ".\n\n" + SOURCE,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"lbTrait": {"Trait": {"Source": NEW, "ToBuy": tags}}}}],
    })

entities += [
    key("Key of the Paragon", LB, "As a noble, you’re a cut above the common man. Hit your key when you demonstrate your superiority or when your noble traits overcome a problem.", "Disown your noble heritage.", "Buyoff: Disown your noble heritage."),
    key("Key of the Mission (Lady Blackbird)", LB, "You must escape the Empire and rendezvous with your once secret lover, the Pirate King Uriah Flint, whom you haven’t seen in six years. Hit your key when you take action to complete the mission.", "Give up on your mission.", "Buyoff: Give up on your mission."),
    key("Key of the Impostor", LB, "You are in disguise, passing yourself off as commoner. Hit your key when you perform well enough to fool someone with your disguise.", "Reveal your true identity to someone you fooled.", "Buyoff: Reveal your true identity to someone you fooled."),
    key("Key of the Guardian", NB, "You are Lady Blackbird’s loyal defender. Hit your key when you make a decision influenced by Lady Blackbird or protect her from harm.", "Sever your relationship with the Lady.", "harm. Buyoff: Sever your relationship with the Lady."),
    key("Key of Vengeance", NB, "The Empire enslaved you and made you kill for sport. You will have your revenge on them and watch their cities burn. Hit your key when you strike a blow against the Empire (especially by killing an Imperial).", "Forgive them for what they did to you.", "Buyoff: Forgive them for what they did to you."),
    key("Key of the Warrior", NB, "You crave the crash and roar of battle, the tougher the better. Hit your key when you do battle with worthy or superior foes.", "Pass up an opportunity for a good fight.", "Buyoff: Pass up an opportunity for a good fight."),
    key("Key of the Commander", CV, "You are accustomed to giving orders and having them obeyed. Hit your key when you come up with a plan and give orders to make it happen.", "Acknowledge someone else as the leader.", "happen. Buyoff: Acknowledge someone else as the leader."),
    key("Key of Hidden Longing", CV, "You are completely enthralled by Lady Blackbird, but you don’t want her to know it. Hit your key when you make a decision based on this secret affection or when you somehow show it indirectly.", "Give up on your secret desire or make it public.", "Buyoff: Give up on your secret desire or make it public."),
    key("Key of the Outcast", CV, "You got exiled from the Empire. Hit your key when your outcast status causes you trouble or is important in a scene.", "Regain your former standing or join a new group.", "Buyoff: Regain your former standing or join a new group."),
    key("Key of Greed", KA, "You like the shiny things. Hit your key when you steal something cool or score a big payoff.", "Swear off stealing forever.", "cool or score a big payoff. Buyoff: Swear off stealing forever."),
    key("Key of the Mission (Kale Arkam)", KA, "You must safely deliver Lady Blackbird to the Pirate King Uriah Flint, so she can marry him. Hit your key when you take action to complete the mission.", "Give up the mission.", "complete the mission. Buyoff: Give up the mission."),
    key("Key of Fraternity", KA, "You are sworn to Captain Vance in a bond of brotherhood. Hit your key when your character is influenced by Vance or when you show how deep your bond is.", "Sever the relationship.", "how deep your bond is. Buyoff: Sever the relationship"),
    key("Key of the Daredevil", SN, "You thrive in dangerous situations. Hit your key when you do something cool that is risky or reckless (especially piloting stunts).", "Be very very careful.", "Buyoff: Be very very careful."),
    key("Key of Conscience", SN, "You don’t like to see anyone suffer, even enemies. Hit your key when you help someone who is in trouble or when you change someone’s life for the better.", "Ignore a request for help.", "life for the better Buyoff: Ignore a request for help."),
    key("Key of Banter", SN, "You have a knack for snappy comments. Hit your key when Snargle says something that makes the other players laugh or when you explain something using your pilot techno jargon.", "Everyone groans at one of your comments.", "Buyoff: Everyone groans at one of your comments."),
    key("Key of the Traveler", NEW, "You love exploring new places and meeting new people. Hit your key when you share an interesting detail about a person, place, or thing or when you go somewhere exciting and new.", "Pass up the opportunity to see something new.", "Buyoff: Pass up the opportunity to see something new."),
    key("Key of the Broker", NEW, "You like to make deals and trade favors. Hit your key when you bargain, make a new contact, or exchange a favor.", "Cut yourself off from your network of contacts.", "yourself off from your network of contacts."),
    key("Key of the Tinkerer", NEW, "You just can’t leave it alone. Hit your key when you modify, improve, repair, or patch some tech.", "Pass up the opportunity to mess around with technology.", "mess around with technology."),
    key("Key of the Pirate", NEW, "You pillage, raid, and terrorize the Wild Blue. Hit your key when you impress someone with your piratical nature or do something to add to your reputation.", "Turn over a new leaf and go straight.", "your reputation. Buyoff: Turn over a new leaf and go straight."),
    key("Key of the Vow", NEW, "You have a vow of personal behavior that you have sworn not to break. Hit your key when your vow significantly impacts your decisions.", "Break your vow.", "decisions. Buyoff: Break your vow."),
]

entities += [
    secret("Secret of Stormblood", LB, "As long as you can speak, you can channel magical power and do Sorcery. You have the Master Sorcerer trait and the Stormblood tag.", "As long as you can speak, you can channel magical power and do"),
    secret("Secret of Inner Focus", LB, "Once per session, you can re-roll a failure when doing Sorcery.", "Once per session, you can re-roll a failure when doing Sorcery.", once=True),
    secret("Secret of Destruction", NB, "You can break things with your bare hands as if you were swinging a sledgehammer. It’s scary.", "You can break things with your bare hands as if you were swinging"),
    secret("Secret of the Bodyguard", NB, "Once per session, you can re-roll a failure when protecting someone.", "Once per session, you can re-roll a failure when protecting someone.", once=True),
    secret("Secret of Leadership", CV, "Once per session, you can give someone else a chance to re-roll a failed roll, by giving them orders, advice, or setting a good example.", "Once per session, you can give someone else a chance to re-roll a failed", once=True),
    secret("Secret of Warpblood", CV, "Once per session, you can teleport yourself or someone you’re touching.", "Once per session, you can teleport yourself or someone you’re", once=True),
    secret("Secret of Concealment", KA, "No matter how thoroughly you’re searched, you always have a few key items with you. You can produce any common, simple item at a moment’s notice.", "No matter how thoroughly you’re searched, you always have a few"),
    secret("Secret of Reflexes", KA, "Once per session, you can re-roll a failure when doing anything involving grace, dexterity, or quick reflexes.", "Once per session, you can re-roll a failure when doing anything", once=True),
    secret("Secret of Shape Warping", SN, "As a goblin, you can change your shape, growing shorter, taller, fatter, thinner, or changing your skin color, at will.", "As a goblin, you can change your shape, growing shorter, taller,"),
    secret("Secret of the Lucky Break", SN, "Once per session, you can keep your pool dice when you succeed (so go ahead and use ’em all).", "Once per session, you can keep your pool dice when you succeed (so", once=True),
    secret("Secret of the True Course", NEW, "You know how to navigate the Remnants.", "You know how to navigate the Remnants.", requires="You need to learn the navigation codes from someone who has the secret."),
    secret("Secret of the Explorer", NEW, "You’ve been all over the Blue, seen a lot of strange things. Once per session, you can re-roll a failure when you’re dealing with local customs or strange places.", "You’ve been all over the Blue, seen a lot of strange things. Once", once=True, requires="You’ve traveled from one side of the Blue to the other."),
    secret("Secret of the Sky Song", NEW, "You know how to call sky squid and can attempt to communicate with them when they appear.", "You know how to call sky squid and can attempt to communicate with", requires="You’ve trained with a master of the Sky Song or have been dream-linked to a sky squid."),
    secret("Secret of the Shootist", NEW, "You’re deadly with a firearm (or two). Once per session, you can re-roll a failure when you’re shooting.", "You’re deadly with a firearm (or two). Once per session, you can", once=True, requires="You’ve been in a lot of gunfights or are learning from someone who has."),
    secret("Secret of Experience", NEW, "Once per session, you can use tags from more than one trait when you make a roll.", "Once per session, you can use tags from more than one trait when", once=True, requires="Experience in a wide variety of dangerous situations."),
]

entities += [
    obstacle("Brig of the Hand of Sorrow", "Situation",
             "The cells of the Imperial cruiser's brig are walled in steel with heavy iron locks on the doors, and marines guard the ship.",
             [("Pick the lock", 3), ("Trick a marine guard", 3), ("Smash the door open (Naomi Bishop)", 0), ("Smash the door open quietly (Naomi Bishop)", 5), ("Sneak through the ship", 4), ("Fight crew", 3), ("Fight marines", 4), ("Fight a lot of marines", 5)],
             "An alarm goes off. More marines appear. The Owl is jettisoned to stop the escape. Someone gets separated from the group (Lost and/or Trapped).",
             "Obstacles: Pick the lock: 3. Trick a marine"),
    obstacle("Enemy skyship", "Ship",
             "A skyship battle: you always want to be above your enemy, unless your vessel can go into the Lower Depths.",
             [("Maneuver for a clear shot", 3), ("Maneuver against a smaller, faster ship", 4), ("Maneuver to a boarding action", 4), ("Fire on the enemy ship", 3), ("Fire on a smaller, faster ship", 4), ("Avoid enemy fire", 3), ("Avoid a lot of enemy fire", 5)],
             "The Owl is hit and loses control (Busted & Leaking, Slowed). More enemy ships appear. You are driven into a storm by enemy action. The fight attracts a sky squid.",
             "Obstacles: Maneuver for a clear shot: 3."),
    obstacle("Sky squid", "Monster",
             "Passing through the Lower Depths, the engines attract a hungry sky squid. Its tentacles close around The Owl.",
             [("Escape from the tentacles", 5), ("Attack the squid", 3), ("Maneuver in squid ink", 4), ("Avoid harm from squid attacks", 3)],
             "The squid calls other squid with its song. Squid blood attracts other monsters. The ship is pulled further into the depths (Lost). It crashes into rocks, debris or a hidden world (Busted & Leaking or Crippled).",
             "Obstacles: Escape from tentacles: 5."),
    obstacle("Bounty hunters", "People",
             "Hunters looking to cash in on the warrants for Vance or the reward for Lady Blackbird, drawn by The Owl's actions unless the crew keeps a low profile.",
             [("Fight back when ambushed", 5), ("Flee", 3), ("Bargain with them", 4), ("Pull a dirty trick to turn the tables", 3)],
             "Someone is grabbed and held at gunpoint (Trapped).",
             "Obstacles: Fight back when ambushed: 5."),
    obstacle("Scoundrels", "People",
             "The unsavory characters you must deal with to find the secret path to the lair of the Pirate King in the Remnants.",
             [("Find an underworld den", 3), ("Show you're not someone to mess with", 3), ("Arrange a fair deal", 4), ("Arrange a deal that goes in your favor", 5), ("Spot their devious lies", 4)],
             "The scoundrels decide to simply take what they want. You are sold out. You were followed to the meet.",
             "Obstacles: Find an underworld den: 3."),
    obstacle("Uriah Flint, sorcerer", "People",
             "The pirate king is a flameblood and a master sorcerer. Not that anyone would need to fight him.",
             [("Dodge blasts of magical fire", 3), ("Attack Flint through his magical defenses", 5), ("Endure the heat and smoke as the fight wears on", 3)],
             "The fires spread out of control. You drop your weapons when they get too hot to hold.",
             "Obstacles: Dodge blasts of magical fire: 3."),
]

library = {
    "name": "Lady Blackbird",
    "url": "/systems/ladyblackbird/ladyblackbird.json",
    "gamemaster": "",
    "description": "The traits, keys and secrets of the five characters of Lady Blackbird, the book's new traits, keys and secrets, and its obstacles, from Lady Blackbird (version 03.14.10) by John Harper, licensed under Creative Commons Attribution-NonCommercial-ShareAlike 3.0 United States (http://creativecommons.org/licenses/by-nc-sa/3.0/us/). Noncommercial use only; shared under the same licence. See LICENSE-ladyblackbird.md.",
    "documents": [{"key": "lb", "name": "Lady Blackbird", "url": "/systems/ladyblackbird/lady_blackbird.pdf", "public": True}],
    "entities": entities,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(entities), "entries")
