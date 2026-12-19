#!/usr/bin/env python3
"""Write systems/stonetop/stonetop.json: moves, gear, beasts, steading improvements and playbooks.

The moves, gear, beasts and improvements are condensed from the Stonetop preview
playkit by Jeremy Strandberg (Lampblack & Brimstone): "Play Reference - Moves & Gear"
and "Playbook - Steading". Stonetop's text is released under the Creative Commons
Attribution-ShareAlike 4.0 licence (stated in the publisher's free "Running Stonetop"
preview), and some moves come from Dungeon World by Sage LaTorra and Adam Koebel
(CC BY 3.0). This library is shared under CC BY-SA 4.0 too. No art is used.

Changes: the texts are shortened and reworded, and split into the sheet's fields.
The playbooks carry only their max HP and damage die, with our own one-line summaries.
"""
import json
import pathlib

SYSTEM = "Stonetop"
OUT = pathlib.Path(__file__).resolve().parent.parent / "systems" / "stonetop" / "stonetop.json"

MOVES = [
    ("Basic", "Aid", "", "When you help someone who has not yet rolled, the GM picks 1: they can accomplish more than they could alone, or they gain advantage on their roll. Either way, you are exposed to any risk, cost or consequence of their roll."),
    ("Basic", "Clash", "STR", "When you fight in melee or close quarters, roll +STR. On a 10+, your maneuver works (deal your damage) and pick 1: avoid, prevent or counter your enemy's attack; or strike hard and fast for 1d6 extra damage, but suffer your enemy's attack. On a 7-9, your maneuver mostly works (deal your damage), but you suffer your enemy's attack.\n\nWhen your attack could hurt several foes, roll once and roll damage for each. When you gang up on a foe, one of you rolls and the others Aid; one rolls damage, +1 per capable attacker after the first."),
    ("Basic", "Defend", "CON", "When you take up a defensive stance or jump in to protect others, roll +CON. On a 10+, hold 3 Readiness (4 with a shield); on a 7-9, hold 1 (2 with a shield). Spend Readiness 1 for 1 to: suffer an attack's damage or effects instead of your ward; halve an attack's effect or damage; draw all attention from your ward to yourself; or strike back at an attacker (deal your damage, with disadvantage). When you go on the offense, stop focusing on defense, or the threat passes, lose any Readiness you hold."),
    ("Basic", "Defy Danger", "", "When danger looms, the stakes are high, and you do something chancy that no other move covers, roll: +STR to power through or test your might, +DEX for speed, agility or finesse, +CON to endure or hold steady, +INT to apply expertise or enact a clever plan, +WIS to exert willpower or rely on your senses, +CHA to charm, bluff, impress or fit in. On a 10+, you pull it off as well as one could hope; on a 7-9, you can do it, but the GM offers a lesser success, a cost or a consequence (maybe a choice between them, or a chance to back down)."),
    ("Basic", "Let Fly", "DEX", "When you calmly take an easy shot with a ranged weapon, deal your damage. If the shot is tricky or you're under pressure, roll +DEX. On a 10+, you have a clear shot: deal your damage. On a 7-9, pick 1: deal your damage but deplete your ammo; hold steady and deal your damage when the moment arrives; move to get a clear shot, exposing yourself or giving up some advantage, then deal your damage; or rush the shot and deal your damage, with a cost or complication of the GM's choice."),
    ("Basic", "Interfere", "", "When you try to foil another PC's action and neither of you backs down, roll the stat that fits (as for Defy Danger). On a 10+, they pick 1: do it anyway with disadvantage on their roll, or relent and let their move be foiled. On a 7-9, the same, but you are left off balance, exposed or otherwise vulnerable."),
    ("Basic", "Know Things", "INT", "When you consult your accumulated knowledge, roll +INT. On a 10+, the GM tells you something interesting and useful about the topic; on a 7-9, something interesting, and it's on you to make it useful. Either way the GM might ask how you know it."),
    ("Basic", "Persuade (NPCs)", "CHA", "When you press or entice an NPC, say what you want them to do (or not do). If they have reason to resist, roll +CHA. On a 10+, they do as you want or reveal the easiest way to convince them; on a 7-9, they reveal something you can do to convince them, likely costly, tricky or distasteful."),
    ("Basic", "Persuade (PCs)", "CHA", "When you press or entice a PC and they resist, ask their player whether you could possibly get them to do it. If not, let it drop. If so, roll +CHA. On a 10+, they mark XP if they do what you want, and if they don't they reveal how you could convince them; on a 7-9, they mark XP if they do it, but may refuse or make a counter-offer."),
    ("Basic", "Seek Insight", "WIS", "When you study a situation or person, looking to the GM for insight, roll +WIS. On a 10+, ask 3 questions; on a 7-9, ask 1. Either way, gain advantage on your next move that acts on the answers. What happened here? What is about to happen? What should I be on the lookout for? What here is useful or valuable to me? Who or what is really in control here? What here is not what it appears to be?"),
    ("Special", "Advantage and Disadvantage", "", "With advantage, roll an extra die and drop the lowest; with disadvantage, roll an extra die and drop the highest. Both on one roll cancel out. On a damage roll, roll the main die twice and keep the higher (or lower), then add any bonus dice."),
    ("Special", "Burn Brightly", "", "When you have enough XP to Level Up (6 plus twice your level), you may spend 2 XP after any roll to add +1 to it (at most +1 per roll)."),
    ("Special", "Death's Door", "", "When you are dying, you glimpse the Last Door and the Lady of Crows. Roll +nothing. On a 10+, you wrest yourself back: return to 1 HP and say how death has marked you. On a 7-9, the Lady waves you off: you're no longer dying but you're out of the action. On a 6-, your time has come; choose 1: make one last move as if you rolled a 12+, then step through the Last Door; refuse to go and gain the Revenant or Ghost insert; or call on one of the Things Below by name and gain the Thrall insert."),
    ("Special", "End of Session", "", "When a session ends, say how you showed or struggled with your instinct, and mark XP if you can. Say how your relationship with or opinion of a PC, NPC or group changed, and mark XP if you can. As a group, everyone marks XP for each yes: Did we learn more about the world or its history? Did we defeat a threat to Stonetop or the region? Did we improve our standing with our neighbors? Did we make a lasting improvement to Stonetop, or real progress towards one? Then praise something about the session, and offer a wish for future sessions."),
    ("Follower", "Order Followers", "", "When you direct your follower to do something that would trigger a player move, and they do it, they trigger the move. If it rolls, you roll for them: +1 if they have a fitting tag or move (+2 if they're also exceptional), +0 if none fits, and with disadvantage if any of their tags would get in the way. Without orders, the GM says what they do and how it goes."),
    ("Follower", "Strengthen Your Bond", "", "When you pay your follower's cost and haven't done so recently, they hold +1 Loyalty (max 3). Spend Loyalty 1 for 1 to have them overcome their fear to do as you say, resist acting on their instinct or tags, or do something they don't want to do (as long as it isn't abhorrent or suicidal)."),
    ("Expedition", "Chart a Course", "", "When you wish to travel to a distant place, name or describe your destination, and tell the GM how you mean to reach it if the route is unclear. The GM says what's required, the risks and how long it will take. On the journey the GM presents each challenge, plus any surprises; address them all and you arrive."),
    ("Expedition", "Outfit", "", "When you prepare for an expedition in a friendly community, mark as much as you wish to carry on your inventory, on specific items or as undefined: up to 3 for a light load (quick and quiet), 4 to 6 normal, 7 to 9 heavy (noisy, slow, quick to tire). Also mark small items equal to 4 plus Prosperity. Tell the GM what you bring and where you got it."),
    ("Expedition", "Requisition", "Fortunes", "When you borrow some of the steading's assets for an expedition (the horses, a plow), roll +Fortunes. On a 10+, go ahead, but bring it back safely; on a 7-9, you'll need to do some convincing; on a 6-, don't mark XP: you can take the asset, but if you do, Fortunes drops by 1."),
    ("Expedition", "Have What You Need", "", "When you decide you had something all along, move a mark from undefined to a specific item or slot, filled with a common item or one of your special possessions. Or expend a use of supplies to mark one more small item. It must be something you could have had all along; anyone can veto the unreasonable."),
    ("Expedition", "Recover", "", "When you take time to catch your breath and tend to what ails you, expend 1 use of supplies and regain HP equal to 4 plus Prosperity. You can't do so again until you take more damage. When you tend to a debility or a problematic wound, say how; the GM says it's taken care of or what else it needs."),
    ("Expedition", "Forage", "WIS", "When you spend a few hours seeking food in the wild, roll +WIS, with disadvantage in winter. On a 10+, pick 2; on a 7-9, pick 1: you get 4 provisions (1d6 uses); you get an extra 1d6 uses of provisions; you discover something interesting or useful; you avoid danger or risk. Provisions stand in for supplies when you Make Camp."),
    ("Expedition", "Keep Company", "", "When you spend a stretch of time together, ask the others if they want to Keep Company. If they do, take turns asking a PC or NPC one of: What do you do that's annoying or endearing? What do I do that you find annoying or endearing? Who or what seems to be on your mind? What do we find ourselves talking about? How do we pass the time? What new thing do you reveal about yourself?"),
    ("Expedition", "Make Camp", "", "When you settle in to rest in an unsafe area, answer the GM's questions about your camp. Each of you consumes 1 use of supplies or provisions (a mess kit, with fire and water, stretches 1 use to four people). If you eat and drink your fill and sleep a few hours, pick 1: regain HP equal to half your max (round up), or clear a debility. If the rest was especially peaceful or enjoyable, you also gain advantage on your next roll."),
    ("Expedition", "Struggle as One", "", "When you Defy Danger as a group, agree on the party's approach and each roll +STAT as for Defy Danger. On a 6-, you find yourself in a spot; on a 7-9, you pull your weight; on a 10+, you do well enough to get someone else out of a spot, if you can say how. If you roll a 6- but someone saves you, don't mark XP."),
    ("Expedition", "Return Triumphant", "", "When you return home in triumph, having saved your fellows, put down the threat or seized the opportunity, clear one of the steading's debilities (diminished, lacking or malcontent). If it has none, increase Fortunes by 1."),
    ("Homefront", "Bolster", "", "When you prepare for what's coming or seek the favor of the gods, say how and answer the GM's questions, then hold Preparation: 1 for a week or so, 2 for a month or so, 3 for most of a season. Spend 1 Preparation after any roll your efforts apply to for +1 (at most +1 per roll)."),
    ("Homefront", "Convalesce", "", "When you rest for a few days in safety and comfort, recover all your HP and clear all your debilities. When you rest a few weeks under a healer's care, heal any problematic wounds that can heal. A permanent injury means you retire or Make a Plan to adapt to it."),
    ("Homefront", "Deploy", "Defenses", "When you send a steading's people into danger or rally them against an attack, roll +Defenses. On a 10+, it goes as well as can be expected; on a 7-9, it works but someone picks 1 (you, if the steading acts from strength; otherwise the GM): it's less effective than expected; injuries abound and the steading marks diminished; or the GM picks a named NPC in the action, and they die."),
    ("Homefront", "Level Up", "", "When you have a quiet stretch at home and XP of at least 6 plus twice your level: subtract that from your XP, raise your level by 1, and choose a new move from your playbook or an insert you've unlocked. The Blessed raises max Stock by 1 at even levels, the Lightbearer learns a new invocation at even levels. Review your instinct and appearance."),
    ("Homefront", "Make a Plan", "", "When you wish to accomplish some project but aren't sure how, tell the GM what you hope to achieve and they'll say what's required. If you're stumped on a requirement, Make a Plan for that."),
    ("Homefront", "Meet with Disaster", "", "When calamity befalls the steading or panic spreads, reduce Fortunes by 1 (min -1). When Fortunes would drop below -1 for any reason, the GM picks 1 instead: the steading marks diminished, lacking or malcontent, or folk start to leave and Population drops by 1."),
    ("Homefront", "Muster", "Population", "When you press every able body into the defense of a steading, reduce Fortunes by 1 and roll +Population. On a 7+, the steading is alert and ready until the threat passes, the seasons change or you stop overseeing it. On a 10+ also pick 2, on a 7-9 pick 1: Defenses +1 while the muster holds; everyone pitches in, so don't reduce Fortunes after all; the muster holds without you; 1 or 2 individuals show real potential."),
    ("Homefront", "Pull Together", "Population", "When you set a community to work on improvements, new resources or major repairs, spend what the GM says is required (time, materiel, Surplus) and roll +Population. On a 10+, the job gets done; on a 7-9, pick 1: it gets done but other work doesn't (Fortunes -1); it gets done but the work is shoddy or crude; it gets done but there's a consequence; or there's an unforeseen cost, requirement or challenge to address first."),
    ("Homefront", "Seasons Change", "Fortunes", "Each season, the fitting player rolls +Fortunes. Spring (most hopeful) and autumn (most determined): 10+ pick 1 seasonal gain; 7-9 pick 1 but a threat makes itself known or grows; 6- threats abound, no XP. Summer (most content): 10+ pick 2 gains; 7-9 pick 1; 6- a threat grows, no XP; then the steading generates 1d4-1 Surplus. After the harvest it generates 1d4 Surplus. Winter (weariest): consume 1d4 plus Population Surplus; if there's not enough, Surplus goes to 0, Fortunes -1 and pick a loss (Population, an important resource, an NPC, or your PC); then roll +Fortunes: 10+ a mild winter, relationships improve; 7-9 consume another 1d4 plus Population; 6- as 7-9 and threats abound. Each time, reset Fortunes to +1.\n\nSeasonal gains: population boom (+1 Population, max +3); Tor's blessing (+1 to Pull Together this season, roll the Die of Fate for weather twice); unexpected bounty (1 Surplus now); trade opportunity; interesting news; valuable insight into a threat."),
    ("Homefront", "Trade & Barter", "Prosperity", "When you wish to acquire or sell a commonly available item, you can. For a special item, roll +Prosperity minus the item's Value, with disadvantage in winter. On a 10+, you get or sell it for a fair price. On a 7-9 buying, the GM picks 1: it costs more than usual; someone has it but isn't keen to give it up; or you can get something close but not quite right. On a 7-9 selling, you won't get its full worth. On a 6-, don't mark XP: travel elsewhere or wait until next season. Unique items need a plan or a trade opportunity."),
]

WEAPON_NOTE = "Weapons of war cost Value 2 to get 1 piercing (or maybe 2). Bronze weapons don't have x piercing; x is the steading's Prosperity."

GEAR = [
    ("Weapon", "Mace or flail, iron", "close, forceful", 0, 1, 0, ""),
    ("Weapon", "Battleaxe, iron", "close, messy", 0, 1, 0, WEAPON_NOTE),
    ("Weapon", "Short sword, iron", "hand, close", 0, 1, 0, WEAPON_NOTE),
    ("Weapon", "Sword, iron", "close, +1 damage", 0, 1, 0, WEAPON_NOTE),
    ("Weapon", "Greatsword, iron", "two-handed, close, messy, +1 damage", 0, 1, 0, WEAPON_NOTE),
    ("Weapon", "Warhammer, iron", "close, 2 piercing", 0, 1, 0, ""),
    ("Weapon", "Crossbow", "far, +1 damage, x piercing, reload", 0, 1, 3, "Ammo runs low, then out."),
    ("Weapon", "Composite bow", "far, +1 damage, x piercing", 0, 1, 3, "Ammo runs low, then out."),
    ("Weapon", "Spear", "close, reach, thrown", 0, 0, 0, "A common weapon; Stonetop keeps spears and shields in every home. Tags are our own guess."),
    ("Weapon", "Dagger", "hand, thrown", 0, 0, 0, "A common weapon. Tags are our own guess."),
    ("Weapon", "Silver-alloy dagger", "hand", 0, 2, 0, "Exotic."),
    ("Armor", "Cuirass, boiled leather", "", 1, 1, 0, ""),
    ("Armor", "Hauberk, cuirass or scale, iron or bronze", "warm, cumbersome", 2, 2, 0, ""),
    ("Armor", "Vest, brigandine, fancy", "warm", 2, 3, 0, ""),
    ("Armor", "Shield", "", 0, 0, 0, "Not priced on the reference sheet. Defend holds 4 Readiness on a 10+ and 2 on a 7-9 while you bear it."),
    ("Light", "Candle", "close", 0, 0, 1, "Lasts about an hour."),
    ("Light", "Lantern", "reach, area", 0, 0, 4, "Mark an hour of light each hour."),
    ("Light", "Bullseye lantern", "near", 0, 1, 4, "Mark an hour of light each hour."),
    ("Tool", "Small metal tool", "", 0, 0, 0, "A chisel, file, nails, shears and the like."),
    ("Tool", "Glass vial", "", 0, 0, 0, ""),
    ("Tool", "Block and tackle", "", 0, 0, 0, ""),
    ("Tool", "Instrument", "", 0, 1, 0, "Harp, lute, fiddle and the like."),
    ("Tool", "Metal tools", "", 0, 0, 0, "Drill, prybar, saw, tongs and the like."),
    ("Tool", "Hand mirror, polished bronze", "", 0, 1, 0, ""),
    ("Tool", "Common trade tools", "immobile", 0, 1, 0, "For pottery, weaving, distilling and the like."),
    ("Tool", "Uncommon trade tools", "immobile", 0, 2, 0, "For carpentry, chandlery, beekeeping and the like."),
    ("Tool", "Specialized trade tools", "immobile", 0, 3, 0, "For smithing, glassblowing, scribing and the like."),
    ("Writing", "Slate and chalk", "", 0, 0, 0, ""),
    ("Writing", "Wax tablet and stylus", "", 0, 0, 0, ""),
    ("Writing", "Parchment, a few sheets", "", 0, 1, 0, ""),
    ("Writing", "Fine vellum, a few sheets", "", 0, 2, 0, ""),
    ("Writing", "Ink, vial and quills", "", 0, 1, 0, ""),
    ("Writing", "Empty book, parchment", "", 0, 1, 0, ""),
    ("Writing", "Empty book, fine vellum", "", 0, 2, 0, ""),
    ("Transport", "Wheelbarrow", "", 0, 1, 0, ""),
    ("Transport", "Cart or sleigh", "requires donkey, mule or horse", 0, 2, 0, ""),
    ("Transport", "Wagon", "requires mule or horse", 0, 3, 0, ""),
    ("Transport", "Spare parts for wagon, cart or sleigh", "immobile", 0, 2, 2, "Axles, wheels and the like."),
    ("Exotic", "Bendis root", "reach, area", 0, 1, 0, "Its burnt fumes repel perversions of nature; lasts about an hour."),
    ("Exotic", "Bezoar", "", 0, 1, 0, "Swallow it to cure any poison."),
    ("Exotic", "Naphtha", "thrown, area, dangerous, ignores armor", 0, 1, 2, "Burns hot and sticky; damage d8."),
    ("Trade goods", "Salt, a little box", "", 0, 0, 0, ""),
    ("Trade goods", "Skin of whisky, fine", "", 0, 0, 3, "Share a use with someone for advantage to Persuade them."),
    ("Trade goods", "Purse of coppers", "", 0, 0, 0, "About ten handfuls."),
    ("Trade goods", "Firkin of whisky, fine", "", 0, 1, 0, ""),
    ("Trade goods", "Handful of silvers", "", 0, 1, 0, ""),
    ("Trade goods", "Barrel of whisky, common", "immobile", 0, 1, 0, ""),
    ("Trade goods", "Barrel of whisky, fine", "immobile", 0, 2, 0, ""),
    ("Trade goods", "Purse of silvers", "", 0, 2, 0, "About ten handfuls."),
    ("Trade goods", "Surplus of trade goods", "immobile", 0, 2, 0, "1 Surplus of various trade goods."),
]

BEASTS = [
    ("Dog", "keen-nosed, follower; pick 2 more traits", 6, "d6", "Bite (hand, grabby)", "to get distracted", "training", "Value 1."),
    ("Goat", "sure-footed, curious, hungry", 3, "d4", "Butt (hand)", "to explore", "", "Value 1. Butcher for 4 provisions (6 uses)."),
    ("Sheep", "timid, hardy, wooly", 3, "d4", "Butt (hand)", "to follow the herd", "", "Value 1. Butcher for 4 provisions (6 uses)."),
    ("Pig", "keen-nosed, stubborn, gluttonous, clever", 6, "d4", "Bite (hand)", "to eat anything", "", "Value 1. Butcher for 4 provisions (d6+10 uses)."),
    ("Donkey", "hardy, sure-footed, cautious, slow", 10, "d4+2", "Kick (hand, forceful)", "to be stubborn", "", "Value 2."),
    ("Mule", "follower, large, hardy, sure-footed, cautious, keen-nosed", 14, "d6+1", "Kick (hand, close)", "to avoid danger", "care and grooming", "Value 3."),
    ("Horse", "large, powerful, keen-nosed, swift or hardy", 10, "d6+3", "Kick (hand, close, forceful)", "to panic", "care and grooming", "Value 3."),
]

IMPROVEMENTS = [
    ("Additional Housing", "It's getting crowded: we need more room to live.", "Either an exceptional engineer to design roomier houses, or building on part of the fields (-1 Surplus from each harvest). Then Pull Together 5 times, each a season, 1 Surplus and a wagonload of timber and supplies (Value 2).", "Fortunes +1. When you consume Surplus in winter, count Population as 1 lower."),
    ("Expanded Trades", "Specialization is the key to prosperity.", "One of Harnessing the Stream, Raincatching or a Mill, and at least 3 exceptional tradesfolk with tools and supplies (a chandler, glassblower, weaver, potter, smith or other, Value 2 or 3).", "Prosperity +1 while you meet the requirements."),
    ("Aurochs Hunting", "Large herds gather on the Flats in spring, but Stonetop has never learned to hunt them.", "2 of: a Herd of Horses and riders, cooperation with the Hillfolk, a cunning plan. Then a successful first hunt.", "Add aurochs hunting to Resources. Each spring when you lead the hunt, roll +Defenses: 10+ gain 1d4 Surplus; 7-9 gain it but pick a cost (lamed horses, the steading diminished, an NPC killed, the Hillfolk offended, the herd weakened); 6- pick a cost, or two and gain the Surplus."),
    ("Greater Harvest", "Beyond the Old Wall, prairie grass chokes any crops.", "1 of: doubling the yield inside the Old Wall, or clearing and taming new fields beyond it.", "Fortunes +1. After each autumn harvest, gain 1d4 more Surplus."),
    ("Harnessing the Stream", "A shallow creek runs just below the town.", "2 of: a way to make water flow uphill, aqueducts from the stream's source, a reservoir.", "Add them to Resources, Fortunes +1. When spring comes and you roll 7+ with Fortunes, generate 1 Surplus."),
    ("Herd of Horses", "Imagine what we could do with a dozen fine steeds.", "A site for a stable and corral, built by Pulling Together (weeks, timber Value 2); a skilled horse trainer; a dozen horses, trained; saddles, harness and plows (Value 2); Pulling Together for villagers to learn to ride (a season, 1 Surplus); a full-time herd keeper.", "Fortunes +1; a herd of horses replaces the draft horses. Pull Together with the horses in half the time and cost; Requisitioning half the herd or less treats a 6- as 7-9. The herd grows in summer and eats 1 Surplus per 6 horses in winter."),
    ("Heroic Reputation", "Few have heard of Stonetop's heroes. Yet.", "Any 3 of: impressing a band of Hillfolk, braving a lake and returning with proof, saving many lives in Marshedge or Gordin's Delve, saving someone from beyond Marshedge, hiring a minstrel (Value 2).", "Gain a move: when you first meet someone from beyond Stonetop, roll +Fortunes; 10+ say what they've heard and gain advantage on your next move against them; 7-9 say what they've heard; 6- the GM says."),
    ("Inn", "The public house is hardly a proper inn.", "A building site, a competent engineer, furnishings (Value 3), Pull Together twice (a season, 1 Surplus, timber Value 2 each), and a small staff.", "Fortunes +1; name the inn. When the seasons change, the friendliest rolls +Fortunes to ask the GM questions about the wider world. Once a season, spend 1 Surplus to bring folk together there and clear a steading debility."),
    ("Market", "Stonetop is an afterthought for traders.", "A good or service exclusive to Stonetop, or another reason to visit; a market site; a trusted arbiter; four seasons without violence, banditry or theft.", "Prosperity +1 while it lasts. In spring, summer or autumn with Population +1 or better, the market generates 1 Surplus."),
    ("Mill", "With a mill, better bread and more time for other crafts.", "An exceptional engineer, a steady power source (wind, water, a Herd of Horses, magic), a site for it, Pull Together twice (a season, 1 Surplus, timber and rope Value 2 each), and a full-time miller.", "Fortunes +1. After each harvest, +1 Surplus. Supplies from Stonetop have 1 extra use."),
    ("Palisade", "A wall of sharpened logs, ten feet tall.", "Lots of timber (Value 3), a competent engineer, rope, nails and pitch (Value 2), then Pull Together (a month, 1 Surplus).", "Fortunes +1; add it to Fortifications. Advantage to Deploy when you take advantage of it."),
    ("Raincatching", "Filling the cistern takes so much work.", "An exceptional engineer to design roofs, gutters and conduits; slate or terracotta for them (Value 3); Pull Together 3 times (a season and 1 Surplus each).", "Fortunes +1; add it to Resources. When summer comes and you roll 7+ with Fortunes, generate 1 Surplus."),
    ("Standing Watch", "Some full-time warriors would make us all safer.", "A veteran warrior able to command a crowd, at least 6 willing, well-equipped warriors, and the leaders' agreement to support them.", "Add it to Fortifications; it eats 1 Surplus each season or disbands. When you involve the watch in a move, Defenses count as 1 higher."),
    ("Stone Wall", "No mere palisade, but a mighty rampart.", "An exceptional engineer, a stonecutter and crew, equipment (Value 3), Pull Together 4 times (a season, 1 Surplus and supplies Value 2 each).", "Replaces the Palisade. Advantage to Deploy when you take advantage of it; winter consumes 1 less Surplus."),
    ("Township", "Will this ever be more than a backwater village?", "Population +3 for 4 seasons in a row, Additional Housing, Raincatching or Harnessing the Stream, at least 4 other improvements, and a formal government.", "Size becomes town and Population +0. Advantage to Muster, Pull Together and Trade & Barter. Spring and summer generate Population+1 Surplus; winter consumes 2d6+Population."),
    ("Weapons of War", "Spears are great, but how about axes, picks and swords?", "A few dozen good weapons (Value 3), or a smith with staff, tools (Value 2), iron ore (Value 2) and 4 seasons of work; then a veteran warrior and Pull Together to train the militia (a season, 1 Surplus).", "Defenses +1; costs 1 Surplus each spring. Maces, flails, battleaxes, warhammers and swords become common items when you Outfit; battleaxes and swords get x piercing."),
    ("Well-Trained Militia", "Some hard drilling could make us a force to be reckoned with.", "A veteran warrior able to command a crowd, then Pull Together for each tactic (a season of drills, 1 Surplus): archery, cavalry (needs a Herd of Horses), formations, readiness, skirmishing.", "Deploying with a trained tactic acts from strength. With 2 or more tactics, Defenses +1. Each summer spend 1 Surplus and a few weeks of training or lose a tactic."),
]

PLAYBOOKS = [
    ("Blessed", 18, "d6", "A keeper of the old rites, with a sacred pouch whose Stock grows at even levels."),
    ("Fox", 16, "d8", "A clever, quick-tongued rogue who has seen something of the world."),
    ("Heavy", 20, "d10", "A dangerous, violent fighter, the village's blunt instrument."),
    ("Judge", 20, "d6", "A keeper of law, order and the village's records."),
    ("Lightbearer", 18, "d4", "A devotee of the sun god who learns new invocations at even levels."),
    ("Marshal", 20, "d8", "A leader of warriors."),
    ("Ranger", 18, "d8", "A wilderness scout and hunter who knows the wild places around Stonetop."),
    ("Seeker", 16, "d6", "A seeker of arcana and the secrets of the old powers."),
    ("Would-be Hero", 16, "d6", "Someone who starts out weaker than the rest and grows by taking risks."),
]


def ruleset(table, values):
    return [{"system": SYSTEM, "implementation": {table: values}}]


def move(kind, name, stat, text):
    return {"type": "Moves", "name": name, "description": text, "images": {},
            "rulesets": ruleset("stonetopMoveStats", {"Stats": {"Kind": kind, "Stat": stat, "Playbook": ""}})}


def gear(kind, name, tags, armor, value, uses, text):
    return {"type": "Gear", "name": name, "description": text, "images": {},
            "rulesets": ruleset("stonetopGear", {"Stats": {"Kind": kind, "Tags": tags, "Armor": armor, "Value": value, "Uses": uses}})}


def beast(name, tags, hp, damage, attack, instinct, cost, text):
    return {"type": "Creature", "name": name, "description": text, "images": {},
            "rulesets": ruleset("stonetopMonster", {
                "Monster": {"Tags": tags, "Max HP": hp, "Damage": damage, "Attack": attack, "Instinct": instinct},
                "Follower": {"Cost": cost},
                "Notes": {"Description": text}})}


def improvement(name, summary, requirements, effects):
    return {"type": "Improvements", "name": name, "description": summary, "images": {},
            "rulesets": ruleset("stonetopImprovement", {"Stats": {"Requirements": requirements, "Effects": effects}})}


def playbook(name, hp, die, text):
    return {"type": "Playbooks", "name": name, "description": text, "images": {},
            "rulesets": ruleset("stonetopPlaybook", {"Stats": {"Max HP": hp, "Damage": die}})}


def main():
    entities = (
        [move(*m) for m in MOVES]
        + [gear(*g) for g in GEAR]
        + [beast(*b) for b in BEASTS]
        + [improvement(*i) for i in IMPROVEMENTS]
        + [playbook(*p) for p in PLAYBOOKS]
    )
    library = {
        "name": "Stonetop",
        "description": "Basic, special, follower, expedition and homefront moves, gear, beasts, steading improvements and playbook numbers from the Stonetop preview playkit by Jeremy Strandberg (Lampblack & Brimstone), shortened and reworded, licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Some moves derive from Dungeon World by Sage LaTorra and Adam Koebel (CC BY 3.0). No art.",
        "url": "/systems/stonetop/stonetop.json",
        "gamemaster": "",
        "entities": entities,
    }
    OUT.write_text(json.dumps(library, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
