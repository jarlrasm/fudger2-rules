"""Write the Star Wars Saga Edition library: species, heroic classes, feats and talents.

Saga Edition has no open game content. This library holds only game facts
(names, numbers, class lists, prerequisites) and short descriptions in our own
words, enough for the creation and level up wizards. Usage:

    python3 tools/swsaga_library.py systems/swsaga/swsaga.json
"""

import json
import sys

SYSTEM = "StarWarsSaga"
URL = "/systems/swsaga/swsaga.json"

ABILITIES = ["Str", "Dex", "Con", "Int", "Wis", "Cha"]

KNOWLEDGE = [
    "Knowledge Bureaucracy",
    "Knowledge Galactic Lore",
    "Knowledge Life Sciences",
    "Knowledge Physical Sciences",
    "Knowledge Social Sciences",
    "Knowledge Tactics",
    "Knowledge Technology",
]

SPECIES = [
    ("Human", "Medium", 6, {}, 1, 1, "Basic", "Adaptable and everywhere in the galaxy. One extra feat and one extra trained skill at 1st level."),
    ("Bothan", "Medium", 6, {"Dex": 2, "Con": -2}, 0, 0, "Basic, Bothese", "Spies and information brokers. Can reroll Gather Information checks and resist mind-affecting Force powers better."),
    ("Cerean", "Medium", 6, {"Int": 2, "Wis": 2, "Dex": -2}, 0, 0, "Basic, Cerean", "Calm thinkers with a binary brain. Reroll Initiative and use Wisdom in place of Intelligence for some Knowledge checks."),
    ("Duros", "Medium", 6, {"Dex": 2, "Int": 2, "Con": -2}, 0, 0, "Basic, Durese", "Born spacers and navigators. Reroll Pilot checks and see in the dark of space as in dim light."),
    ("Ewok", "Small", 4, {"Dex": 2, "Str": -2}, 0, 0, "Ewokese", "Small forest dwellers. Good at hiding and surviving in the wild, and treat Stealth and Survival as trained."),
    ("Gamorrean", "Medium", 6, {"Str": 2, "Con": 2, "Int": -2, "Cha": -2}, 0, 0, "Gamorrean", "Hulking brutes, often hired muscle. Strong and tough, with a bonus to Fortitude Defense."),
    ("Gungan", "Medium", 6, {"Dex": 2, "Int": -2, "Cha": -2}, 0, 0, "Basic, Gungan", "Amphibians from Naboo. Hold their breath for long, swim well and see well under water."),
    ("Ithorian", "Medium", 6, {"Wis": 2, "Cha": 2, "Dex": -2}, 0, 0, "Basic, Ithorese", "Peaceful herbivores with a booming bellow. Trained in Knowledge (Life Sciences) and good at Survival."),
    ("Kel Dor", "Medium", 6, {"Dex": 2, "Wis": 2, "Con": -2}, 0, 0, "Basic, Kel Dor", "Need a mask away from their home's atmosphere. See in low light and resist breathed toxins."),
    ("Mon Calamari", "Medium", 6, {"Int": 2, "Wis": 2, "Con": -2}, 0, 0, "Basic, Mon Calamarian", "Ocean-world engineers and starship captains. Breathe water, see in low light, and reroll Perception."),
    ("Quarren", "Medium", 6, {"Con": 2, "Wis": -2, "Cha": -2}, 0, 0, "Basic, Quarrenese", "Tentacled ocean people, at odds with the Mon Calamari. Breathe water and swim well."),
    ("Rodian", "Medium", 6, {"Dex": 2, "Wis": -2, "Cha": -2}, 0, 0, "Basic, Rodese", "Hunters and bounty hunters. See in low light and are good at tracking with Survival."),
    ("Sullustan", "Medium", 6, {"Dex": 2, "Con": -2}, 0, 0, "Basic, Sullustese", "Small-built pilots and navigators. See in the dark and reroll Climb checks."),
    ("Trandoshan", "Medium", 6, {"Str": 2, "Dex": -2}, 0, 0, "Dosh", "Reptilian hunters. See in the dark, regrow lost limbs and gain Force Points as they rise in level."),
    ("Twi'lek", "Medium", 6, {"Cha": 2, "Wis": -2}, 0, 0, "Basic, Ryl", "Head-tailed people from Ryloth. Persuasive and deceptive, and see in low light."),
    ("Wookiee", "Medium", 6, {"Str": 4, "Con": 2, "Dex": -2, "Wis": -2, "Cha": -2}, 0, 0, "Shyriiwook", "Huge, strong and loyal. Can fly into a rage, and climb well. Most can't speak Basic."),
    ("Zabrak", "Medium", 6, {}, 0, 0, "Basic, Zabrak", "Horned people known for their will. Reroll Perception checks and resist pain."),
]

CLASSES = [
    {
        "name": "Jedi",
        "hp": 30, "die": "1d10", "bab": "Fast", "ref": 1, "fort": 1, "will": 1, "trained": 2,
        "skills": ["Acrobatics", "Endurance", "Initiative", "Jump"] + KNOWLEDGE + ["Mechanics", "Perception", "Pilot", "Use the Force"],
        "feats": ["Force Sensitivity", "Weapon Proficiency (Lightsabers)", "Weapon Proficiency (Simple Weapons)"],
        "credits": "3d4", "times": 100,
        "trees": "Jedi Consular, Jedi Guardian, Jedi Sentinel, Lightsaber Combat",
        "text": "Guardians of peace who wield the Force and the lightsaber.",
    },
    {
        "name": "Noble",
        "hp": 18, "die": "1d6", "bab": "Medium", "ref": 1, "fort": 0, "will": 2, "trained": 6,
        "skills": ["Deception", "Gather Information", "Initiative"] + KNOWLEDGE + ["Perception", "Persuasion", "Pilot", "Ride", "Treat Injury", "Use Computer", "Use the Force"],
        "feats": ["Linguist", "Weapon Proficiency (Pistols)", "Weapon Proficiency (Simple Weapons)"],
        "credits": "3d4", "times": 400,
        "trees": "Influence, Inspiration, Leadership, Lineage",
        "text": "Leaders, diplomats and the well connected, who win with words and allies.",
    },
    {
        "name": "Scoundrel",
        "hp": 18, "die": "1d6", "bab": "Medium", "ref": 2, "fort": 0, "will": 1, "trained": 4,
        "skills": ["Acrobatics", "Deception", "Gather Information", "Initiative"] + KNOWLEDGE + ["Mechanics", "Perception", "Persuasion", "Pilot", "Stealth", "Use Computer", "Use the Force"],
        "feats": ["Point Blank Shot", "Weapon Proficiency (Pistols)", "Weapon Proficiency (Simple Weapons)"],
        "credits": "3d4", "times": 250,
        "trees": "Fortune, Misfortune, Slicer, Spacer",
        "text": "Smugglers, thieves and gamblers who live by luck and nerve.",
    },
    {
        "name": "Scout",
        "hp": 24, "die": "1d8", "bab": "Medium", "ref": 2, "fort": 1, "will": 0, "trained": 5,
        "skills": ["Climb", "Endurance", "Initiative", "Jump"] + KNOWLEDGE + ["Mechanics", "Perception", "Pilot", "Ride", "Stealth", "Survival", "Swim", "Use the Force"],
        "feats": ["Shake It Off", "Weapon Proficiency (Pistols)", "Weapon Proficiency (Rifles)", "Weapon Proficiency (Simple Weapons)"],
        "credits": "2d4", "times": 250,
        "trees": "Awareness, Camouflage, Fringer, Survivor",
        "text": "Explorers and trackers at home on the frontier.",
    },
    {
        "name": "Soldier",
        "hp": 30, "die": "1d10", "bab": "Fast", "ref": 1, "fort": 2, "will": 0, "trained": 3,
        "skills": ["Climb", "Endurance", "Initiative", "Jump", "Knowledge Tactics", "Knowledge Technology", "Mechanics", "Perception", "Pilot", "Swim", "Treat Injury", "Use Computer"],
        "feats": ["Armor Proficiency (Light)", "Armor Proficiency (Medium)", "Weapon Proficiency (Pistols)", "Weapon Proficiency (Rifles)", "Weapon Proficiency (Simple Weapons)"],
        "credits": "3d4", "times": 250,
        "trees": "Armor Specialist, Brawler, Commando, Weapon Specialist",
        "text": "Trained fighters who know every weapon and every armor.",
    },
]

J, N, SC, S, SO = "Jedi", "Noble", "Scoundrel", "Scout", "Soldier"

FEATS = [
    ("Acrobatic Strike", "Trained in Acrobatics", [J, SC], "After tumbling past a foe, your next attack on it gets +5."),
    ("Armor Proficiency (Light)", "", [SO], "Wear light armor without its penalty on attacks and skills."),
    ("Armor Proficiency (Medium)", "Armor Proficiency (Light)", [SO], "Wear medium armor without its penalty."),
    ("Armor Proficiency (Heavy)", "Armor Proficiency (Medium)", [SO], "Wear heavy armor without its penalty."),
    ("Bantha Rush", "Str 13, base attack +1", [SO], "After a melee hit, push the target back a square, or more for a bigger margin."),
    ("Burst Fire", "Str 13, Weapon Proficiency (Heavy Weapons)", [SO], "Fire a short burst with an autofire weapon at one target for extra damage."),
    ("Careful Shot", "Point Blank Shot, base attack +2", [SC, S, SO], "Aiming gives another +1 on the attack."),
    ("Charging Fire", "Base attack +4", [SO], "Charge with a ranged weapon and fire at the end of the move."),
    ("Cleave", "Str 13, Power Attack", [J, SO], "When you drop a foe in melee, make an extra attack on another next to you."),
    ("Combat Reflexes", "", [J, S, SO], "Make more attacks of opportunity each round, using your Dexterity."),
    ("Coordinated Attack", "Base attack +2", [N, SO], "Aid another's attack or defense more easily."),
    ("Cybernetic Surgery", "Trained in Treat Injury", [N, S], "Fit cybernetic parts to a patient."),
    ("Deadeye", "Point Blank Shot, Precise Shot, base attack +4", [SC, S, SO], "After aiming, your ranged attack adds another die of damage."),
    ("Dodge", "Dex 13", [J, SC, S, SO], "+1 to Reflex Defense against one chosen attacker each round."),
    ("Double Attack", "Base attack +6, proficient with the weapon", [J, S, SO], "Attack twice in a full attack with one weapon group, at -5 each."),
    ("Dual Weapon Mastery I", "Dex 13, base attack +1", [J, SC, S, SO], "Fighting with two weapons costs only -5 on each attack."),
    ("Dual Weapon Mastery II", "Dex 15, Dual Weapon Mastery I, base attack +6", [J, SC, S, SO], "Two-weapon penalty drops to -2."),
    ("Dual Weapon Mastery III", "Dex 17, Dual Weapon Mastery II, base attack +11", [J, SC, S, SO], "No penalty for fighting with two weapons."),
    ("Exotic Weapon Proficiency", "Base attack +1", [SO], "Proficiency with one exotic weapon."),
    ("Extra Rage", "Rage species trait", [], "Rage one more time a day."),
    ("Extra Second Wind", "Base attack +1", [J, N, S, SO], "Catch one more Second Wind a day."),
    ("Far Shot", "Point Blank Shot", [SC, S, SO], "Range penalties are halved."),
    ("Force Boon", "Force Sensitivity", [J], "Gain three more Force Points each level."),
    ("Force Sensitivity", "Not a droid", [J], "You can feel the Force: use Use the Force trained and take Force talents and Force Training."),
    ("Force Training", "Force Sensitivity, trained in Use the Force", [J], "Learn Force powers: 1 plus your Wisdom modifier, at least one."),
    ("Great Cleave", "Str 13, Cleave, Power Attack, base attack +4", [J, SO], "Cleave as often as you drop foes."),
    ("Improved Charge", "Dex 13, Dodge, Mobility, base attack +1", [J, SO], "Charge without moving in a straight line."),
    ("Improved Damage Threshold", "", [J, S, SO], "+5 to your damage threshold."),
    ("Improved Defenses", "", [N, S, SO], "+1 to Reflex, Fortitude and Will Defense."),
    ("Improved Disarm", "Int 13, Melee Defense", [J, N, SO], "+5 on disarm attempts, and a failed disarm doesn't provoke a counter."),
    ("Linguist", "Int 13", [N], "Learn more languages: 1 plus your Intelligence modifier."),
    ("Martial Arts I", "Base attack +1", [J, S, SO], "Unarmed attacks deal a bigger die and give +1 to Reflex Defense."),
    ("Martial Arts II", "Martial Arts I, base attack +3", [J, S, SO], "Unarmed damage and the Reflex bonus rise again."),
    ("Martial Arts III", "Martial Arts II, base attack +6", [J, S, SO], "Unarmed damage and the Reflex bonus rise once more."),
    ("Melee Defense", "Int 13", [J, N, SO], "Trade melee attack bonus for Reflex Defense."),
    ("Mighty Swing", "Str 13", [J, SO], "Spend two swift actions to add a die of melee damage."),
    ("Mobility", "Dex 13, Dodge", [J, SC, S, SO], "+5 to Reflex Defense against attacks of opportunity when you move."),
    ("Pin", "Str 13, base attack +1", [SO], "Pin a grabbed foe so it can't act."),
    ("Point Blank Shot", "", [SC, S, SO], "+1 on ranged attacks and damage at point blank range."),
    ("Power Attack", "Str 13", [J, SO], "Trade melee attack bonus for extra damage."),
    ("Powerful Charge", "Medium or larger, base attack +1", [J, SO], "Charges hit harder."),
    ("Precise Shot", "Point Blank Shot", [SC, S, SO], "Fire into melee without the -5 penalty."),
    ("Quick Draw", "Base attack +1", [N, SC, S, SO], "Draw or holster a weapon as a swift action."),
    ("Rapid Shot", "Str 13, base attack +1", [SC, S, SO], "Take -2 on a ranged attack for an extra die of damage."),
    ("Rapid Strike", "Base attack +1", [J, SO], "Take -2 on a melee attack for an extra die of damage."),
    ("Running Attack", "Dex 13", [S, SO], "Move both before and after your attack."),
    ("Shake It Off", "Con 13, trained in Endurance", [S, SO], "Spend two swift actions to move up the condition track."),
    ("Skill Focus", "", [N, SC, S], "+5 on one trained skill. Tick Focus on the skill."),
    ("Skill Training", "", [N, SC, S], "Become trained in one more class skill."),
    ("Sniper", "Point Blank Shot, Precise Shot, base attack +4", [SC, S, SO], "Ignore soft cover with ranged attacks."),
    ("Strong in the Force", "Force Sensitivity", [J], "Roll d8s instead of d6s when you spend a Force Point on a Force power."),
    ("Surgical Expertise", "Trained in Treat Injury", [N, S], "Perform surgery in far less time."),
    ("Toughness", "", [J, S, SO], "+1 hit point per level."),
    ("Trip", "Int 13, Melee Defense", [J, SO], "Knock a foe prone with a melee attack."),
    ("Triple Attack", "Double Attack with the weapon, base attack +11", [J, S, SO], "Attack three times in a full attack with one weapon group."),
    ("Triple Crit", "Proficient with the weapon, base attack +8", [J, S, SO], "Critical hits with one weapon group deal triple damage."),
    ("Vehicular Combat", "Trained in Pilot", [SC, S, SO], "Negate one hit on your vehicle a round with a Pilot check."),
    ("Weapon Finesse", "Base attack +1", [J, SC, S, SO], "Use Dexterity instead of Strength on light melee and lightsaber attacks."),
    ("Weapon Focus", "Proficient with the weapon group", [J, SC, S, SO], "+1 on attacks with one weapon group."),
    ("Weapon Proficiency (Advanced Melee Weapons)", "", [J, SO], "Use vibroblades, force pikes and other advanced melee weapons without the -5 penalty."),
    ("Weapon Proficiency (Heavy Weapons)", "", [SO], "Use heavy weapons without the -5 penalty."),
    ("Weapon Proficiency (Lightsabers)", "", [J], "Use lightsabers without the -5 penalty."),
    ("Weapon Proficiency (Pistols)", "", [N, SC, S, SO], "Use pistols without the -5 penalty."),
    ("Weapon Proficiency (Rifles)", "", [S, SO], "Use rifles without the -5 penalty."),
    ("Weapon Proficiency (Simple Weapons)", "", [J, N, SC, S, SO], "Use simple weapons without the -5 penalty."),
]

TALENTS = [
    (J, "Jedi Consular", "Adept Negotiator", "", "Use Persuasion to lower a foe's will to fight, moving it down the condition track."),
    (J, "Jedi Consular", "Force Persuasion", "", "Use Use the Force in place of Persuasion."),
    (J, "Jedi Consular", "Master Negotiator", "Adept Negotiator", "Adept Negotiator moves the target one more step."),
    (J, "Jedi Consular", "Skilled Advisor", "", "Give an ally a bonus on a skill check with a full-round action."),
    (J, "Jedi Guardian", "Acrobatic Recovery", "", "Use Acrobatics to land on your feet when knocked prone."),
    (J, "Jedi Guardian", "Battle Meditation", "", "Spend a Force Point to give allies near you +1 on attacks for the encounter."),
    (J, "Jedi Guardian", "Elusive Target", "", "Pick one foe in melee with you; it takes -2 on attacks against you."),
    (J, "Jedi Guardian", "Force Intuition", "", "Use Use the Force in place of Initiative."),
    (J, "Jedi Guardian", "Resilience", "", "Move up the condition track with a full-round action, twice a day."),
    (J, "Jedi Sentinel", "Clear Mind", "", "Dark Side Sense and similar powers have trouble finding you."),
    (J, "Jedi Sentinel", "Dark Side Sense", "", "Reroll Use the Force checks to sense the dark side."),
    (J, "Jedi Sentinel", "Dark Side Scourge", "Dark Side Sense", "Extra damage against foes with a Dark Side Score."),
    (J, "Jedi Sentinel", "Force Haze", "", "Hide a group of people from sight with a Use the Force check."),
    (J, "Jedi Sentinel", "Resist the Dark Side", "", "+5 on defenses against dark side Force powers."),
    (J, "Lightsaber Combat", "Block", "", "Spend a Force Point or a Use the Force check to negate a melee attack."),
    (J, "Lightsaber Combat", "Deflect", "", "Use the Force to negate a ranged attack while holding a lit lightsaber."),
    (J, "Lightsaber Combat", "Lightsaber Defense", "", "+1 to Reflex Defense while you hold a lit lightsaber; take it up to three times."),
    (J, "Lightsaber Combat", "Lightsaber Throw", "", "Throw your lightsaber and call it back with the Force."),
    (J, "Lightsaber Combat", "Redirect Shot", "Deflect", "Turn a deflected shot back at a target."),
    (J, "Lightsaber Combat", "Weapon Specialization (Lightsabers)", "Weapon Focus (Lightsabers)", "+2 damage with lightsabers."),
    (N, "Influence", "Presence", "", "Use Persuasion to intimidate as a standard action."),
    (N, "Influence", "Demand Surrender", "Presence", "Make a badly hurt foe give up with Persuasion."),
    (N, "Influence", "Weaken Resolve", "Presence", "A foe you hurt may flee instead of fighting on."),
    (N, "Influence", "Improved Weaken Resolve", "Weaken Resolve", "Weaken Resolve works on more foes."),
    (N, "Inspiration", "Bolster Ally", "", "Move an ally up the condition track and give temporary hit points."),
    (N, "Inspiration", "Ignite Fervor", "Bolster Ally", "When you hit, an ally gets extra damage on their next attack."),
    (N, "Inspiration", "Inspire Confidence", "", "Allies who can see you get +1 on attacks and skill checks."),
    (N, "Inspiration", "Inspire Haste", "Inspire Confidence", "An ally may take an extra move action."),
    (N, "Inspiration", "Inspire Zeal", "Inspire Confidence", "Allies' damage moves foes further down the condition track."),
    (N, "Leadership", "Born Leader", "", "Allies in line of sight get +1 on attacks."),
    (N, "Leadership", "Coordinate", "", "Allies aiding each other give a bigger bonus."),
    (N, "Leadership", "Distant Command", "Born Leader", "Your talents reach allies who only hear you over a comlink."),
    (N, "Leadership", "Fearless Leader", "Born Leader", "Allies near you resist fear."),
    (N, "Leadership", "Rally", "", "Allies get +2 to their defenses until your next turn."),
    (N, "Leadership", "Trust", "", "An ally may take your next turn's action out of order."),
    (N, "Lineage", "Connections", "", "Find gear and help more easily through your contacts."),
    (N, "Lineage", "Educated", "", "Make any Knowledge check untrained, and reroll one."),
    (N, "Lineage", "Spontaneous Skill", "Educated", "Once a day, act as if trained in one skill."),
    (N, "Lineage", "Wealth", "", "Gain credits each level."),
    (SC, "Fortune", "Fool's Luck", "", "Spend a Force Point for a bonus to attacks, skills or defenses for a round."),
    (SC, "Fortune", "Fortune's Favor", "", "After a critical hit, take an extra standard action."),
    (SC, "Fortune", "Gambler", "", "+2 on gambling checks."),
    (SC, "Fortune", "Knack", "", "Once a day, reroll a skill check and keep the better."),
    (SC, "Fortune", "Lucky Shot", "", "Once a day, reroll an attack and keep the better."),
    (SC, "Fortune", "Avert Disaster", "Lucky Shot", "Once a day, turn a critical hit on you into a normal hit."),
    (SC, "Misfortune", "Dastardly Strike", "", "A hit on a flat-footed foe moves it down the condition track."),
    (SC, "Misfortune", "Disruptive", "", "Foes near you can't use their reactions well."),
    (SC, "Misfortune", "Skirmisher", "", "+1 on attacks after you move this turn."),
    (SC, "Misfortune", "Sneak Attack", "", "+1d6 damage against foes denied their Dexterity bonus; take it up to ten times."),
    (SC, "Misfortune", "Walk the Line", "", "Shoot near a foe to make it flat-footed."),
    (SC, "Slicer", "Gimmick", "", "Rig a quick trick with Mechanics or Use Computer."),
    (SC, "Slicer", "Master Slicer", "", "Reroll Use Computer checks to slice into systems."),
    (SC, "Slicer", "Trace", "", "Find where a signal or transmission comes from."),
    (SC, "Slicer", "Electronic Forgery", "", "Make fake records and IDs that hold up better."),
    (SC, "Slicer", "Electronic Sabotage", "", "Leave a hidden fault in a system you sliced."),
    (SC, "Spacer", "Hyperdriven", "", "+1 on Initiative and Pilot in starships, for each other Spacer talent."),
    (SC, "Spacer", "Spacehound", "", "No penalty in zero gravity, and easier to find your way in space."),
    (SC, "Spacer", "Starship Raider", "", "+1 on attacks aboard starships and space stations."),
    (SC, "Spacer", "Stellar Warrior", "", "Ship weapons you fire hit a little harder."),
    (S, "Awareness", "Acute Senses", "", "Reroll Perception checks."),
    (S, "Awareness", "Expert Tracker", "Acute Senses", "Track at full speed without penalty."),
    (S, "Awareness", "Improved Initiative", "Acute Senses", "Reroll Initiative checks."),
    (S, "Awareness", "Keen Shot", "", "No penalty against targets with concealment."),
    (S, "Awareness", "Uncanny Dodge I", "", "Keep your Dexterity bonus to Reflex when caught flat-footed."),
    (S, "Awareness", "Uncanny Dodge II", "Uncanny Dodge I", "You can't be flanked."),
    (S, "Camouflage", "Hidden Movement", "Improved Stealth", "Move at full speed while sneaking."),
    (S, "Camouflage", "Improved Stealth", "", "Reroll Stealth checks."),
    (S, "Camouflage", "Total Concealment", "Hidden Movement", "Your concealment counts as total concealment."),
    (S, "Camouflage", "Dig In", "", "Cover you take gives more protection."),
    (S, "Camouflage", "Extended Ambush", "", "Stay hidden after the first attack of an ambush."),
    (S, "Fringer", "Barter", "", "Buy for less and sell for more."),
    (S, "Fringer", "Fringe Savant", "", "Reroll one skill check a day on the frontier."),
    (S, "Fringer", "Long Stride", "", "+2 squares of speed in light or no armor."),
    (S, "Fringer", "Jury-Rigger", "", "Patch a broken device back into working order for a while."),
    (S, "Survivor", "Evasion", "", "Take half damage from an area attack that hits, none if it misses."),
    (S, "Survivor", "Extreme Effort", "", "Spend two swift actions for +5 on a Strength check."),
    (S, "Survivor", "Sprint", "", "Run five times your speed."),
    (S, "Survivor", "Surefooted", "", "Move through difficult terrain at full speed."),
    (SO, "Armor Specialist", "Armored Defense", "", "Use the better of your level and your armor bonus for Reflex Defense. Tick Armored Defense on the sheet."),
    (SO, "Armor Specialist", "Improved Armored Defense", "Armored Defense", "Armor adds half its bonus on top of your level."),
    (SO, "Armor Specialist", "Juggernaut", "Armored Defense", "Your armor doesn't slow you down."),
    (SO, "Armor Specialist", "Second Skin", "Armored Defense", "Armor's Reflex and Fortitude bonuses each rise by 1."),
    (SO, "Armor Specialist", "Armor Mastery", "Armored Defense", "Armor's maximum Dexterity bonus rises by 1."),
    (SO, "Brawler", "Expert Grappler", "", "+2 on grapple checks."),
    (SO, "Brawler", "Gun Club", "", "Club with a ranged weapon as if proficient."),
    (SO, "Brawler", "Melee Smash", "", "+1 damage on melee attacks."),
    (SO, "Brawler", "Stunning Strike", "Melee Smash", "A melee hit that beats the damage threshold moves the foe two steps down."),
    (SO, "Brawler", "Unbalance Opponent", "Expert Grappler", "Foes you grapple can't use their Strength bonus against you."),
    (SO, "Commando", "Battle Analysis", "", "Learn which foes are already hurt."),
    (SO, "Commando", "Cover Fire", "Battle Analysis", "Shoot to give allies +1 to Reflex Defense."),
    (SO, "Commando", "Demolitionist", "", "Set charges that do more damage."),
    (SO, "Commando", "Draw Fire", "", "Foes take -2 when they attack anyone but you."),
    (SO, "Commando", "Harm's Way", "", "Take an attack meant for an ally next to you."),
    (SO, "Commando", "Indomitable", "", "Once a day, move up the condition track to normal."),
    (SO, "Commando", "Tough as Nails", "", "Catch one more Second Wind a day."),
    (SO, "Weapon Specialist", "Devastating Attack", "Weapon Focus", "Treat a target's damage threshold as 5 lower with one weapon group."),
    (SO, "Weapon Specialist", "Penetrating Attack", "Weapon Focus", "Ignore 5 points of damage reduction with one weapon group."),
    (SO, "Weapon Specialist", "Weapon Specialization", "Weapon Focus", "+2 damage with one weapon group."),
    (SO, "Weapon Specialist", "Greater Weapon Specialization", "Weapon Specialization", "Another +2 damage with that group."),
    (SO, "Weapon Specialist", "Greater Weapon Focus", "Weapon Focus", "Another +1 on attacks with that group."),
]


def entry(kind, name, description, ruleset, stats, image):
    return {
        "type": kind,
        "name": name,
        "description": description,
        "rulesets": [{"system": SYSTEM, "implementation": {ruleset: {"Stats": stats}}}],
        "images": {image: "image/svg+xml"},
    }


def mods_text(mods):
    return ", ".join(("+" if v > 0 else "") + str(v) + " " + k for k, v in mods.items()) or "none"


def species_entries():
    for name, size, speed, mods, feats, skills, languages, text in SPECIES:
        stats = {"Size": size, "Speed": speed, "Bonus Feats": feats, "Bonus Skills": skills, "Languages": languages}
        for ability in ABILITIES:
            stats[ability] = mods.get(ability, 0)
        description = text + " Abilities: " + mods_text(mods) + "."
        yield entry("Species", name, description, "sagaSpecies", stats, "/systems/icons/heritage.svg")


def class_entries():
    for c in CLASSES:
        stats = {
            "Kind": "Heroic",
            "Hit Points": c["hp"],
            "Hit Die": c["die"],
            "Base Attack": c["bab"],
            "Reflex": c["ref"],
            "Fortitude": c["fort"],
            "Will": c["will"],
            "Trained Skills": c["trained"],
            "Class Skills": ", ".join(c["skills"]),
            "Starting Feats": ", ".join(c["feats"]),
            "Credits": c["credits"],
            "Credits Times": c["times"],
            "Talent Trees": c["trees"],
        }
        yield entry("Classes", c["name"], c["text"], "sagaClass", stats, "/systems/icons/role.svg")


def feat_entries():
    for name, prerequisites, classes, text in FEATS:
        stats = {"Prerequisites": prerequisites, "Bonus Feat For": ", ".join(classes)}
        yield entry("Feats", name, text, "sagaFeat", stats, "/systems/icons/talent.svg")


def talent_entries():
    for cls, tree, name, prerequisites, text in TALENTS:
        stats = {"Class": cls, "Talent Tree": tree, "Prerequisites": prerequisites}
        yield entry("Talents", name, text, "sagaTalent", stats, "/systems/icons/talent.svg")


def main():
    out = sys.argv[1]
    entities = list(species_entries()) + list(class_entries()) + list(feat_entries()) + list(talent_entries())
    names = [(e["type"], e["name"]) for e in entities]
    assert len(names) == len(set(names)), "duplicate names"
    library = {
        "name": "Star Wars Saga Edition",
        "description": "Species, heroic classes, feats and talents of Star Wars Saga Edition, as game facts and short summaries in our own words for the creation and level up wizards. Not open content: look up the full rules in the Saga Edition Core Rulebook.",
        "url": URL,
        "gamemaster": "",
        "entities": entities,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=1, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
