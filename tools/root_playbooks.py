"""Writes the Root: The RPG playbook library for the creation and advance wizards.

Root: The Roleplaying Game is published by Magpie Games and is not open
content, so this library holds no rules text: only each playbook's name, its
starting stats and Value, and the names of the natures, drives, connections,
roguish feats, playbook moves and weapon skills it offers, with how many of
each the player chooses. These were read from the playbook sheets of the core
game and its supplements, as given in a free Foundry VTT compendium that uses
Magpie's released play materials with permission, and checked against the 2022
Free RPG Day pregens.

    python3 -I tools/root_playbooks.py systems/root/root.json
"""

import json
import sys
from pathlib import Path

SYSTEM = "RootRPG"
ALL_FEATS = ["Acrobatics", "Blindside", "Counterfeit", "Disable Device", "Hide", "Pick Lock", "Pickpocket", "Sleight of Hand", "Sneak"]

# name: (Charm, Cunning, Finesse, Luck, Might), Value, natures, drives, connections,
#       fixed feats, feat choices, feats to choose, fixed moves, move choices, moves to choose, weapon skills, summary
PLAYBOOKS = [
    ("Adventurer", (2, 1, 0, 0, -1), 9, ["Extrovert", "Peacemaker"], ["Ambition", "Clean Paws", "Justice", "Principles"], ["Friend", "Partner"],
     ["Counterfeit", "Sleight of Hand"], [], 0, [], ["Fast Friends", "Orator", "Sterling Reputation", "Subduing Strikes", "Talon on the Pulse", "Well-Read"], 3,
     ["Disarm", "Harry a Group", "Improvise Weapon", "Parry"], "A good-hearted vagabond for hire, helping folk with their problems."),
    ("Arbiter", (1, 0, 0, -1, 2), 10, ["Defender", "Punisher"], ["Justice", "Loyalty", "Principles", "Protection"], ["Partner", "Protector"],
     [], ALL_FEATS, 1, [], ["Brute", "Carry a Big Stick", "Crash and Smash", "Guardian", "Hardy", "Strong Draw"], 3,
     ["Cleave", "Disarm", "Parry", "Storm a Group"], "A powerful fighter, somewhere between mercenary and protector."),
    ("Champion", (1, -1, -1, 1, 2), 11, ["Advocate", "Exemplar"], ["Ambition", "Justice", "Loyalty", "Principles"], ["Family", "Protector"],
     ["Sleight of Hand"], [], 0, ["Take Up the Call"], ["A Just Cause", "Of the People", "Raw Force", "Skill Against Skill Alone"], 1,
     ["Cleave", "Quick Shot", "Storm a Group", "Trick Shot"], "A would-be hero who sides with one cause against its enemy."),
    ("Chronicler", (-1, 2, 1, 0, 0), 8, ["Activist", "Observer"], ["Ambition", "Clean Paws", "Discovery", "Justice"], ["Partner", "Peer"],
     ["Counterfeit", "Disable Device", "Pickpocket"], [], 0, ["The Worth of a Book"], ["An Eye for the Real Story", "Dedicated Scholar", "Good Advice", "Loremaster", "Search the Records"], 2,
     ["Confuse Senses", "Improvise Weapon", "Parry", "Trick Shot"], "A scholar uncovering the lost secrets and stories of the Woodland."),
    ("Envoy", (0, 1, 0, 1, 0), 8, ["Agent", "Sworn"], ["Ambition", "Clean Paws", "Greed", "Loyalty"], ["Peer", "Watcher"],
     ["Hide", "Sneak", "Pick Lock"], [], 0, ["Diplomat"], ["Fancy Meeting You Here", "Kiss the Ring", "Plots and Schemes", "Trust in Me", "Turncoat"], 2,
     ["Confuse Senses", "Improvise Weapon", "Parry", "Quick Shot"], "A go-between who works the factions with words and favours."),
    ("Exile", (1, -1, 0, 1, 1), 11, ["Avenger", "Schemer"], ["Chaos", "Infamy", "Loyalty", "Revenge"], ["Family", "Protector"],
     ["Sneak"], [], 0, ["Known by All"], ["Above It All", "Born to Be a King", "Fancy Paper", "Greatest of the Age", "I Bring You"], 2,
     ["Cleave", "Quick Shot", "Storm a Group", "Vicious Strike"], "A fallen noble cast out by a faction, known wherever they go."),
    ("Harrier", (0, -1, 2, 1, 0), 9, ["Competitive", "Dutiful"], ["Crime", "Discovery", "Infamy", "Wanderlust"], ["Friend", "Professional"],
     ["Acrobatics", "Sneak"], [], 0, [], ["Cross Country", "Don't Shoot the Messenger", "Fleet of Foot and Hand", "Parkour", "Smuggler's Path", "Traveler Extraordinaire"], 3,
     ["Disarm", "Harry a Group", "Quick Shot", "Trick Shot"], "A swift courier and smuggler who knows every path."),
    ("Heretic", (2, 0, -1, 1, 0), 9, ["Believer", "Healer"], ["Chaos", "Freedom", "Principles", "Protection"], ["Protector", "Watcher"],
     ["Counterfeit", "Sleight of Hand"], [], 0, ["Friends Indeed", "Hear Me!"], ["Center of the Universe", "Destroy Something Beautiful", "Devilish Charm", "You Shall Not Pass"], 1,
     ["Cleave", "Disarm", "Quick Shot", "Storm a Group"], "A preacher of a forbidden faith gathering followers."),
    ("Pirate", (1, 0, 0, 1, 0), 8, ["Merchant", "Rogue"], ["Crime", "Freedom", "Infamy", "Revenge"], ["Family", "Partner"],
     ["Acrobatics", "Blindside", "Pick Lock"], [], 0, ["Small Ship", "Sail On"], ["Eye for Treasure", "Plenty of Rum", "Sea Legs", "Swashbuckler"], 1,
     ["Parry", "Storm a Group", "Trick Shot", "Vicious Strike"], "A river raider and trader with a small boat of their own."),
    ("Prince", (-1, 1, 1, 1, 0), 7, ["Scion", "Trailblazer"], ["Crime", "Freedom", "Protection", "Wanderlust"], ["Family", "Peer"],
     ["Hide", "Sneak"], ["Acrobatics", "Blindside", "Counterfeit", "Disable Device", "Pick Lock", "Pickpocket", "Sleight of Hand"], 2, ["Heirloom Weapon", "Legacy"], ["Favored", "No Jail Can Hold Me", "One of Us", "Tall Tales"], 1,
     ["Confuse Senses", "Disarm", "Harry a Group", "Parry"], "An heir of a fallen house, carrying its legacy and its weapon."),
    ("Raconteur", (2, 1, 1, -1, -1), 8, ["Companion", "Legend"], ["Clean Paws", "Discovery", "Infamy", "Thrills"], ["Family", "Friend"],
     ["Counterfeit", "Pick Lock", "Pickpocket"], [], 0, ["Tools of the Trade"], ["Adoring Fans", "All Eyes on Me", "Quick Fingers", "Quicker Eyes", "Silver Tongue", "Sweet as Honey"], 2,
     ["Confuse Senses", "Disarm", "Improvise Weapon", "Vicious Strike"], "A performer and storyteller who wins crowds over."),
    ("Raider", (0, -1, 1, 0, 2), 9, ["Bandit", "Hero"], ["Chaos", "Crime", "Greed", "Loyalty"], ["Protector", "Watcher"],
     ["Acrobatics", "Blindside"], [], 0, [], ["Eye for Battle", "Fearsome Visage", "Ironhide", "Loot and Plunder", "Merciful Might", "Plan of Attack"], 3,
     ["Cleave", "Confuse Senses", "Storm a Group", "Vicious Strike"], "A fierce warrior who lives by raiding and plunder."),
    ("Ranger", (-1, 1, 1, 0, 1), 9, ["Cynic", "Loner"], ["Discovery", "Freedom", "Protection", "Revenge"], ["Protector", "Watcher"],
     ["Hide", "Sneak"], [], 0, [], ["Dirty Fighter", "Forager", "Poisons and Antidotes", "Silent Paws", "Slip Away", "Threatening Visage"], 3,
     ["Cleave", "Disarm", "Harry a Group", "Vicious Strike"], "A wilderness expert and hunter at home in the deep forest."),
    ("Ronin", (0, 1, 0, -1, 2), 11, ["Pilgrim", "Survivor"], ["Principles", "Revenge", "Thrills", "Wanderlust"], ["Partner", "Watcher"],
     ["Blindside"], [], 0, [], ["Always Armed", "Always Watching", "Fealty", "Knowing a Lord's Will", "The Rules of War", "Well-Mannered"], 3,
     ["Cleave", "Harry a Group", "Storm a Group", "Vicious Strike"], "A masterless warrior with a strict code."),
    ("Scoundrel", (1, -1, 0, 2, 0), 8, ["Arsonist", "Combative"], ["Chaos", "Crime", "Infamy", "Thrills"], ["Friend", "Partner"],
     ["Acrobatics", "Hide", "Sneak"], [], 0, [], ["Arsonist", "Better Lucky than Good", "Create to Destroy", "Danger Mask", "Daredevil", "It's a Distraction!"], 3,
     ["Confuse Senses", "Improvise Weapon", "Quick Shot", "Vicious Strike"], "A troublemaker who loves chaos, fire and danger."),
    ("Seeker", (-1, 1, 1, 1, 0), 8, ["Explorer", "Historian"], ["Discovery", "Greed", "Justice", "Wanderlust"], ["Partner", "Peer"],
     ["Acrobatics", "Disable Device", "Pick Lock"], [], 0, ["Word on the Street"], ["Adventurer Contract", "Never Lost", "Treasure Hunter", "Unstable Ground", "Watch the Signs"], 2,
     ["Confuse Senses", "Disarm", "Parry", "Trick Shot"], "An explorer of ruins and forgotten places."),
    ("Thief", (0, 0, 2, 1, -1), 6, ["Kleptomaniac", "Rebellious"], ["Ambition", "Freedom", "Greed", "Thrills"], ["Friend", "Professional"],
     [], ALL_FEATS, 4, [], ["Breaking and Entering", "Disappear Into the Dark", "Master Thief", "Nose for Gold", "Rope-a-Dope", "Small Hands"], 3,
     ["Confuse Senses", "Improvise Weapon", "Parry", "Trick Shot"], "A skilled burglar and pickpocket."),
    ("Tinker", (-1, 2, 1, 0, 0), 8, ["Perfectionist", "Radical"], ["Ambition", "Greed", "Protection", "Revenge"], ["Family", "Professional"],
     ["Counterfeit", "Disable Device", "Pick Lock"], [], 0, ["Repair", "Toolbox"], ["Big Pockets", "Dismantle", "Jury Rig", "Nimble Mind"], 1,
     ["Cleave", "Harry a Group", "Improvise Weapon", "Trick Shot"], "A clever artisan of mechanisms and craftsmanship."),
    ("Vagrant", (2, 1, -1, 0, 0), 9, ["Glutton", "Hustler"], ["Chaos", "Clean Paws", "Thrills", "Wanderlust"], ["Family", "Watcher"],
     ["Pick Lock", "Sleight of Hand"], [], 0, [], ["Charm Offensive", "Desperate Smile", "Instigator", "Let's Play", "Pleasant Facade", "Pocket Sand"], 3,
     ["Harry a Group", "Improvise Weapon", "Quick Shot", "Vicious Strike"], "A wandering rabble-rouser who talks their way through."),
]


def playbook(row):
    (name, stats, value, natures, drives, connections, fixed_feats, feat_choices, feats, fixed_moves, move_choices, moves, skills, summary) = row
    return {
        "type": "Playbooks",
        "name": name,
        "description": summary,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {"rootPlaybook": {
            "Stats": dict(zip(["Charm", "Cunning", "Finesse", "Luck", "Might"], stats), **{"Starting value": value}),
            "Choices": {
                "Natures": ", ".join(natures),
                "Drives": ", ".join(drives),
                "Connections": ", ".join(connections),
                "Fixed feats": ", ".join(fixed_feats),
                "Feat choices": ", ".join(feat_choices),
                "Feats to choose": feats,
                "Fixed moves": ", ".join(fixed_moves),
                "Move choices": ", ".join(move_choices),
                "Moves to choose": moves,
                "Weapon skills": ", ".join(skills),
            },
        }}}],
    }


def main():
    library = {
        "name": "Root playbooks",
        "description": "The playbooks of Root: The Roleplaying Game (Magpie Games), with their starting stats and Value and the names of the natures, drives, connections, roguish feats, moves and weapon skills each offers, for the creation and advance wizards. No rules text: read the moves in the book. Made with tools/root_playbooks.py.",
        "url": "/systems/root/root.json",
        "gamemaster": "",
        "entities": [playbook(row) for row in PLAYBOOKS],
    }
    Path(sys.argv[1]).write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(PLAYBOOKS), "playbooks")


main()
