# Marvel Super Heroes (TSR, FASERIP): play guide

An unofficial guide for running the 1984 Basic Set and 1986 Advanced Set rules with this sheet.

## Ranks
Each ability, power and the Resources score has a rank name and a rank number:

| Rank | Number | Rank | Number |
|---|---|---|---|
| Shift 0 | 0 | Monstrous | 75 |
| Feeble | 2 | Unearthly | 100 |
| Poor | 4 | Shift X | 150 |
| Typical | 6 | Shift Y | 200 |
| Good | 10 | Shift Z | 500 |
| Excellent | 20 | Class 1000 | 1000 |
| Remarkable | 30 | Class 3000 | 3000 |
| Incredible | 40 | Class 5000 | 5000 |
| Amazing | 50 | Beyond | |

The seven abilities are Fighting, Agility, Strength, Endurance, Reason, Intuition and Psyche. Health is F+A+S+E added up. Starting Karma is R+I+P added up.

## FEATs
- A FEAT is a d100 roll on the ability's column of the Universal Table. The result is a colour.
  - White always fails.
  - Green is a plain success.
  - Yellow and red are better results.
- The sheet's rolls ask for two things:
  - **Column shift:** positive moves right (easier), negative moves left (harder). A talent that fits the action is +1 CS.
  - **Intensity:** the rank of what the hero pits the ability against. An intensity below the ability needs green, an equal one needs yellow, and one rank above needs red. More than one rank above is impossible. Leave it unset to judge the colour yourself.
- **Karma:** after seeing the roll, the player may spend Karma one for one to raise it.
  - The roll window offers the points needed for the next colour (or the needed colour, when an intensity was given), and takes them off the sheet.
  - Award Karma for heroics, story goals and roleplay.
  - A hero who kills, or lets someone die, loses all Karma.
- **Resources:** buy with a Resource FEAT against the cost's rank, about once a week.
- **Popularity:** a number, rolled on its column to sway a crowd.

## Combat
- **Initiative:** each side rolls d10 plus the Intuition bonus of its member with the best Intuition (+1 at Excellent up to +6 at Unearthly). The higher side acts first. The sheet's Initiative is the hero's own roll, so use the best on each side. A 1 is always 1.
- **Which ability attacks:**
  - Fighting: blunt, edged and charging.
  - Agility: shooting, throwing, energy and force.
  - Strength: grappling and escaping.
  - A power used as an attack rolls the ability but does the power's number in damage.
- **Battle effects:** the colour reads off the attack type's row.
  - Blunt: Miss, Hit, Slam, Stun.
  - Edged and throwing edged: Miss, Hit, Stun, Kill.
  - Shooting and energy: Miss, Hit, Bullseye, Kill.
  - Force: Miss, Hit, Bullseye, Stun.
  - Throwing blunt: Miss, Hit, Hit, Stun.
  - Grappling: Miss, Miss, partial hold, hold.
  - Grabbing: Miss, take, grab, break free.
  - Escaping: Miss, Miss, escape, reverse.
- **Damage:** a hit does the attack's damage (Strength for fists and clubs, the weapon's or power's number otherwise), less the target's Body armor.
- **Effect checks:** Slam, Stun and Kill make the target roll the matching check in Battle effects, an Endurance FEAT.
  - Stun: white stuns for 1 to 10 rounds (rolled with it), green for one round.
  - Slam: white is a grand slam (knocked back several areas), green knocks back one area, yellow staggers.
  - Kill: white starts Endurance loss. So does green, if the attack was edged or shooting.
- **Defence:** Dodge (Agility), Evade (Fighting), Block (Strength) and Catch (Agility) are in Battle effects. A dodge's colour gives the column shift on attacks against the hero that round.
- In a session, the gamemaster can ask the target to **Dodge**, **Evade** or **Block**; an evasion stops the attack, and the colours of a dodge or block are shown for the gamemaster to shift by hand. The damage in the attack's text is ready to apply without a damage roll, and it loses the target's Body armor before it comes off **Health** (not below 0).
- **Health and dying:**
  - At 0 Health the hero is unconscious.
  - Endurance loss costs one Endurance rank a round. Note it in Endurance lost, which also lowers the Endurance column. Below Shift 0 the hero dies. First aid stops the loss.
- **Recovery:**
  - Recover: ten rounds after a fight, and every hour of rest, adds the Endurance number to Health.
  - Day of rest: brings back one lost Endurance rank.
  - Fully healed: clears everything.

## Movement
Distances are in areas, about half a city block each. The sheet counts an area as 30 m. A hero normally runs two or three areas a round. Ranges in the sheet's attacks and powers are in areas. Hand-to-hand attacks need the target close by.

## Villains and vehicles
- **Villains:** use the compact creature sheet, with the same abilities, Karma and checks.
- **Vehicles:** rated in Control, Speed, Body and Protection. The pilot rolls Control (or their Agility, if lower). Body is how much damage the vehicle takes. Protection is taken off each hit.

## Making and advancing a hero
- **Create hero** (Hero (wizard) in the add menu) follows the Advanced Set's random generation: choose or roll an origin (altered human, mutant, high tech, robot, alien); roll d100 for each ability on the origin's column of the Random Ranks table, each starting at the lowest number of its rank (altered humans then raise one ability a rank, mutants get +1 rank Endurance, high tech +2 ranks Reason); Health is F+A+S+E and Karma R+I+P; Resources start Typical (Poor for aliens, Good for high tech), moved by the Ability Modifier table; Popularity starts at 10 (0 for mutants and robots), +10 for a public identity, -5 for a secret one. Then the Powers, Talents and Contacts table gives how many of each, extras can be bought by lowering Resources, and each power's category and rank (column 4) are rolled; the player renames each row to a power from its category.
- **Spend Karma**: move Karma into the Karma pool on the sheet. The button above the sheet then raises an ability (10 x its number per point, +400 to crest into the next rank), a power (20 x its number, +500 to crest), Resources (10 x the rank number, +200), Popularity (10 x its value), or buys a talent (1000 from an NPC teacher, 2000 from another hero) or a contact (500 + 10 x its Resources number). Each purchase is noted in the Karma log.
