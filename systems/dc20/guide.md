# Playing DC20

DC20 (The Dungeon Coach, Beta 0.10.5) is heroic d20 fantasy that keeps the feel of 5e but rebuilds its engine: 4 Action Points a round, two defenses, fixed weapon damage that grows when an attack beats the defense by 5s, and a Death's Door state instead of falling unconscious. Fudger ships the sheets and rules automation only; DC20's text is not open content, so the library types (weapons, armor, spell focuses, gear, spells, maneuvers, talents, classes, ancestries) start empty. Get the Core Rules from The Dungeon Coach.

## Characters

- Four **attributes**: Might, Agility, Charisma, Intelligence, from -2 up to the **Attribute Limit** (+3 at level 1, +4 at 5, +5 at 10). The highest is the **Prime Modifier**.
- **Combat Mastery** (CM) is half the level, rounded up. It goes on Attack, Spell and Martial Checks, all four Saves, PD, AD and the Save DC.
- **Checks**: d20 + attribute. **Saves**: d20 + attribute + CM. The Physical Save is the better of Might and Agility, the Mental Save the better of Charisma and Intelligence.
- **Skills** add 2 per mastery level (Novice +2 to Grandmaster +10) to their attribute; Awareness uses Prime. The mastery limit is Novice at level 1, Adept at 5. **Trades** work the same way with the attribute the trade names. Languages are Limited or Fluent.
- **Defenses**: Precision Defense (PD) = 8 + CM + Agility + Intelligence + armor; Area Defense (AD) = 8 + CM + Might + Charisma + armor. Heavy armor may give PDR, which halves physical damage from plain Hits.
- **Health**: class HP + Might + bonuses. Bloodied at half, Well-Bloodied at a quarter. **Rest Points** equal max HP. **Grit** = 2 + Charisma.
- **Stamina Points** (martial classes) and **Mana Points** (spellcasters); the Spellblade has both. You may spend at most CM of each on one effect. Path points at levels 2, 4, 6 and 8 add Stamina (Martial Path) or 3 Mana (Spellcaster Path).

## Checks

Roll d20 + modifier against a DC: 5 very easy, 10 moderate, 15 hard, 20 very hard, 25 extremely hard. Success or failure by 5 or 10 can mean more ("Success (5)"). A natural 20 is a critical success and a natural 1 a critical failure. **ADV X** rolls X extra d20s and keeps the highest; **DisADV X** keeps the lowest; they cancel one for one. In combat, repeating the same kind of check on your turn gives one more DisADV each time (Multiple Check Penalty). Every roll on the sheet asks for ADV (+) or DisADV (-) and then the DC.

## Combat

- **Initiative**: each PC rolls d20 + CM + Agility against the **Encounter DC**. If at least half succeed, the PC team takes the first turn; otherwise the enemies do. Turns then alternate PC, enemy, PC, enemy, with the PCs choosing among themselves who goes. A success also gives a d6 Inspiration die, a natural 20 ADV on one check in round 1, and a natural 1 gives the first attacker against you ADV. The tracker orders everyone by their roll; read it by teams.
- **Action Points**: everyone has 4 AP. Move (Speed 5 spaces) is 1 AP, an attack 1 AP, a spell its AP cost; AP held back pay for reactions (Dodge, Opportunity Attack, maneuvers). Two minor actions a turn are free. All AP come back at the end of your own turn (the **Regain AP** button), less Stunned, Surprised (2) and Death's Door (3).
- **Attacks**: d20 + Attack Check (Prime + CM) against PD, or AD for area attacks. Equal or over is a **Hit** for the base damage (weapons deal 1 to 3); 5 over is a **Heavy Hit** (+1), 10 over a **Brutal Hit** (+2), and every 5 more +1. Impact weapons add 1 on Heavy Hits. A **natural 20** is a **Critical Hit**: it always hits, ignores damage reduction and adds 2. A **natural 1** misses and leaves the attacker Exposed until their next turn. Ranged attacks have DisADV with an enemy in melee range and beyond normal range.
- **Damage reduction** (PDR, EDR, MDR) halves damage of its kind from plain Hits only. Resistance X takes X off, Vulnerability X adds X; adding and subtracting go before halving and doubling.
- **Grit**: after being hit, spend Grit to take 1 less damage each, or spend it before a Save for ADV.
- On the battlemap an attack carries through: the roll shows Miss, Hit, Heavy, Brutal or Critical Hit with the damage, and the target's sheet takes it (temp HP first, then HP, halved by matching damage reduction on a plain Hit).

## Death's Door and rest

- At 0 HP or less a PC is on **Death's Door**: still acting, but with 3 fewer AP and a level of **Exhaustion**. At the start of each turn they make a **Death Save**, d20 against DC 10 without CM: 15 or more regains 1 HP, a natural 20 brings them to 1 HP, under 10 adds Bleeding 1 (Bleeding 2 at 5 or less), and a natural 1 also knocks them Unconscious. The roll's Apply button puts that on the sheet. A PC dies at the **Death Threshold**, 0 minus Prime and CM. Monsters usually die at 0 HP.
- **Exhaustion** X is -X to Checks, Saves, Speed and Save DC; 6 kills.
- **Quick Rest** (10 minutes): spend Rest Points one for one to heal. **Short Rest** (1 hour): the same, and all Stamina back. **Long Rest** (8 hours): heal from Rest Points, then all Rest Points, Mana, Stamina and Grit back, one Exhaustion and all Doomed gone. **Full Rest** (a day in safety): everything back.

## Monsters

A monster has a level, HP, PD and AD (often flat numbers), Prime and CM, an Attack Check (usually Prime + CM) and a Save DC (10 + Prime + CM), 4 AP and its features. Roughly: level 1 has 13 HP, PD/AD 12, +4 to attack and Save DC 14; level 5 has 24 HP, 15, +7 and 17. Its actions list base damage, damage type, the defense they target and range in spaces.

## Approximations

- The Encounter DC team rule and the alternating turns are left to the table; the tracker sorts by the roll.
- Help dice, the Sword and Crossbow d4, Versatile's +2, Guard's +1 PD, Grit and the Multiple Check Penalty are not automated; add them with the ADV ask or the bonus fields.
- Resistances and vulnerabilities other than PDR, EDR and MDR are applied by the GM.
- Monster defaults follow the Monster Starter Pack's level 1 row.
