"""Builds the Cities Without Number library from the game's CC0 SRD.

Kevin Crawford and Sine Nomine Publishing released the Cities Without Number
System Reference Document (signed 9.8.23) under CC0 1.0 Universal. Its
introduction lets anyone copy its text and tables, for VTTs and online
utilities among other uses, and asks only that such works are not presented
as official Sine Nomine products. The PDF is free on DriveThruRPG (product
452790).

The tables below were transcribed from the HTML editions of that SRD at
https://cwn.quadrifons.com/ and https://rpg.blulaktuko.net/cwn/srd.html
(read 2026-11-27). Effects are summarised in our own words. Run

    python3 -I tools/cwn_import.py systems/cwn/cwn.json
"""

import json
import sys

OUT = sys.argv[1]
SYSTEM = "CitiesWithoutNumber"


def entity(kind, name, description, ruleset, stats):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "images": {},
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: {"Stats": stats}}}],
    }


FIREARMS = [
    ("Light Pistol", "1d6", "10/80", "1d8", "x2", "15", "$200", "1", ""),
    ("Heavy Pistol", "1d8", "10/100", "1d6", "x3", "8", "$200", "1", ""),
    ("Advanced Bow", "1d8", "30/200", "1d8+1", "x3", "1", "$500", "2", "Reloads with a Move action, or On Turn with Shoot-1"),
    ("Rifle", "1d10+2", "200/400", "1d8", "x3", "10", "$1,000", "2", ""),
    ("Combat Rifle", "1d12", "100/300", "1d8", "x3", "30", "$2,500", "2", "Burst"),
    ("Submachine Gun", "1d8", "30/100", "1d6", "x2", "20", "$2,000", "1", "Burst"),
    ("Shotgun", "3d4", "10/30", "1d10", "x3", "2", "$200", "2", ""),
    ("Semi-Auto Shotgun", "3d4", "10/30", "1d10", "x3", "6", "$1,000", "2", ""),
    ("Combat Shotgun", "3d4", "10/30", "1d10", "x3", "12", "$3,000", "2", "Burst"),
    ("Sniper Rifle", "2d8", "1,000/2,000", "1d10", "x4", "1", "$3,000", "2", "Rifle stats unless fired from a stationary rest; reloads like the Advanced Bow"),
    ("Taser Pistol", "1d8", "10/15", "-", "-", "2", "$500", "1", "Non-lethal"),
    ("Automatic Rifle", "2d8", "200/400", "1d10", "x3", "10", "$10,000", "4", "Suppressive fire when braced or prone"),
]

MELEE = [
    ("Unarmed Attack", "1d2", "-", "1d6", "x1", "STR/DEX", "", "", "-", "Non-lethal unless you choose a lethal strike; add Punch skill to damage"),
    ("Knife", "1d4", "1/AC 15", "1d6", "x3", "STR/DEX", "10/20", "$20", "1", ""),
    ("Club", "1d4", "1/AC 18", "1d6", "x2", "STR", "10/20", "", "-", "Non-lethal"),
    ("Spear", "1d6", "2/AC 13", "1d8", "x3", "STR/DEX", "10/20", "$50", "1", ""),
    ("Sword", "1d8", "2/AC 13", "1d8", "x2", "STR/DEX", "", "$200", "1", ""),
    ("Big Sword", "2d6", "2/AC 15", "1d8", "x3", "STR", "", "$500", "-", ""),
    ("Big Club", "1d10", "2/AC 18", "1d8", "x3", "STR", "", "$100", "-", "Non-lethal"),
    ("Advanced Knife", "1d6", "2/AC 15", "1d8", "x3", "STR/DEX", "10/20", "$200", "1", ""),
    ("Advanced Sword", "1d10", "3/AC 15", "1d8", "x3", "STR/DEX", "", "$1,000", "1", ""),
    ("Advanced Big Sword", "2d8", "4/AC 15", "1d8", "x3", "STR", "", "$2,500", "-", ""),
    ("Advanced Club", "1d8", "2/AC 18", "1d8", "x3", "STR", "", "$500", "-", "Non-lethal"),
    ("Grenade, Frag", "2d6", "-", "1d8", "x2", "DEX", "10/30", "$100", "-", "Thrown at AC 10; 5 m radius, Evasion save for half"),
    ("Grenade, Gas", "1d10", "-", "1d2", "x2", "DEX", "10/30", "$50", "-", "Non-lethal; thrown at AC 10"),
    ("Grenade, Flash", "", "-", "1d2", "x2", "DEX", "10/30", "$50", "-", "Thrown at AC 10; blinds and stuns instead of damage"),
    ("Grenade, Smoke", "", "-", "1d2", "x2", "DEX", "10/30", "$25", "-", "Thrown at AC 10; fills the area with smoke"),
]

ARMOR = [
    ("Ordinary Clothing", "Armor", 10, 10, 0, 0, "0", "$25", "Subtle", ""),
    ("Reinforced Clothing", "Armor", 13, 10, 2, 0, "0", "$100", "Subtle", ""),
    ("War Harness", "Armor", 13, 14, 5, 0, "1", "$200", "Obvious", ""),
    ("Street Leathers", "Armor", 13, 12, 3, 0, "0", "$250", "Subtle", ""),
    ("Reinforced Longcoat", "Armor", 15, 13, 5, 1, "1", "$500", "Subtle", ""),
    ("Armored Clothing", "Armor", 16, 14, 5, 1, "2", "$1,000", "Subtle", ""),
    ("Plated Longcoat", "Armor", 17, 15, 5, 1, "3", "$2,000", "Obvious", "Heavy: -1 to Sneak and Exert checks"),
    ("Impact Jacket", "Armor", 12, 14, 8, 1, "1", "$1,000", "Obvious", ""),
    ("Light Armored Suit", "Suit", 16, 13, 5, 2, "2", "$5,000", "Obvious", "Needs a Contact or a special chance to buy"),
    ("Medium Armored Suit", "Suit", 18, 14, 10, 2, "3", "$10,000", "Obvious", "Needs a Contact or a special chance to buy"),
    ("Heavy Armored Suit", "Suit", 20, 18, 15, 3, "3", "$20,000", "Obvious", "Needs a Contact or a special chance to buy. Heavy: -1 to Sneak and Exert checks"),
    ("Riot Shield", "Accessory", 2, 4, 0, 0, "2", "$1,000", "Obvious", "Ignores the first Shock each round"),
    ("Absorption Plates", "Accessory", 2, 2, 3, 0, "1", "$500", "Obvious", "Heavy: -1 to Sneak and Exert checks. Not on suit armor"),
    ("Joint Reinforcement", "Accessory", 1, 1, 0, 0, "0", "$250", "Subtle", "Heavy: -1 to Sneak and Exert checks. Not on suit armor"),
]

CYBER = [
    ("Body", "Aesthetic Augmentation Suite", "$50K", "2", "Sight", 0, 0, "Charisma becomes 14, or +2 if it is already 14 or more (at most 18)."),
    ("Body", "Assisted Glide System", "$50K", "2", "Touch", 0, 0, "After a leap, glide at 30 m a round for up to 2 km; ignore up to 100 m of falling damage."),
    ("Body", "Banshee Module", "$30K", "1", "Medical", 0, 0, "Mimic sounds you hear; once a day a sonic blast deals 2d6 non-lethal damage in a 10 m line (Physical save)."),
    ("Body", "Cybernetic Infrastructure Baseline", "$20K", "0", "Medical", 0, 0, "Ignore cyber System Strain equal to 12 minus your Constitution."),
    ("Body", "Deadman Circuit", "$10K", "0.25", "Sight", 0, 0, "Cyber removed without the access codes fries unless the surgeon passes a difficulty 13 Int/Heal check."),
    ("Body", "Dermal Armor/Trauma Shielding", "$100K", "1", "Medical", 0, 1, "+1 Trauma Target. Needs Dermal Armor, and stacks with it."),
    ("Body", "Emergency Stabilization Factor", "$30K", "1", "Medical", 0, 0, "Stabilise automatically at 0 HP from injuries that are not instantly fatal; wake at 1 HP after the scene."),
    ("Body", "Fleshmod", "$20K", "1", "Medical", 0, 0, "Remodel the body within the human range."),
    ("Body", "Full Body Conversion", "$6M", "0", "Sight", 0, 6, "Constitution counts as 20 for System Strain, +6 Trauma Target, no Major Injuries; needs 12 hours of maintenance every two weeks."),
    ("Body", "Hemosynthetic Filter System", "$25K", "1", "Medical", 0, 0, "Nearly immune to natural disease and toxins; +2 to saves against weaponised toxins."),
    ("Body", "Holdout Cavity", "$10K", "1", "Medical", 0, 0, "Hide 2 Encumbrance of small items that don't count against your load."),
    ("Body", "Medical Support Readout", "$10K", "0.25", "Medical", 0, 0, "+2 to medical checks on you; +2 HP from each first aid or drug."),
    ("Body", "Recovery Support Unit", "$30K", "1", "Medical", 0, 0, "Soaks up to 4 System Strain from healing, recovering 1 a night."),
    ("Body", "Redundant Systems", "$15K", "1", "Medical", 0, 0, "Have this system critically damaged instead of taking a Major Injury. Each extra install costs 1 more strain."),
    ("Body", "Retribution Shield", "$50K", "1", "Touch", 0, 0, "For 1 System Strain, burst like a frag grenade around you; five minutes to reload. Not with suit armor."),
    ("Body", "Therapeutic Control Dampers", "$25K", "1", "Medical", 0, 0, "Ignore one implant side effect per installation."),
    ("Body", "Titan Gun System", "$100K", "1", "Sight", 0, 0, "Mount a man-portable Heavy weapon with two built-in magazines. Needs full body conversion or STR 18."),
    ("Body", "Viper Sting", "$25K", "0.5", "Medical", 0, 0, "Holds 4 doses; a toxin strike deals 1d12 (Trauma 1d10/x3) as an Execution Attack only."),
    ("Head", "Courier Memory", "$10K", "0.25", "Medical", 0, 0, "One unit of passphrase-locked cranial memory; -2 to find on medical scans."),
    ("Head", "Cranial Jack", "As cyber", "0.25", "Touch", 0, 0, "A socket for cyberdecks and jack-line gear. Removes the control board's -2 to drone rolls."),
    ("Head", "Discretion Insurance Unit", "$10K", "0.5", "Medical", 0, 0, "A cranial bomb keyed to codes; removing it is +2 difficulty and failure kills."),
    ("Head", "Eye Mod/Dazzler", "$15K", "0.5", "Medical", 0, 0, "For 1 System Strain, strobe a target within 5 m: -4 AC and hit for 1d6 rounds unless protected."),
    ("Head", "Eye Mod/Flechette Launcher", "$20K", "0.5", "Medical", 0, 0, "A light pistol in the eye, 10 m range, one shot; double damage on unaware melee targets."),
    ("Head", "Funes Complex", "$40K", "1", "Medical", 0, 0, "Once a day reroll a failed Int check; a natural 2 on an Int check always fails."),
    ("Head", "Medusa Implant", "$20K", "0.5", "Obvious", 0, 0, "Prehensile tendrils reaching 3 m and lifting 10 kg."),
    ("Head", "Neural Buffer", "As cyber", "0.25", "Medical", 0, 0, "3 extra HP per level that only soak cyberspace Stun and Kill damage; refreshes each hour."),
    ("Head", "Skull Citadel", "$100K", "2", "Medical", 0, 0, "Ignore most head Major Injuries; can be stabilised up to 10 minutes after death, at a cost to an attribute."),
    ("Skin", "Dermal Armor I", "$40K", "1", "Medical", 16, 1, "Base ranged and melee AC 16; +1 Trauma Target."),
    ("Skin", "Dermal Armor II", "$80K", "2", "Touch", 18, 1, "Base AC 18; +1 Trauma Target; ignore the first Shock each round."),
    ("Skin", "Dermal Armor III", "$200K", "3", "Sight", 20, 2, "Base AC 20; +2 Trauma Target; ignore the first Shock each round."),
    ("Skin", "Poseidon Implants", "$30K", "1", "Touch", 0, 0, "Stay under water indefinitely to 1 km depth; see 30 m under water."),
    ("Skin", "Sealed Systems Implant", "$15K", "1", "Medical", 0, 0, "Six hours of vacuum-suit protection."),
    ("Skin", "Sharkskin Electrodes", "$20K", "1", "Touch", 0, 0, "2d6 non-lethal shock each round while grappling; resist electricity."),
    ("Skin", "Skinmod", "$250", "0", "Sight", 0, 0, "Cosmetic tattoos, colours and textures."),
    ("Skin", "Skyborn Shielding", "$40K", "2", "Sight", 0, 0, "Sealed systems plus 30 m a round microgravity flight, for up to 72 hours."),
    ("Limb", "Body Blades I", "$10K", "1", "Medical", 0, 0, "Unarmed attacks deal 1d8, Shock 2/AC 15, Trauma 1d8/x3."),
    ("Limb", "Body Blades II", "$25K", "2", "Sight", 0, 0, "Unarmed attacks deal 2d6, Shock 4/AC 15, Trauma 1d10/x3."),
    ("Limb", "Cyberlimb", "$10K", "0.5", "Touch", 0, 0, "Carry one Encumbrance of non-weapon gear in each limb, free."),
    ("Limb", "Iron Hand Aegis", "$40K", "1", "Touch", 0, 0, "Once a scene, as an Instant action, deflect a ranged attack."),
    ("Limb", "Limbgun", "$30K", "1", "Touch", 0, 0, "A gun in the limb with +1 to hit; reloading is a Main Action."),
    ("Limb", "Muscle Fiber Replacement I", "$50K", "1", "Touch", 0, 0, "Strength becomes 14, or +2 if it is already 14 or more."),
    ("Limb", "Muscle Fiber Replacement II", "$200K", "2", "Sight", 0, 0, "Strength becomes 18; break ordinary doors as a Move action."),
    ("Limb", "Neolimb", "$25K", "1", "Sight", 0, 0, "An extra limb holding 1 Encumbrance of built-in tech; +2 Readied items."),
    ("Limb", "Omnihand", "$10K", "0.25", "Touch", 0, 0, "Built-in tools; once a day +1 on a tool check."),
    ("Limb", "Shock Fists", "$10K", "0.5", "Touch", 0, 0, "For 1 System Strain, unarmed attacks deal +1d8 electric damage for the scene."),
    ("Limb", "Stick Pads", "$15K", "0.5", "Touch", 0, 0, "Cling to walls and ceilings."),
    ("Limb", "Synthlimb", "$25K", "0.5", "Medical", 0, 0, "A cyberlimb that looks like flesh."),
    ("Sensory", "Active Sense Processor", "$50K", "1", "Medical", 0, 0, "+1 to your Wisdom modifier when noticing things (at most +2)."),
    ("Sensory", "Cyberears", "$10K", "0.25", "Touch", 0, 0, "A pair of artificial ears with hearing protection; ear mods cost half strain."),
    ("Sensory", "Cybereyes", "$10K", "0.25", "Sight", 0, 0, "A pair of artificial eyes with flash protection; eye mods cost half strain."),
    ("Sensory", "Ear Mod/Filter", "$10K", "0.5", "Medical", 0, 0, "Follow talk in crowds, hear whispers at 20 m, +2 to hearing Notice checks."),
    ("Sensory", "Ear Mod/Positional Detection", "$15K", "0.5", "Medical", 0, 0, "Pinpoint where sounds come from, even unseen shooters."),
    ("Sensory", "Ear Mod/Sonar", "$20K", "0.5", "Medical", 0, 0, "Sense surroundings out to 20 m in darkness."),
    ("Sensory", "Ear Mod/Tracer", "$10K", "0.5", "Medical", 0, 0, "Lock on to one voice within 20 m and follow it to 100 m."),
    ("Sensory", "Eye Mod/Impostor", "$10K", "1", "Medical", 0, 0, "Copy and store up to 12 retinal patterns."),
    ("Sensory", "Eye Mod/Infrared Vision", "$5K", "0.5", "Medical", 0, 0, "See heat; +1 Notice against warm-bodied creatures."),
    ("Sensory", "Eye Mod/Low Light Vision", "$5K", "0.5", "Medical", 0, 0, "See normally in anything but total darkness."),
    ("Sensory", "Eye Mod/Tactical View", "$10K", "0.5", "Medical", 0, 0, "+1 Notice when watching or searching; show feeds in your view."),
    ("Sensory", "Eye Mod/Zoom", "$10K", "0.5", "Medical", 0, 0, "See things within 500 m as if close; no long-range hit penalty."),
    ("Sensory", "Gunlink", "$25K", "1", "Touch", 0, 0, "Ignore range penalties and 2 points of cover or concealment penalties; one reroll per scene."),
    ("Sensory", "Headcomm", "$1K", "0.25", "Medical", 0, 0, "Text and voice comms within 100 m or over the phone grid."),
    ("Sensory", "Sensory Recorder", "$10K", "0.5", "Medical", 0, 0, "Record up to 180 minutes of what you sense."),
    ("Sensory", "Synthears", "$25K", "0.25", "Medical", 0, 0, "Cyberears that look natural."),
    ("Sensory", "Syntheyes", "$25K", "0.25", "Medical", 0, 0, "Cybereyes that look natural."),
    ("Medical", "Prosthetic Cyber I", "$5K", "1", "None", 0, 0, "Replaces a lost organ or limb with no extra benefit; mends some Major Injuries."),
    ("Medical", "Prosthetic Cyber II", "$15K", "0.25", "None", 0, 0, "A lighter prosthetic, easier on the body."),
    ("Medical", "Regulated Anagathic Substrate", "$200K", "1", "None", 0, 0, "Adds 1d4+2 decades of life; $50,000 a month to keep up."),
    ("Nerve", "Coordination Augment I", "$50K", "2", "Medical", 0, 0, "Dexterity becomes 14, or +2 if it is already 14 or more."),
    ("Nerve", "Coordination Augment II", "$200K", "3", "Touch", 0, 0, "Dexterity becomes 18 and Move rises by 10 m."),
    ("Nerve", "Enhanced Reflexes I", "$100K", "2", "Medical", 0, 0, "Once a scene, an extra Main Action outside cyberspace."),
    ("Nerve", "Enhanced Reflexes II", "$250K", "3", "Medical", 0, 0, "Once a scene, an extra Main and Move action; 1 System Strain to use it as an Instant."),
    ("Nerve", "Enhanced Reflexes III", "$750K", "4", "Touch", 0, 0, "Twice a scene (once a round), an extra Main and Move action; 1 System Strain to use it as an Instant."),
    ("Nerve", "Reaction Booster I", "$50K", "1", "Medical", 0, 0, "+2 to initiative; once a scene ignore Snap Attack penalties."),
    ("Nerve", "Reaction Booster II", "$100K", "2", "Medical", 0, 0, "Win initiative against anyone without automatic initiative; act in surprise rounds."),
    ("Nerve", "Remote Control Unit", "$10K", "2", "Touch", 0, 0, "Control 1 + Drive drones, with a bonus Move action each round for them (a Main Action for 1 System Strain)."),
    ("Nerve", "Skillplug Wiring", "$50K", "1", "Medical", 0, 0, "Skillplugs can go up to level-3."),
    ("Nerve", "Trajectory Optimization Node", "$50K", "1", "Medical", 0, 0, "Once a scene, as an Instant, turn a miss into a hit; ranged use needs Gunlink."),
    ("Nerve", "Zombie Wires", "$60K", "2", "Medical", 0, 0, "Keep acting at 0 HP for up to 6 rounds; 2 System Strain when it triggers. Needs a Body system."),
]

DECKS = [
    ("Cranial Jack Only", "As cyber", 0, 0, 0, 1, "-"),
    ("Scrap Deck", "$500", 1, 8, 5, 2, "1"),
    ("Tanto", "$5,000", 1, 10, 10, 3, "1"),
    ("Icepick", "$15,000", 2, 10, 10, 3, "1"),
    ("Synapse", "$30,000", 2, 11, 5, 4, "1"),
    ("Beowulf", "$60,000", 2, 13, 10, 4, "1"),
    ("Tizona", "$100,000", 3, 11, 10, 5, "1"),
    ("Taifu", "$250,000", 3, 13, 15, 5, "1"),
]

VERBS = [
    ("Activate", 1, 1, "Immediate", "Device, Cyber", "Switch a device or implant on for a moment, without controlling it."),
    ("Analyze", 0, 1, "Immediate", "Device, Data", "Learn what a device does, or the general topics of a datafile."),
    ("Append", 1, 0, "Immediate", "Data", "Add new information to a file without changing what is there."),
    ("Blind", 1, 0, "Ongoing", "Device, Cyber", "Cut a device's or implant's sensory input."),
    ("Deactivate", 1, 1, "Immediate", "Device, Cyber", "Shut a device or implant down."),
    ("Decrypt", 1, 0, "Immediate", "Data", "Unscramble a datafile or a radio transmission."),
    ("Defend", 0, 0, "Ongoing", "Device, Cyber", "Hostile hackers must beat you in an opposed check to hack the protected target."),
    ("Delude", 1, -1, "Ongoing", "Device", "Feed a device false sensor data."),
    ("Erase", 1, 1, "Immediate", "Data", "Delete a datafile and its nearby backups."),
    ("Frisk", 0, 1, "Immediate", "Cyber", "List the cyberware of a person within 30 m."),
    ("Ghost", 1, 0, "Ongoing", "Avatar", "A friendly avatar or Demon is unseen until it does more than move."),
    ("Glitch", 0, 2, "Ongoing", "Device, Cyber", "Switch a device or implant off for a short while."),
    ("Hijack", 1, -1, "Ongoing", "Device", "Take control of a device while the program runs."),
    ("Kill", 1, 0, "Immediate", "Avatar", "Deal lethal damage, with Traumatic Hits, to an enemy hacker's avatar. No effect on Demons."),
    ("Lock", 1, 1, "Ongoing", "Device, Data", "Lock an electronic device or an open node barrier."),
    ("Paralyze", 1, -2, "Ongoing", "Avatar", "Freeze an avatar or Demon; a human hacker is paralysed in the flesh too."),
    ("Replace", 1, 0, "Immediate", "Data", "Change one piece of a file to what you choose."),
    ("Sabotage", 1, -1, "Immediate", "Device, Cyber", "Make a device or implant damage or disable itself."),
    ("Sense", 0, 0, "Ongoing", "Device, Data", "Perceive what a device or implant senses."),
    ("Siege", 1, -2, "Ongoing", "Device", "Cut a device off the network for everyone but you."),
    ("Silence", 1, 1, "Ongoing", "Avatar", "Stop an avatar or Demon from sending messages, though it can still raise the alarm."),
    ("Stun", 0, 0, "Immediate", "Avatar", "Deal non-lethal damage to an avatar or Demon."),
    ("Terminate", 1, 0, "Immediate", "Program", "End a hostile running program; its past effects stay."),
    ("Unlock", 1, 1, "Immediate", "Device, Data", "Unlock an electronic device or a node barrier."),
]

SUBJECTS = [
    ("Avatar", "Avatar", 0, "A hacker's avatar, or a Demon guarding a network."),
    ("Barrier", "Data", 0, "A node barrier that stops avatars passing a connection."),
    ("Camera", "Device", 0, "Anything that sends video or sound, including cameras on defences."),
    ("Cyber", "Cyber", 0, "A cyber system in sight within 30 m, hacked without entering its node."),
    ("Datafile", "Data", 0, "A stored file, guarded by encryption and anti-tamper code."),
    ("Door", "Device", 0, "A door, shutter or hatch with an electronic lock or opener."),
    ("Drone", "Device", 0, "A drone; harder when someone is controlling it."),
    ("Machine", "Device", -1, "Any other hackable device, at +1 security."),
    ("Program", "Program", 0, "A hostile running program, usually Terminated."),
    ("Sensor", "Device", -1, "Any sensor, at +1 security."),
    ("Transmission", "Data", -2, "Radio traffic nearby, at -2 for wireless."),
    ("Turret", "Device", 0, "A security turret or other fixed automatic weapon."),
]

BACKGROUNDS = [
    ("Bum", "A street survivor who has lived on next to nothing.", "Survive", "Connect, Sneak", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Survive, Any Skill", "Any Combat, Survive, Connect, Sneak, Notice, Talk, Fix, Trade"),
    ("Bureaucrat", "Worked the paperwork of a city agency.", "Administer", "Connect, Talk", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Administer, Any Skill", "Any Skill, Connect, Talk, Notice, Know, Work, Lead, Sneak"),
    ("Clergy", "A minister of some faith, formal or not.", "Talk", "Heal, Lead", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Talk, Any Skill", "Any Skill, Heal, Lead, Connect, Know, Notice, Perform, Survive"),
    ("Coder", "Wrote and maintained code for somebody.", "Program", "Fix, Know", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Program, Any Skill", "Any Skill, Fix, Know, Connect, Talk, Notice, Work, Sneak"),
    ("Corp Security", "Armed muscle for a corp.", "Shoot", "Notice, Lead", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Shoot, Any Skill", "Any Combat, Notice, Lead, Connect, Talk, Survive, Drive, Sneak"),
    ("Corper", "A cog in a corp's machine.", "Administer", "Connect, Talk", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Administer, Any Skill", "Any Skill, Connect, Talk, Notice, Know, Work, Lead, Sneak"),
    ("Criminal", "A thief, mugger or worse.", "Sneak", "Connect, Notice", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Sneak, Any Skill", "Any Combat, Connect, Notice, Talk, Survive, Fix, Trade, Work"),
    ("Doctor", "A corp medic or a street doc.", "Heal", "Fix, Know", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Heal, Any Skill", "Any Skill, Fix, Know, Connect, Talk, Notice, Work, Survive"),
    ("Drone Jockey", "Ran drones on overwatch.", "Drive", "Fix, Notice", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Drive, Any Skill", "Any Combat, Fix, Notice, Connect, Talk, Program, Work, Sneak"),
    ("Ganger", "Rank and file of a street gang.", "Any Combat", "Connect, Notice", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Any Combat, Any Skill", "Any Combat, Connect, Notice, Talk, Survive, Fix, Trade, Work"),
    ("Laborer", "Took whatever day labor there was.", "Exert", "Fix, Notice", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Exert, Any Skill", "Any Combat, Fix, Notice, Connect, Talk, Survive, Work, Trade"),
    ("Law Enforcement", "Carried a badge, for what it is worth now.", "Notice", "Connect, Talk", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Notice, Any Skill", "Any Combat, Connect, Talk, Lead, Survive, Fix, Work, Sneak"),
    ("Manager", "Kept the cogs turning for a corp.", "Lead", "Connect, Talk", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Lead, Any Skill", "Any Skill, Connect, Talk, Notice, Know, Work, Administer, Sneak"),
    ("Outlander", "Born beyond the city.", "Survive", "Connect, Notice", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Survive, Any Skill", "Any Combat, Notice, Connect, Talk, Fix, Work, Trade, Sneak"),
    ("Performer", "A musician, actor or other artist.", "Perform", "Talk, Connect", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Perform, Any Skill", "Any Skill, Talk, Connect, Notice, Lead, Work, Survive, Sneak"),
    ("Soldier", "Served a government's army.", "Any Combat", "Notice, Lead", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Any Combat, Any Skill", "Any Combat, Notice, Lead, Connect, Talk, Survive, Fix, Work"),
    ("Spy", "Deep cover for a real employer.", "Sneak", "Connect, Notice", "+1 Any Stat, +2 Physical, +2 Physical, +2 Mental, Sneak, Any Skill", "Any Combat, Notice, Connect, Talk, Lead, Work, Fix, Survive"),
    ("Trader", "A peddler, hawker or dealer.", "Trade", "Talk, Connect", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Trade, Any Skill", "Any Skill, Connect, Talk, Notice, Lead, Work, Survive, Sneak"),
    ("Streetwalker", "Sold company, cheap or high-class.", "Talk", "Connect, Notice", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Talk, Any Skill", "Any Skill, Connect, Notice, Perform, Lead, Work, Survive, Sneak"),
    ("Technician", "Fixed things, freelance or for a corp.", "Fix", "Know, Program", "+1 Any Stat, +2 Mental, +2 Mental, +2 Physical, Fix, Any Skill", "Any Skill, Know, Program, Connect, Talk, Notice, Work, Survive"),
]

EDGES = [
    ("Educated", "One bonus skill, and one extra skill point each time you gain skill points."),
    ("Face", "Gain Connect. Once a game week, gain a temporary Acquaintance Contact of your choice."),
    ("Focused", "Gain an extra Focus pick. Can be taken more than once."),
    ("Ghost", "Gain Sneak. Fighting Withdrawal is an On Turn action; once a scene reroll a failed Sneak check; once a day move 10 m unseen."),
    ("Hacker", "Gain Program, a Cranial Jack, a scrap deck and eight program elements. An extra Main Action each round for hacking only."),
    ("Hard To Kill", "Roll 1d6+2 for each level's hit points. Base Trauma Target 7 instead of 6."),
    ("Killing Blow", "Gain a combat skill. +1 damage per two levels (rounded up), and +1 on the Trauma Die."),
    ("Masterful Expertise", "Once a scene, as an Instant action, reroll a failed non-combat skill check."),
    ("On Target", "Gain a combat skill. Your base attack bonus is your level instead of half your level."),
    ("Operator's Fortune", "Once a session, when something bad happens, roll 1d6: 1 no help, 2-5 avoided, 6 it falls on a foe."),
    ("Prodigy", "One attribute other than CON becomes 18 with a +3 modifier."),
    ("Veteran's Luck", "Once a scene, as an Instant action, turn a hit on you into a miss or your miss into a hit."),
    ("Voice of the People", "Gain both levels of Pop Idol and a Friend Contact tied to your art."),
    ("Wired", "Start with up to $200,000 of cyber installed free, with two months of maintenance paid."),
]

EDGE_SKILLS = {
    "Educated": "Any",
    "Face": "Connect",
    "Ghost": "Sneak",
    "Hacker": "Program",
    "Killing Blow": "Any combat",
    "On Target": "Any combat"
}

FOCI = [
    ("Ace Driver", "Drive", "Replace lost vehicles cheaply; reroll a failed driving or vehicle repair check once a scene.", "Gain Fix; your vehicles get +1 Speed and a free mod each."),
    ("Alert", "Notice", "Can't be surprised or hit by Execution Attacks; your side rolls initiative twice and keeps the better.", "You act first each round, unless another Alert character is there."),
    ("All Natural", "Any", "One bonus skill, +1 to one attribute modifier (at most +3), and no Major Injuries; most cyber is off limits.", ""),
    ("Armsmaster", "Stab", "Ready a stowed melee or thrown weapon as an Instant; add Stab to its damage and Shock.", "Melee Shock treats targets as AC 10; +1 to hit with melee and thrown weapons."),
    ("Assassin", "Sneak", "Hide a knife or pistol from anything short of a strip search, and draw it On Turn.", "Move and make an Execution Attack in the same round."),
    ("Authority", "Lead", "Once a day make an NPC go along with a harmless request (Cha/Lead against their Morale).", "Followers you lead add your Lead to Morale and hit rolls, and +1 to skill checks."),
    ("Close Combatant", "Any combat", "Fire pistols in melee without penalty, and ignore Shock from melee attackers.", "Melee Shock treats targets as AC 10; Fighting Withdrawal is On Turn."),
    ("Cyberdoc", "Fix, Heal", "A cyberdoc kit, install cyber at Heal-0, +2 on cyber surgery.", "Never fail an installation; maintenance cuts implant strain by 2."),
    ("Deadeye", "Shoot", "Ready a stowed ranged weapon as an Instant; add Shoot to ranged damage.", "Reload slow weapons On Turn, shoot in melee without penalty, auto-hit an object once a scene."),
    ("Diplomat", "Talk", "Speak the city's languages and learn new ones fast; reroll 1s on negotiation.", "Once a session turn an NPC's reaction one step friendlier."),
    ("Drone Pilot", "Drive, Fix", "A Remote Control Unit and free drones within the focus gear budget.", "Assume Command On Turn, a bonus Main Action a scene for drones, and +2 to hit for your drones."),
    ("Expert Programmer", "Program", "Keep level + 2 extra program elements; once a day rewrite a Subject.", "Program elements use half Memory; your deck gets +Program CPU."),
    ("Healer", "Heal", "Stabilise On Turn; Heal checks roll 3d6 and drop the lowest.", "Drugs you give heal double; first aid heals your whole group."),
    ("Henchkeeper", "Lead", "Recruit loyal henchmen, one per three levels.", "Henchmen fight like corp security; win over skilled NPCs you helped."),
    ("Many Faces", "Sneak", "Keep one alternate identity per three levels.", ""),
    ("Pop Idol", "Perform", "Once a week rally about 100 fans for a task, or take donations.", "More fans and money, and +1 Charisma (at most +2)."),
    ("Roamer", "Survive, Drive", "Know the region's languages, never get lost, and own vehicles within the gear budget.", "Once a scene reroll a failed travel or vehicle check."),
    ("Safe Haven", "Sneak", "Find a hidden safe house with an on-call medic after a week in a neighbourhood.", "Locals shield your havens; find ones with workshops or clinics."),
    ("Shocking Assault", "Punch or Stab", "Your weapon's Shock treats targets as AC 10.", "+2 Shock with melee and unarmed attacks; hits never deal less than the Shock."),
    ("Sniper's Eye", "Shoot", "Roll 3d6 and drop the lowest on ranged Execution Attacks and target shooting.", "Ranged Execution Attacks never miss; -4 on the save, double damage."),
    ("Specialist", "Any non-combat", "Roll 3d6 and drop the lowest on checks of the chosen skill.", "Roll 4d6 and drop the two lowest."),
    ("Tinker", "Fix", "Double Maintenance score and half-price mods.", "Fix counts one higher for mods; advanced mods need one less part."),
    ("Unarmed Combatant", "Punch", "Unarmed damage 1d6 to 1d12+1 by Punch level, Shock equal to Punch against AC 15, Trauma 1d6/x2.", "A missed punch still deals 1d6 plus Shock; Trauma Die 1d8."),
    ("Unique Gift", "", "One unusual implant, ability or gene-mod the GM agrees to.", ""),
    ("Unregistered", "", "No records in any database; banking and owning property are hard.", ""),
    ("Whirlwind Assault", "Stab or Punch", "Once a scene, On Turn, deal your Shock to every foe in melee range.", "Kill with a normal attack and gain one more attack that round."),
]


def main():
    items = []
    for name, dmg, rng, td, tr, mag, cost, enc, traits in FIREARMS:
        items.append(entity("Weapons", name, traits, "cwnWeapon", {
            "Skill": "Shoot", "Attribute": "DEX", "Damage": dmg, "Range": rng, "Trauma Die": td,
            "Trauma Rating": tr, "Shock": "-", "Mag": mag, "Cost": cost, "Enc": enc, "Traits": traits}))
    for name, dmg, shock, td, tr, attr, rng, cost, enc, traits in MELEE:
        skill = "Punch" if name == "Unarmed Attack" else "Stab"
        items.append(entity("Weapons", name, traits, "cwnWeapon", {
            "Skill": skill, "Attribute": attr, "Damage": dmg, "Range": rng, "Trauma Die": td,
            "Trauma Rating": tr, "Shock": shock, "Mag": "", "Cost": cost, "Enc": enc, "Traits": traits}))
    for name, cat, rac, mac, soak, tmod, enc, cost, subtle, note in ARMOR:
        items.append(entity("Armor", name, note, "cwnArmor", {
            "Category": cat, "Ranged AC": rac, "Melee AC": mac, "Soak": soak, "Trauma Mod": tmod,
            "Enc": enc, "Cost": cost, "Subtle": subtle}))
    for kind, name, cost, strain, conceal, base_ac, tmod, effect in CYBER:
        items.append(entity("Cyberware", name, effect, "cwnCyber", {
            "Type": kind, "Cost": cost, "Strain": strain, "Concealment": conceal,
            "Base AC": base_ac, "Trauma Mod": tmod}))
    for name, cost, access, memory, shielding, cpu, enc in DECKS:
        items.append(entity("Cyberdecks", name, "", "cwnDeck", {
            "Cost": cost, "Bonus Access": access, "Memory": memory, "Shielding": shielding, "CPU": cpu, "Enc": enc}))
    for name, access, mod, kind, subjects, effect in VERBS:
        items.append(entity("Programs", name, effect, "cwnProgram", {
            "Element": "Verb", "Access": access, "Mod": mod, "Duration": kind, "Targets": subjects}))
    for name, kind, mod, effect in SUBJECTS:
        items.append(entity("Programs", name, effect, "cwnProgram", {
            "Element": "Subject", "Access": 0, "Mod": mod, "Duration": "", "Targets": kind}))
    for name, effect in EDGES:
        items.append(entity("Edges", name, effect, "cwnEdge", {"Source": "SRD", "Bonus Skill": EDGE_SKILLS.get(name, ""), "Summary": effect}))
    for name, blurb, free, quick, growth, learning in BACKGROUNDS:
        text = blurb + " Free skill " + free + "; quick skills " + quick + "."
        items.append(entity("Backgrounds", name, text, "cwnBackground", {
            "Free Skill": free, "Quick Skills": quick, "Growth": growth, "Learning": learning}))
    for name, skill, one, two in FOCI:
        text = "Level 1: " + one + (" Level 2: " + two if two else "")
        items.append(entity("Foci", name, text, "cwnFocus", {"Bonus Skill": skill, "Levels": 2 if two else 1, "Summary": text}))
    library = {
        "name": "Cities Without Number SRD",
        "description": "Weapons, armor, cyberware, cyberdecks, program verbs and subjects, Edges, Foci and Backgrounds from the Cities Without Number System Reference Document by Kevin Crawford (Sine Nomine Publishing, 2023), dedicated to the public domain under CC0 1.0 Universal. Tables transcribed from the SRD's HTML editions; effects summarised in our own words. Not an official Sine Nomine product.",
        "url": "/systems/cwn/cwn.json",
        "gamemaster": "",
        "entities": items,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(len(items), "items")


main()
