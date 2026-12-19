# frules language reference

## File structure

A file is a list of assignments. Nothing else is allowed at the top level except `#include` lines.

```
#include "/systems/common.frules"

name = value
functionName (a, b) = expression
TypeName = constructor { field = value  other = value }
```

- `#include "/systems/path.frules"` splices that file's text in place. Paths are absolute from the rules server root and must be on this server. Includes can nest, at most 100 are followed, and a file already included is skipped.
- Assignments inside `{ }` are separated by whitespace only. No commas, no semicolons.
- Line breaks are free everywhere except between a top-level function name and its `(`.
- `//` starts a comment that runs to the end of the line, anywhere a space could go. Text in `"..."` is never a comment, so `"https://..."` is safe. A commented-out `// #include` is not followed: an include must start its line. Errors and warnings in an included file name that file and its own line, such as "Line 12 of /systems/pf2e/core.frules".

## Names

- Bare: letters and digits, e.g. `Str`, `characterTable`, `HitDie`.
- Quoted: `'Very hurt'`, `'Armor Class'`, `'Perícias'`. Letters (accented ones too), digits and spaces only.
- Field names are what the sheet shows as labels, so use quoted names for anything with spaces.

## Values

| Kind | Syntax |
|---|---|
| Integer | `3`, `-2`, `+6` |
| Measure | `30 ft`, `1.5 m`, `2 kg`, `1 hour`, `3 sp` (a number and a unit; see [Units](#units)) |
| String | `"Fair"` (no escapes, no `"` inside), `"{successes} successes"` (see [Text with values in it](#text-with-values-in-it)) |
| Bool | `true`, `false` |
| List | `["a", "b"]`, `[1d20, 1d6]`, `[]` |
| Dice | `1d20`, `2d6+1`, `3d6-2`, `4df` (Fudge dice). Max 50 dice. |
| Reference | `Str`, `Damage.Scratch`, `'Ability scores'.'Con'.Modifier` |
| Constructor | `typeName { assignments }` |

## Expressions

- Arithmetic: `+ - * /` (integer division), parentheses for grouping.
- Comparison: `==`, `!=`, `>`, `<`, `>=`, `<=`. Returns a bool.
- Logic: `a and b`, `a or b` (lower precedence than comparisons; `and` binds tighter than `or`), and the function `not (x)`.
- Conditional: `if cond then a else b`. Chain with nested `if`s. `else` is required.
- Switch: `switch value case x then a case y then b else c`. Compares `value` to each case with `==` in order and returns the first match, or the `else` value. At least one `case` and the `else` are required. Cases can go on their own lines:

  ```
  Size = switch Category
      case "small" then 1
      case "medium" then 2
      else 3
  ```

  A case can list several values, separated by commas. It matches if the value equals any of them:

  ```
  damageCategory (kind) = switch kind
      case "Fire", "Cold", "Lightning" then "Elemental"
      case "Poison" then "Special"
      else "Physical"
  ```

  `case nothing` matches a missing value (see [Lists and missing values](#lists-and-missing-values)), such as a field a record doesn't have or the first item of an empty list. It doesn't match `""` or `0`, and it can be listed with other values: `case "None", nothing then 0`.
- Let: `let total = natural + bonus  degree = degreeOf (total, dc) in toString (total) + degree`. The bindings are written like a table's fields, on one line or their own lines, and `in` ends them. They are seen only inside the `let`, can use each other in any order and can be functions (`let half (n) = n / 2 in half (Max)`). A binding can't refer to itself or be named after a built-in function. "Why is this number" shows the parts by their binding names.
- Record update: `record with { HP = 10  TemporaryHP = 0 }` is a new record with the fields on the right replacing those of the same name, and any new ones added. The original record is unchanged. A field that is itself a record combines with the old one, as same-named tables do, so `character with { Stats = { Str = 18 } }` keeps the other stats; any other value, a list too, replaces the old one. Fields in the new record see each other's new values, as in a table: if `Half = HP / 2`, then `(x with { HP = 8 }).Half` is 4. A field on the right can read the old record's other fields by name (`x with { HP = Max }`); for the old value of the same field, go through the record (`x with { HP = x.HP + 1 }`), since a field can't refer to itself. Use it to try out "the character after a hit" without changing the sheet: `heal (who, n) = who with { HP = min (who.HP + n, who.MaxHP) }`.
- Function call: `f (a, b)`. A call with one argument is still `f (x)`.
- Call through a record: `Combat.attack (2, 15)` calls the function `attack` kept in the record `Combat`. A record of functions works as a module: it keeps related rules under one name, merges like any other record (so an extension can add to it), and can be passed to a function and called through (`use (m, x) = m.double (x)`). Inside the record, its functions and constants see each other by name. Records nest: `Dice.YearZero.push (pool)`.

  ```
  Combat = {
      hits (bonus, target) = bonus + 10 >= target
      attack (bonus, target) = if hits (bonus, target) then "Hit" else "Miss"
  }
  Hit = string { value = Combat.attack (Melee, 15) }
  ```
- Lambda: `(x)->x.Name`, `(a, b)->a + b`. Parameters always in parentheses.
- Property access: `expr.field`, works on any record, e.g. `first (list).Name`.

### Text with values in it

An expression in braces inside a string is worked out and written into the text, as `toString` writes it:

```
Text = "{successes} successes, {banes} banes"
Summary = "{natural + bonus} vs DC {dc}"
Attack = "Attack {withSign (bonus)}"
```

`"{a} vs DC {b}"` means exactly `toString (a) + " vs DC " + toString (b)`, and "Why is this number?" shows the same parts. A missing value is left out. The expression can be anything, including another string (`"{if hurt then "hurt" else "fine"}"`) and line breaks. Write `{{` for a brace in the text itself: `"{{note}"` is the text `{note}`. A `{` that doesn't start a whole expression closed by `}`, such as the one in `"use { here"`, stays in the text as it is, and so does a `{` followed by a quote.

### Defining functions

```
compare (item1, item2) =
    if item1 > item2 then -1 else if item1 < item2 then 1 else 0

boolToVisible (flag) = if flag then visible else none
```

A parameterless assignment like `fudgevalues = ["Terrible", "Poor"]` is a constant.

A name can't refer to itself: an option such as `visible = if magus then visible else none`, a parameter named after the option it sets (`strike (reach) = custom { Hit = modifier { reach = reach } }`) and a record field named after a parameter (`{ text = text }`) are parse errors that name the place. Put the choice in a top-level function, or name the parameter something else.

### Default and named arguments

A parameter can have a default, written `name = value`. Parameters with defaults usually come last:

```
weaponDamage (dice, kind = "slashing", magical = false) =
    dice + " " + kind + (if magical then " magic" else "")
```

A call can leave them out, or name any argument after the positional ones:

```
weaponDamage ("2d6")                        // "2d6 slashing"
weaponDamage ("2d6", magical = true)        // "2d6 slashing magic"
weaponDamage (magical = true, dice = "1d8") // named, in any order
```

A default is used when the argument is left out or has no value, and it can use earlier parameters: `f (a, b = a * 2)`. A default can't refer to its own parameter. Named arguments work for functions defined in the rules, including those called through a record (`Combat.attack (target = 15)`) and local functions in a `let`, but not for built-in functions. Leaving out an argument that has no default, naming a parameter the function doesn't have, or passing too many arguments still loads, with a warning (see [Warnings](#warnings)).

### Name resolution

A reference is looked up in the current table first, then each enclosing table, then the top level. So inside `Damage = table { ... }`, `Hurt.realvalue` refers to the sibling field, and `'Ability scores'.'Con'.Modifier` inside the character ruleset reaches across to another table. `characterTable` (the ruleset's own name) refers to the whole current entity, which is how DND passes the character into helper functions.

### Built-in functions

<!-- builtins -->

Built-in references: `character`, `campaign`, `live`, `editor`, `none` (used as option values), `nothing` (no value, see [Lists and missing values](#lists-and-missing-values)), `secondary` (the entity's attached library items), `library` (the campaign library), `cards` (the campaign's card decks, see [Card decks](#card-decks)).

From `common.frules`: `compare (a, b)`, `nameAndDescription (name, description)`, `entityTypeDescription (name, singular, forEncounters, image, secondaries)`.

### Lists and missing values

`find`, `any`, `all`, `sortBy` and `groupBy` take a lambda and a list:

```
prone = any ((c)->c.Name == "Prone", Conditions)
heaviest = first (reverse (sortBy ((i)->i.Weight, Gear)))
byKind = groupBy ((s)->s.Kind, Spells)
spellList = join (", ", map ((s)->s.Name, Spells))
```

`groupBy` gives a list of `{ Key  Items }` records in the order each key first appears, so `map ((g)->g.Key + ": " + toString (count (g.Items)), byKind)` lists each kind with how many spells it has.

A value can be missing: a field that isn't there, a field of a record that isn't there, the first item of an empty list, `find` with no match, an argument left out of a call, and `nothing`. A missing value is left out of lists, `+` and `-` treat it as nothing to add, and `max` and `min` skip it. Test for it with `has (x)` and give a fallback with `orElse (x, fallback)`:

```
ac = orElse (first (secondary.Armour).data.AC, 10)
damage = orElse (character.Weapon.Damage, 0)
bonus (n, extra) = if has (extra) then n + extra else n
```

`orElse` keeps `0`, `false` and `""`; only a missing value falls back. Use `nothing` for "no value" in your own functions, not `none`, which means hidden or not editable as an option value.

### Units

A number followed by a unit is a measure: `30 ft`, `1.5 m`, `2 kg`, `10 minutes`. Only a measure may have decimals. Write the unit on the same line, after a space or straight after the number. Inches are `inch` or `inches`, since `in` belongs to `let ... in`.

| Kind | Units |
|---|---|
| Length | `inch`, `ft` (`feet`, `foot`), `yd`, `mile` (`mi`), `cm`, `m` (`metres`, `meters`), `km`, and `square` (`squares`), which is the system's `squareSize` in its `distanceUnit` |
| Weight | `oz`, `lb` (`lbs`, `pounds`), `g`, `kg` |
| Duration | `second` (`s`, `sec`), `minute` (`min`), `hour` (`h`), `day`, `week` |

Conversions use the figures metric editions of games print: 1 ft = 0.3 m, 1 yd = 0.9 m, 1 inch = 2.5 cm, 1 mile = 1.6 km, 1 lb = 0.5 kg, 1 oz = 30 g. So 30 ft is exactly 9 m.

- `+` and `-` take two measures of the same kind and give the left one's unit: `30 ft + 3 m` is `40 ft`.
- `*` and `/` by a plain number scale a measure: `5 ft * 3` is `15 ft`. A measure divided by a measure of the same kind is a plain number, rounded down: `90 ft / 5 ft` is `18`.
- `==`, `<`, `>` and the others compare across units: `30 ft == 9 m` is true.
- Text plus a measure is text, written in the reader's units: `"Range " + 30 ft`.
- Anything else is an error that says what is wrong: a length plus a weight ("Can't add 30 ft and 2 kg: a length and a weight."), or a measure plus a plain number ("Can't subtract 5 from 25 ft: 5 has no unit. Write 5 ft."). The sheet shows "Unit error" with the reason, and the checker warns about literals that don't mix and units it doesn't know.

A system declares its own units in its system block, each either a new kind or tied to another unit with `is`:

```
units = [
    unit { name = "gp"  kind = "Money" },
    unit { name = "sp"  is = 0.1 gp },
    unit { name = "round"  plural = "rounds"  is = 6 seconds }
]
```

Built-in functions for measures: `measureIn (text)` reads the first number with a unit in text (`"Range 90 feet"` is `90 ft`; text with no unit gives the plain number, as `numberIn` does), `inUnit (m, "m")` converts, `amountIn (m, "ft")` gives a plain number for older rules, `unitOf (m)` gives the unit as text (`""` for a plain number), and `measures (text)` writes the lengths and weights in a text in the reader's units.

Each user picks the units they see (as the campaign shows them, metric or imperial). Sheets, "Why is this number?" and battlemaps show lengths and weights in those units; durations and the system's own units are shown as written.

### Warnings

When rules load, a checker looks for mistakes that would otherwise only show as an empty value. It never stops the rules from loading. The rules REPL shows its warnings next to Compile, and the system editor shows them after a save. Each warning gives the file and line where the assignment it is in starts:

- ``Unknown name `Strenght` ``: a name defined nowhere in the system, and not a parameter, a built-in reference or an option word such as `wide` or `hidden`.
- ``Unknown function `frob` ``: a call to a function that neither the rules nor the built-ins define.
- `` `f` takes 1 argument but is given 2`` and `` `f (a, b, c)` is missing b, c``: a call to a function of the rules with too many arguments, or without arguments that have no default.
- `` `f` has no parameter `d` ``: a named argument the function doesn't have. Built-in functions take no named arguments.
- `` `r` has no field `Strength` ``: reading a field that a record written as `{ ... }` doesn't have.
- `` "Fier" is not one of the keys of `Type`: Physical, Fire, Cold ``: comparing a field that has `keys` with a text that isn't one of them, with `==`, `!=` or a `switch` case. The keys come from the field, from the field type it is made from, or from a list constant such as `keys = damageTypes`. A field type with `keys` is how a system names an enum:

  ```
  damageType = string { keys = ["Physical", "Fire", "Cold", "Poison"] }
  Type = damageType { default = "Physical" }
  resistant (kind) = switch Type case "Fire", "Cold" then true else false
  ```

  A name that is also defined somewhere without literal keys, a parameter, and names the app binds itself, such as a row's `Key`, aren't checked. An empty text is always allowed.

A name counts as known when it is defined anywhere in the system, so a name from another table is not a warning even where it would have no value.

## Dice

A field rolls when it has `valuedice`. The field's value becomes the baseline of the roll.

- Simple: `valuedice = 1d20`. Result is baseline + sum of rolls + dice bonus.
- Custom: a pair of a dice list and a lambda that gets `(baseline, throws)`. Each throw has `rolls` (a list of numbers) and `bonus`.

```
edgeRoll = ([2d6], ((baseline, throws)->
    sum (first (throws).rolls)))

advantage = ([1d20, 1d20], ((baseline, throws)->
    baseline + max (
        first (throws).bonus + sum (first (throws).rolls),
        item (1, throws).bonus + sum (item (1, throws).rolls))))
```

`valuedice` can be any expression, e.g. a function that picks a roll from the character's state (see `D20Roll` in `DND/Basics.frules`).

The dice list in the pair can be any expression that gives a list of dice, such as a function or a name: `pool (n, bonus) = [dice { number = n  sides = 10 }, dice { number = bonus  sides = 6 }]` and then `(pool (3, 1), lambda)`.

A group that rolls no dice, such as bonus dice when there are none, is left out of the roll window and the chat, label and all. Its `rolls` is then empty, so read it with `firstOr (rolls, 0)` rather than `first`.

### Dice groups with a size, colour, label and explosions

`dice { number = n  sides = s }` makes a group of dice whose count and size come from the sheet, e.g. a pool of `Attribute + Skill` d10s. Optional fields:

| Field | Meaning |
|---|---|
| `sides` | A number, or `"F"` for Fudge dice |
| `bonus` | Added to the group (default 0) |
| `color` | `"red"`, `"green"`, `"blue"`, `"white"`, `"yellow"`, `"purple"`, `"orange"` or `"black"`. The group's dice are drawn in that colour in the roll window and in chat |
| `label` | Shown next to the group, e.g. `"Hunger"`, `"Stress"`, `"Wild"` |
| `explode` | A die that shows this face or more rolls again, and the new number is added to the group's `rolls` (up to 20 times per die). `explode = 6` on d6s is the Savage Worlds ace and the Shadowrun rule of six |
| `faces` | A text for each face, from 1 up, shown instead of the number in the roll window and chat, e.g. `faces = ["", "S", "S", "SS", "A", "A", "SA", "AA"]` for a Genesys ability die. `""` is a blank face. The lambda still gets the numbers |

Put several groups in one roll with the custom form. Each throw the lambda gets has `rolls`, `bonus`, `sides`, `label` and `color`:

```
v5Pool (pool, hunger) = ([dice { number = max (0, pool - hunger)  sides = 10 }, dice { number = min (pool, hunger)  sides = 10  color = "red"  label = "Hunger" }],
    ((baseline, throws)-> v5Result (first (throws).rolls, item (1, throws).rolls)))
```

A whole roll goes to chat as one line, each group in its colour. Groups show in the order they are listed, so put them in the order the game reads them, such as Tens before Units for a d100. A group with `number = 0` has empty `rolls`, but its label still shows.

### Results with an outcome, and pushing

A roll lambda can return a number, a text, a list of texts (shown joined), or a record:

| Field | Meaning |
|---|---|
| `Text` | What the result says, e.g. `"3 successes"` |
| `Value` | A number, shown when there is no `Text` |
| `Outcome` | A word for how it went, e.g. `"Critical"`, `"Failure"`. Words with fail, fumble, botch, miss, glitch, bestial or mishap colour the result red; crit, success, extreme, triumph or hit colour it green |
| `Color` | A colour for the result, which wins over the outcome's |
| `Push` | A dice value (`[dice], lambda` or `dice {}`). The roll window shows a button that rolls it, for pushing or rerolling. Make its lambda close over what the first roll kept, e.g. the successes so far |
| `PushLabel` | The button's text, default `"Push"` |
| `PushSets` | Sheet changes made when the push button is used: a `changes` value, such as `PushSets = stressUp (character)` with `stressUp (c) = changes { (root.Status.Stress) = c.Status.Stress + 1 }`, where `root` is the rolling entity. The values are worked out when the first roll is made. A `PushSets` that is `refused (reason)` greys the push button out with the reason. The older form, a list of `{ Field = "characterTable.Status.Stress"  Value = stress + 1 }` with the path from the ruleset's name, still works |

```
yzeResult (successes, banes, pushable, toReroll) = {
    Text = toString (successes) + " successes"
    Outcome = if successes > 0 then "Success" else "Failure"
    Push = if pushable then yzePush (successes, toReroll) else 0
}
```

### Asking before rolling

`ask (label, dice)` makes a roll that first asks the roller for a number, such as a DC, a difficulty or a target number. The prompt starts empty, and leaving it empty means the number is not set: often only the GM knows it, so the roll should then show just the total and let the GM judge. The roll's lambda reads the answer as `asked` (0 when not set) and `answered` (true when the roller gave a number). Battlemap actions ask too. A push or follow-up throw gets the same answer:

```
pf2Asked (fortune) = ([1d20], ((baseline, throws)->pf2Result (baseline, first (first (throws).rolls), asked)))

Athletics = modifier { value = ...  valuedice = ask ("DC", pf2Asked ("Normal")) }
```

Where 0 can't be a real number (a DC, a DV, a threshold), test `asked > 0`. Where it can (Fate's Mediocre +0, Cypher's level 0), pass `answered` to the result instead, as in `fateResult (..., asked, answered)`. `ask (label, levels, first, dice)` offers named levels as buttons instead, and picking one rolls at once, such as a ladder: `levels` is a list of names, the first is worth `first` and each one after it one more, and the roll gets the picked level's number as `asked`, as in `ask ("Opposition", ["Poor -1", "Mediocre +0", "Fair +1"], -1, fateAskedRoll)`. `ask (label, default, dice)` pre-fills the prompt with `default`, and an empty answer then uses it; keep that for numbers the roller always knows. `ask (label, numbers, dice)` with a list of numbers keeps the number field and adds a button for each, as in `ask ("DC", [5, 10, 15, 20, 25, 30], dnd5eRoll)`: picking a button on the last question rolls at once, and the field takes any other number. Give the common DCs, ACs or target numbers of the game, at most twelve; `ask (label, numbers, default, dice)` also pre-fills `default`.

#### An answer that changes the pool

The dice are normally fixed before the prompt opens, so `asked` can change only what the lambda makes of the throw, not how many dice are thrown. Where the number adds or removes dice, such as the target's Defense taken off a Chronicles of Darkness pool, give `ask` a lambda in place of the dice. It gets the answer and whether there was one, and returns the dice to roll:

```
cofdDefended (pool, again, weapon) = ask ("Target's Defense", (defense)->cofdRoll (pool - defense, again, weapon))
cofdAsked (pool, again, weapon) = ask ("Dice bonus or penalty", 0, (n)->cofdRoll (pool + n, again, weapon))
```

All three forms of `ask` take it. An empty answer builds the dice from 0 (or the default), with `answered` false; the lambda can take just `(n)`. The roll's own lambda still reads `asked` and `answered`. Where the pool is split between kinds of dice (Rage, Hunger, Stress), build both groups inside the lambda, so the split follows the new size.

#### Two numbers in one prompt

Where a roll needs a number that changes the pool and another the result is judged against, such as V5's dice penalty and Difficulty, put an `ask` with dice inside the pool lambda. The prompt then asks for both: the outer number goes to the lambda, and the roll's lambda reads the inner one as `asked` and `answered`:

```
w5Dice (char, pool) = ask ("Dice bonus or penalty", 0, (n)->ask ("Difficulty", w5AskedPool (pool + n, char.Character.Rage)))
```

Give the outer ask a default (0 for a bonus or penalty), so an empty field means none. The inner ask can have a default or levels, and the prompt takes its label from the dice the lambda builds for no answer, so don't make the inner ask depend on the first number.

Where both numbers change the dice, such as Star Wars' difficulty dice and the target's Defense in setback dice, give the inner ask a lambda too. The first answer goes to the outer lambda, the second to the inner one, and the roll's lambda still reads the second as `asked`:

```
swAttack (char, characteristic, ranks, startDifficulty) =
    ask ("Difficulty dice", startDifficulty, (d)->ask ("Target's Defense", 0, (s)->swPool (characteristic, ranks, 0, d, 0, s)))
```

Only two numbers are asked; an `ask` around plain dice that already ask is not a second question.

When the number gives the roll its meaning but some uses must not ask, such as initiative, keep a version without `ask` for those: `asked` is 0 there and `answered` is false. Keep a version of the roll that takes the number as a parameter for creatures.

Make a roll do what the game does with it. A roll-under game (GURPS, d100 systems, Mothership) compares the dice with the skill and returns the outcome and margin; adding the skill to the dice gives a meaningless number. Criticals and automatic results belong in the result too.

A record is written with braces after `=` like a table: `name = { Text = "x"  Outcome = "y" }` at the top level, or returned from a function.

### Battlemap actions

A field with `action` is an action. In a running battle, whoever has the current initiative can click another token and use it on that token. Chat then shows "Bob used Sword on Orc and rolled 14".

- `action = melee` or `action = ranged`. A plain name and a string (`"melee"`) both work, so a function can pass the kind in as a parameter.
- `reach = <number>`: how far a melee action reaches, in the system's `distanceUnit`, or a measure such as `reach = 1.5 m`. A map in another unit converts it. Without it the target must be next to the user.
- `range = <number>`: how far a ranged action reaches, again a plain number in `distanceUnit` or a measure (`range = measureIn (Range)` reads `"90 feet"`). Without it there is no limit.
- An out-of-reach action is greyed out for players. The gamemaster can still use it.
- In a list row, the action is named after the row's `Name` and rolls the first rolled field in the row.
- In a `keyvalues` row with `valueType = custom`, the action is named after the key and rolls the first rolled field. Inside the row, `Key` is the row's key, so the kind can depend on it: `action = if Key == "Firearms" then "ranged" else "melee"`. An `action` that is neither melee nor ranged, such as `""`, makes no action.
- In the sheet's meta view you can tick "Action" on any row or field to make it an action, or untick one the rules made. Those have no range limit, and a field without dice just says "Bob used Rope on Orc".

```
Tohit = modifier { value = tohit  valuedice = D20Roll (characterTable)  action = kind  reach = distance  range = distance }
```

Decide melee or ranged from what the game says, such as the weapon's skill or group, rather than from whether Range has a number: thrown weapons have both, and some melee weapons list a range. A thrown weapon can get both rows. `toInt` gives 0 for a range with a unit such as `"30 ft"`, so read it with `numberIn`, which takes the first number in a text.

Weapon lists that come from `secondary` have no rolled fields, so each system builds a computed `Attacks` list from them, one row per weapon, with a rolled field that carries `action`:

- `DND/Attacks.frules` passes, in feet, `"melee"` with reach 5 (10 for weapons with Reach) or `"ranged"` with the first number after "Range" in the weapon's Properties. A melee weapon with Thrown also gets a ranged "Name (thrown)" row with that range. `DND/Spells.frules` adds `'Spell attacks'` (spells whose description says "spell attack", rolling the spell attack bonus) and `'Spell saves'` (spells naming an ability's saving throw, an action with the save DC and no roll). Touch spells are melee with reach 5, others ranged with the feet in Range (a mile is 5280), and Self has no limit.
- Fudge has no default actions.
- GURPS uses the largest number in Reach, and the max range from Range (`ST x20` is worked out from ST), in yards. Creatures have their own `creatureTable` with a stored Attacks list: each row rolls its To hit on 3d6 and is melee with the largest number in Reach (`C` is close), or ranged when Reach says `Range 80`. Damage rolls the dice written in Damage dice, such as `2d+1 cut`.
- Mothership rolls Combat plus Hand to hand Combat or Firearms (15) or Military Training (10). Adjacent weapons are melee, and Close, Long and Extreme are 20 m, 100 m and no limit.
- Star Wars rolls Melee or Lightsaber for melee weapons, and Blaster or Grenade for ranged ones, plus Dexterity. The range is the long band of Range. `'Force power uses'` has a ranged row with no limit for each Jedi skill (Control, Sense, Alter) a Force power uses, rolling that skill.
- Torg rolls Melee Weapons, or Fire Combat, Energy Weapons or Missile Weapons by the weapon's name and notes, with the long band of Range. An Unarmed row is always there. `'Spell uses'` rolls the skill named in each spell's, miracle's or psionic power's Skill (Spirit if none matches), melee for Touch and otherwise ranged with the metres in Range.
- Dark Conspiracy rolls the weapon's Skill (or, if the character has no skill by that exact name, the part before the brackets) plus DEX, or STR for bludgeon and unarmed, with the number in Range as metres and reach 2 for Melee (a weapon with no Range is melee when its Skill is). An Unarmed row is always there. Creatures roll their `'Attack DM'` for each weapon, and `'Attack DM'` itself is a melee action. `'Talent Uses'` makes each empathic talent a ranged action, rolling Empathy Use plus EMP (creatures roll their Check), with the metres in the talent's Reach.
- Creatures without weapon lists: Over the Edge's `Fight` and Mothership's creature `Combat` are actions themselves, and Torg creatures get a hidden `'Attack rolls'` list with a row for each combat skill they have.

### Attacks, defences and damage

When an attack is used on a token in a running session, Fudger can carry it through to the target's sheet. The gamemaster gets a pop-up with the roll, a suggested outcome and buttons to confirm it, to let the target defend, or to cancel. After a hit, whoever plays the attacker is asked to roll damage, and the gamemaster applies it. Each step only suggests; the gamemaster decides. A system takes part when the target's `rulesetConfiguration` has `defence` or `takeDamage`; other systems roll attacks as before.

- `defence = <expr>` in `rulesetConfiguration`: the number, as the sheet writes it, that answers the attack roll's last `ask`, so the attacker is not asked for it. A roll with two asks asks only the first. When the attacker can't see it, the question is left unanswered (`answered` is false) and the gamemaster's pop-up judges the roll. It can read `kind` ("melee" or "ranged", or "" when unknown) and `action` (the attack's name) when the number depends on the attack: `defence = if kind == "ranged" then Defences.Dodge else Defences.Parry`. Where each attack goes against its own defence, the attack field names it with `targets = <expr>` (`Attack = integer { ... action = "ranged"  targets = Defense }`), and `defence` reads it as `targets`. D&D: `defence = Basics.'Armour Class'`.
- `defend = true` on a rolled field makes it a defence. When the gamemaster lets the target defend, whoever plays the target picks one of them and rolls it, named after the field; inside a `custom` (like a skill) it is named after the custom field, and inside a list row after the row and field ("Broadsword parry"). On a `keyvalues` or `list` section it makes every rolled row a defence. It may be an expression: `defend = kind == "melee"`. When a sheet's rules resolve attacks (`takeDamage`) without a fixed `defence`, its meta view has a **Defence** tick on each row: when a sheet has ticks, exactly the ticked rows are its defences; with none, the rules' defences are used.
- `takeDamage = changes { (root.Table.Field) = expr ... }` in `rulesetConfiguration`, or any expression that gives changes: what damage does to the target. Inside it, `amount` is the damage the gamemaster applies, `outcome` the confirmed outcome (such as "Hit" or "Critical"), `attack` the attack roll's text, for hit locations, and `damage` the damage roll's text, for damage types such as "9 cut". Every target starts with `root.`. The pop-up previews the changes before they are applied. `refused ("Ghosts can't be hurt by normal weapons")` shows the reason instead, and the damage can't be applied.
- `hitLocation = <expr>` in `rulesetConfiguration`: where a hit lands, as the name of a field in the ruleset's `bodymap` table ("Left Arm"), or `""` for nowhere. It is worked out with the same `amount`, `outcome`, `attack` and `damage` as `takeDamage`, usually by the function `takeDamage` already uses to find the location: `hitLocation = struckLocation (attack)`. The damage pop-up says "Hits the Left Arm" and lights that part of the target's body map.
- `damageRolls = [Table.Field, ...]` in the attacker's `rulesetConfiguration`: rolls the attacker chooses from after a hit, when the attack row has no damage of its own. The roll's first `ask` is answered with the relative degree (`Degree`) and any further question is asked as usual. They take precedence over `automaticDamage`, so an extension can bring back rolled damage. Fudge's Combat options lists its Situational, Stunning and Min Mid Max rolls.
- `damageDiceCount = <expr>` in the attacker's `rulesetConfiguration`: how many dice each group of the damage roll rolls, from `dice` (the number it has) and `outcome`. D&D doubles them on a critical: `damageDiceCount = if contains (toLower (outcome), "crit") then 2 * dice else dice`.
- `opposedRolls = true` in `rulesetConfiguration`: attacks on this target and its defences roll without asking for a difficulty, and `combatOutcome` compares the two rolls. Fudge uses it.
- `automaticDamage = <expr>` in the attacker's `rulesetConfiguration`: the damage of a hit, worked out without a damage roll, from `outcome` and `degree` (the `Degree` of the outcome). The gamemaster sees it ready to apply and can change it. Fudge: `automaticDamage = max (1, degree)`.
- `combatOutcome (attack, defence) = ...` at the top of the system (optional): the suggested outcome. `attack` and `defence` are records with `Text`, `Value`, `Outcome` and `Rolls`; `defence` is `""` when nobody defended. `attack.Against` is the target's `defence`, or `""` when it has none, for judging a roll made without it (descending AC: hit when the AC the roll reaches is at or below `attack.Against`). When the roll had no outcome of its own, the gamemaster's pop-up has already judged it as Value at or over `Against`, and `attack.Judged` is true: judge it yourself where that rule doesn't fit. Return `{ Outcome  Text  Degree }`; `Degree` answers a damage roll's `ask` that has no named levels, like Fudge's "Relative degree". Without it, the attack's own `Outcome` is suggested, and a defence that succeeds at the same level or better (critical, then special or hard, then success) stops it.
- The damage roll is the attack row's rolled field named like "Damage", else its other rolled field that is not a defence, else dice written in a "Damage" text. When it `ask`s with named levels, the level matching the confirmed outcome is picked.
- `saveWith = <expr>` on an action field that is not rolled makes it a save, such as a spell that calls for a saving throw: its value is the DC, and `saveWith` names the target's save to roll (D&D: `saveWith = "Dex"`). It is not the `save` option, which says whether a value is kept after the roll. `onSave = "half"` halves the damage on a successful save; without it a successful save takes no damage. When the gamemaster asks for the save, whoever plays the target rolls it with the DC as its difficulty, and the pop-up suggests Failed save or Saved. A failed save goes on like a hit; a save with no damage to roll ends with its chat line.
- `area = "circle"`, `"cone"`, `"line"` or `"square"` next to `saveWith` gives the save an area, such as Fireball or a dragon's breath; `""` means none. `areaSize` is its size in the system's distance unit: the radius of a circle, the length of a cone or line, the side of a square. `areaWidth` is a line's width. `areaFrom = "self"` starts the area at the caster and `"point"` puts it anywhere within `range`; cones and lines start at the caster unless it says otherwise, circles and squares at a point. An emanation is a circle from self. In a running session the caster places the area on the battlemap, or ticks the targets without one; the damage is rolled once for everyone, and each target saves on its own. D&D: `area = "cone"  areaSize = 15` for Burning Hands. On a rolled attack, such as a grenade, the area works the same way: one attack roll and one damage roll for everyone inside, and each target defends on its own (40k games: `area = "circle"  areaSize = blastOf (special)` for Blast (3)).
- `hits = true` on an action field that is not rolled makes an attack that always hits, such as Magic Missile: the gamemaster's pop-up suggests Hit, and the attacker rolls damage as after any hit.
- `spends = <expr>` on an action field is what using it costs in automatic combat, such as a spell slot: a list of `{ Name  Changes }` records, one for each way to pay, where `Changes` is a `changes { }` value applied to the user's own sheet when the attack starts. With one way the cost is paid without asking; with several, the battlemap's action menu lists the action once for each and the target pop-up asks which. `[]` costs nothing. `refused ("No 1st level or higher spell slots left")` greys the action out with the reason, for the gamemaster too. Outside a session or without automatic combat nothing is spent. D&D: `spends = spellSlotsFor (characterTable, spellLevel)` takes a slot of the spell's level, and only when those are used up offers each higher level with a slot left. Don't give the function that builds the row a parameter with a default: that hides the row's fields from the actions.
- `saves = [Table.Field, ...]` in `rulesetConfiguration`: the rolls the target makes saves with. Each is named after its field, or after the `custom` it is in, so `'Saving throws'.Dex.Modifier` is the save "Dex".
- When the attack has no damage to roll and no `automaticDamage`, the gamemaster types the damage after a hit.

```
rulesetConfiguration =
{
    defence = Basics.'Armour Class'
    takeDamage = changes
    {
        (root.Hitpoints.Temporary) = max (0, Hitpoints.Temporary - amount)
        (root.Hitpoints.Current) = max (0, Hitpoints.Current - max (0, amount - Hitpoints.Temporary))
    }
}
```

The pilot systems are D&D, BRP, RuneQuest (damage on the hit location), Fudge (the wound track) and GURPS.

### Battlemap indicators

A bool, integer, modifier, string or slots field with `indicator = "<colour>"` shows as a badge on the entity's battlemap token while it is set: a ticked bool, a number or slots above 0, or text that isn't empty. Use the colours of the built-in presets so badges look alike: `"#e8913a"` (Prone, Grappled), `"#8e5cc4"` (Frightened, Charmed), `"#3a7bd5"` (Invisible, Concentrating), `"#d4b106"` (Stunned), `"#3fa34d"` (Poisoned), `"#555555"` (Blinded, Unconscious) and `"#d64545"` (wounds, damage).

- The badge is named after the field, with the number for a number or slots (`Exhaustion 2`). A text shows the text itself, so a computed string can name a state (`"Very hurt"`). `indicatorLabel = "Concentrating"` names it instead.
- In the token's indicator editor the gamemaster sees the badges from the sheet and can clear them, which unticks the bool, sets the number or slots to 0, or empties the text. Fields that can be set appear as presets above the built-in ones (which are hidden when a rule indicator has the same name): a bool is ticked and a number or slots goes up by one.
- Computed fields (with `value =`, other than slots) and `editable = none` fields can't be changed from the map. A text can only be cleared, and a bool with a `radiogroup` only unticked, since ticking it would leave another in its group ticked.
- A field the gamemaster hides from players gives a badge only the gamemaster sees. Players see badges only on tokens whose entity they can open.
- For a state worked out from other fields, add a hidden computed string that is empty when nothing is wrong: `State = string { value = downState (Current, Max)  visible = none  indicator = "#d64545" }`.

```
Prone = bool { default = false  editable = live  indicator = "#e8913a" }
Exhaustion = integer { default = 0  maxvalue = 6  editable = live  indicator = "#d64545" }
Concentration = string { editable = live  indicator = "#3a7bd5"  indicatorLabel = "Concentrating" }
Strikes = slots { number = 3  editable = live  indicator = "#d64545" }
```

Systems that use it: D&D conditions, Exhaustion, Concentration and Down at 0 HP; Fudge's worst wound level; Star Wars injuries; Torg Shock, Wounds, Stymied and Weakened; Mothership Wounds; GURPS Reeling, HT to stay up and Death checks from HP; Dark Conspiracy Wounded, Unconscious, Dead and Down; Over the Edge Strikes.

An integer, modifier or bool field with `aura = "<colour>"` draws an aura around the entity's battlemap token: a circle that moves with the token and rings the tokens inside it. The reach is in the system's `distanceUnit` and is measured from the token's edge.

- An integer or modifier gives the reach itself, and there is no aura while it is 0 or less. A bool draws the aura while it is ticked, with the reach from `auraSize = <number>`.
- The aura is named after the field; `auraLabel = "Aura of Courage"` names it instead. `auraShape = "cone"` makes it a cone that points the way the token faces.
- A field the gamemaster hides from players gives an aura only the gamemaster sees. Auras from the sheet show in the token's aura editor but can only be changed on the sheet.

```
'Aura of Protection' = integer { value = if hasClassFeature (characterTable, "Aura of Protection") then 10 else 0  editable = none  visible = none  aura = "#d4b106" }
Torch = bool { default = false  editable = live  aura = "#e8913a"  auraSize = 20 }
```

Systems that use it: D&D Aura of Protection.

A rolled field named `Initiative` (any case) feeds the encounter initiative tracker. A system that sets `initiativeRolls` (currently only Fudge) makes this a per-campaign list instead: the GM edits it in the campaign settings, starting from the system's list, and any attribute or skill whose name matches (any case) counts. The Call for initiative button then rolls the first enum `keyvalues` entry the character has from that list. Initiative never asks: a roll made with `ask`, such as Fudge's trait roll, rolls there with `asked` 0 and `answered` false.

## The system

Exactly one top-level assignment uses the `system` constructor. Its name is the system's name in the app.

```
Fudge = system
{
    characters = characterTable
    creatures = characterTable
    'Ranged weapons' = weaponStats
    Armour = armourStats
    description = "Simple Fudge rules"
    secondaryTypes = ["Ranged weapons", "Armour", "Other items"]
    itemTypes = ["Ranged weapons", "Armour", "Other items"]
    otherLibararyTypes = ["Classes"]
    extraEntityTypes = [entityTypeDescription ("Spaceships", "spaceship", true, "/systems/starwars/spaceship-entity.png", ["ShipWeapons"])]
    initiativeCompare (item1, item2) = compare (item1, item2)
    quickdice = [1d20, 1d6]
    cssFiles = ["/systems/starwars/starwars.css"]
}
```

| Field | Meaning |
|---|---|
| `characters`, `creatures` | Ruleset for player characters and for creatures (can be the same) |
| other named fields | A ruleset for each library type, keyed by its name |
| `secondaryTypes` | Library item types that can be attached to an entity. Names without a ruleset get just name and description. |
| `itemTypes` | The library types in `secondaryTypes` that are carried things, such as `["Weapons", "Armour", "Gear"]`. Only rows of these types get "Give to…" on a sheet, so spells, talents and moves can't be given away. Lists merge, so an extension that adds an item type lists it in its own `itemTypes`. |
| `otherLibararyTypes` | Library-only types, not attached to entities (typo is required) |
| `extraEntityTypes` | Extra top-level entity types, built with `entityTypeDescription` |
| `initiativeDeck` | Optional. The name of a card deck (ship it in `libraries`). When the gamemaster has added that deck to the session, the encounter's initiative list gets a **Deal initiative** button: the server deals one card to the table for each combatant and posts its name as that combatant's Initiative, replacing any earlier entry so every round can be dealt again. `initiativeCompare` orders the card names. Used by Savage Worlds, Alien and Dragonbane. |
| `initiativeRolls` | Optional. Makes initiative rolls a per-campaign setting with these names as the default, e.g. `["Dex", "Alertness"]`. Leave it out to use the `Initiative` field only. |
| `initiativeCompare (a, b)` | Sort order for initiative. Return `-1`, `0` or `1`. |
| `encounterDifficulty (party, foes)` | Optional. Rates an encounter for the gamemaster, on the encounter page and in the MCP's `create_encounter` and `get_entity`. `party` is the list of the player characters' `encounterStats` records, `foes` that of the other participants whose ruleset has `encounterStats`. Return `{ Label = "High"  Step = 2  Steps = ["Low", "Moderate", "High", "Deadly"]  Detail = "700 / 1,200 XP" }`: `Step` counts from 0 into `Steps`, and `Detail` is optional. Anything else shows no rating. Used by DnD 5e, Pathfinder 2e and Draw Steel. |
| `quickdice` | Dice buttons shown in sessions |
| `cssFiles` | Extra stylesheets, loaded for every campaign of the system. See [Styling a sheet](#styling-a-sheet). |
| `styles` | Optional. Other looks for the sheet, see [Sheet styles](#sheet-styles). |
| `libraries` | Built-in libraries, as paths to JSON files in this repo, e.g. `["/systems/DND/dndsrd2024.json"]`. Every campaign of the system can use their items. |
| `removedLibraries` | Optional. Paths to drop from `libraries`, so an extension can remove or replace a built-in library of its base system. |
| `nameSettings` | Optional. Which name generator suggests names for each type, see [Name settings](#name-settings). |
| `description` | Text shown for the system |
| `distanceUnit` | Optional. The unit `reach`, `range` and other rule distances are written in, e.g. `"ft"`, `"m"`, `"yd"` or `"in"` (inches, for miniatures games). A battlemap in another unit converts them (5 ft = 1.5 m, 1 yd = 0.9 m). |
| `squareSize` | Optional. How far a square is, in `distanceUnit`, on a map that never had its scale set. Without it such maps are 1 m. |
| `distanceUnits` | Optional. Extra units, beside imperial and metric, offered in the campaign's Units setting, e.g. `["yd"]`. The campaign stores its choice as `distance` in its configuration. Players can choose their own units in their settings. |
| `units` | Optional. The system's own units, such as coins or a round of 6 seconds. See [Units](#units). |
| `campaignRules` | Optional. Rule choices the GM makes once per campaign in its settings, such as how ability scores are set: a list of `campaignRule { name = "Ability scores"  text = "How players set their scores."  options = [{ name = "Standard array"  text = "15, 14, 13, 12, 10 and 8." }, "Point buy"] }`. Options are texts or `{ name  text }`; the first is the default. Rules read the choice with `campaignRule ("Ability scores")`. The campaign stores it as `rule.<name>` in its configuration. Lists merge, so an extension can add rules. |
| `entityTypeNames` | Optional. What the app calls the standard entity types, e.g. `[entityTypeName ("Creature", "Threat", "Threats")]` with the helper from `common.frules`. |
| `lowRollsAreLucky` | Optional. Die sizes where a low roll is the lucky one, for the dice log's luck statistics, e.g. `[100]` for a roll-under d100 game or `[20]` where a d20 is rolled under a score. |
| `hints` | Optional. Getting-started notes shown in the create campaign dialog, grouped by `topic` (default "Getting started"): a list of `hint { title = "Checks"  topic = "Play"  text = ["paragraph", "paragraph"] }`. `deck = "Drama deck"` adds a tick box that puts that built-in deck in the new campaign. Keep them in step with `guide.md` when rolls change. |

### Styling a sheet

The app loads only the first file in `cssFiles`, and it replaces the app's own sheet stylesheet, so that file has to style the whole sheet. Start it with

```css
@import url("/systems/sheet.css");
```

`systems/sheet.css` is a shared base: blocks flow in the order the rules list them, `columns = N` becomes a grid under the block's title, nested tables become boxed groups, and slots and clocks get their sizes. On top of it, set the colour tokens on `:root` (see `coc/coc.css`), the fonts with `--sheet-font` and `--title-font` on `.entityView`, and each block's width with `--block`, for example `.entityView .table-skills { --block: 50%; }` (wide blocks are 100%, others a third). Blocks are floated, so each is as tall as its content and rises under a shorter block above it; where a row of one width follows a row of another (halves under thirds), give the new row's first block `clear: left` so it doesn't land under the shortest block above (see `blades/blades.css`). A table can get more columns than `columns` allows with its own `grid-template-columns` on `.table-<name> > table > tbody`. Rows of `customtype` values have no field names in the markup, so label them with `::before` on `> div:nth-child(n)`. Model the look and the placement of blocks on the official sheet. On a phone, every grid wraps to the columns that fit.

The sheet uses these classes:

| Class | On |
|---|---|
| `entityView` | The whole sheet |
| `entityTable` | Each block's wrapper `div`, holding `table > thead th` (the title) and `tbody` |
| `table-<name>` | The same `div`, named after the table: lowercased, spaces to `-`, other characters dropped. `'Ability scores'` is `table-ability-scores`, `'1st Level Spells'` is `table-1st-level-spells`. Nested tables get one too. |
| `wide`, `split2` to `split5` | Blocks with `size = wide` or `columns = N` |
| `namedescription` | Name cells that open a description |
| `slots`, `used`, `unused` | Slot trackers |
| `dicethrow` | Dice roll buttons |

Ship fonts and images next to the stylesheet and refer to them by their `/systems/...` path.

### PDFs

A library can hold PDFs, such as a rulebook, and its items can refer to a page in one. A reference shows on the item and opens the PDF at that page. A built-in library's PDF lives in this repo next to the library JSON file and is referred to by its `/systems/...` path:

```json
{
  "name": "DND SRD 5.2",
  "documents": [{ "key": "srd", "name": "SRD 5.2.1", "url": "/systems/DND/SRD_CC_v5.2.1.pdf", "public": true }],
  "entities": [{ "type": "Spells", "name": "Fireball", "references": [{ "document": "srd", "page": 131 }] }]
}
```

| Field | Meaning |
|---|---|
| `documents[].key` | What references in this library call the PDF |
| `documents[].public` | `true` lets players see the PDF and references to it. The default `false` keeps it for the GM. |
| `references[].page` | Optional: the PDF page to open at, counted from 1 |
| `references[].label` | Optional: text shown with the reference, such as `Stats` |

Several systems can share one PDF through a documents-only library, such as `systems/yze/yze.json` (the Year Zero Engine SRD, for Alien, Forbidden Lands and Vaesen): list it in each system's `libraries`, and their sheets' `reference`s use its key.

### Licences and credits

Ship only content the licence lets us ship: an SRD or rulebook released as open content (OGL 1.0a, ORC, CC BY, CC BY-SA, a publisher's free tabletop or creator licence that covers it). Rules text that isn't open stays out; write the sheet's descriptions, hints and `guide.md` in our own words, and leave out a library rather than guess (the GURPS Lite and Ironsworn rulebook PDFs are not shipped; OSE uses the open Basic Fantasy rules instead of its own SRD). Art is rarely covered: strip images from a PDF whose pictures aren't licensed (`gs -o out.pdf -sDEVICE=pdfwrite -dFILTERIMAGE in.pdf`).

For each system with open content:

- Put a `LICENSE-<system>.md` next to the library: where the data came from (URL, version), what was changed, and the licence's required text. For the OGL that is the full licence with a section 15 that copies the source's section 15 lines exactly; for ORC, the exact attribution notice. Copy those lines from the source, never from memory. Ship the licence text itself where the licence asks (as YZE does with its agreement PDF).
- Say in the library's `description` what it holds, from where, and under which licence.
- Add the attribution to `credits` in the `rules.json` entry. It is shown on the About page.

### Sheet styles

`styles` offers other looks for the sheet beside the one in `cssFiles`, which is called Standard:

```
Fudge = system
{
    cssFiles = ["/systems/Fudge/fudge.css"]
    styles = [
        style { name = "Horror" file = "/systems/Fudge/fudge-horror.css" },
        style { name = "Superheroes" file = "/systems/Fudge/fudge-superheroes.css" }
    ]
}
```

The gamemaster chooses the campaign's style in its settings, and each player can choose their own style for one campaign under that campaign's Your profile, which wins over the gamemaster's choice. A style file replaces the system's stylesheet, so start it with `@import url("/systems/Fudge/fudge.css");` and change only the colour tokens, fonts and borders on top of it (see `DND/dnd-dark.css`). Only files under `/systems/` are used. Keep a name once it is out, since players' and campaigns' choices are saved by name.

### The rules.json entry

| Field | Meaning |
|---|---|
| `name` | The system's name, as in its `system` assignment |
| `location` | The entry `.frules` file |
| `description` | One line, shown when picking a system |
| `tags` | Search and filter words in the create campaign dialog. Reuse existing ones: a genre (`fantasy`, `sci-fi`, `horror`, `modern`, `superhero`, `cyberpunk`...), the dice (`d20`, `d6 pool`, `2d6`, `d100`, `roll under`, `fudge dice`, `cards`...) and a style (`narrative`, `tactical`, `old school`, `light`, `pbta`...) |
| `guide` | Path to the play guide, `guide.md` |
| `credits` | A list of attribution texts (markdown, links allowed) for open content the system ships |
| `nameSettings` | The names of the system's name settings, in order |
| `extensions` | Each with `name`, `location`, `description` and `guide` |
| `sheetImage` | Path to `sheet.webp`, a filled-in character sheet shown in the create campaign dialog |

### Card decks

Card decks are a library type called `Decks` that every system has, so they need no ruleset. A GM makes decks in their own libraries. A system ships decks by putting them in a built-in library listed in `libraries`. In a running session the GM adds a deck from the library. The server then shuffles it and keeps the draw pile, discard pile, table and each person's hand for the whole campaign.

A deck item in a library JSON file:

```json
{
  "type": "Decks",
  "name": "Deck of Many Things",
  "description": "How to use the deck.",
  "images": {},
  "rulesets": [],
  "cards": [{ "name": "Balance", "text": "What the card does.", "copies": 1, "image": "/uploads/..." }],
  "settings": { "whoDraws": "anyone", "drawTo": "table", "gmSeesHands": true }
}
```

| Field | Meaning |
|---|---|
| `images` | The item's images, `{ "url": "image/png" }`. The main image is the back of every card; with no images the backs show the Fudger logo. |
| `mainImage` | Optional: which of `images` is the main one. Without it the first by URL is. |
| `rulesets` | Always `[]`. Decks need none, but apps from before decks only read items that have it. |
| `cards` | `name` is required. `text` defaults to empty, `copies` to 1. `image` is an optional picture for the card's face. `fullImage: true` makes it cover the whole card, for card art with the name and text in it. |
| `settings.whoDraws` | `anyone` (the default) or `gamemaster` |
| `settings.drawTo` | Where a player's draw goes: `hand` (the default, kept secret) or `table` (face up for everyone) |
| `settings.gmSeesHands` | `true` (the default) lets the GM see every hand. Use `false` for games like poker, where the GM plays too. |

See `systems/DND/manythings.json`. Standard playing cards, a 52-card deck and a 54-card deck with two Jokers, are shared in `systems/cards/standard.json`; add that file to `libraries` instead of writing your own.

Each deck has a draw pile, a face-up discard pile, the table, a face-down pile (for folded and burnt cards) and a hand for each person. The GM can deal a number of cards to every player at once.

#### Reading cards in rules

`cards.'Deck name'` is what the person looking at the sheet may see of that deck. The server decides this, so rules never see hidden cards:

| Field | Value |
|---|---|
| `Name` | The deck's name |
| `Draw`, `FaceDown` | Number of cards in the draw pile and in the face-down pile |
| `Table`, `Discard` | Lists of cards, each with `Name` and `Text` |
| `Mine` | The viewer's own hand. On a player's sheet that is the player's hand, but on a sheet the GM looks at it is the GM's. |
| `Hands` | One entry per hand: `Player` (username), `Count`, and `Cards` (empty when the viewer may not see that hand) |

`cards` has no value outside a running session, or before a deck is added. Rules that use it should cope with a missing value. For example, a sheet field for Texas hold'em that passes the hole and community cards to `pokerRank`, a function the system would define itself:

```
'Best hand' = pokerRank(concat(map((c)->c.Name, cards.'Poker'.Mine), map((c)->c.Name, cards.'Poker'.Table)))
```

### Name generators

Name generators are a library type called `Names` that every system has, so they need no ruleset. A d20 button next to the name field of an entity or library item suggests names, and `/name` in the session chat shows names to whoever typed it. A system ships generators by listing their JSON files in `libraries`. The shared ones are in `systems/names/`: `norwegian.json`, `viking.json`, `chinese.json`, `fantasy.json` and `scifi.json`, plus one file per genre setting: `cyberpunk.json`, `gothic.json`, `cosmic.json`, `grimdark.json`, `oldworld.json`, `nightworld.json`, `desert.json`, `barbarian.json`, `wasteland.json`, `weirdwest.json`, `pirates.json`, `samurai.json` (romaji and kanji), `victorian.json`, `bluecollar.json`, `mythicgreece.json`, `arthurian.json`, `egypt.json`, `heroes.json`, `spies.json` and `faerie.json`. A `Names` item in a campaign's own library replaces a built-in one with the same name (any case).

A Names item in a library JSON file:

```json
{
  "type": "Names",
  "name": "Norwegian",
  "description": "Modern Norwegian names.",
  "images": {},
  "rulesets": [],
  "generator": {
    "kinds": ["Person", "Place"],
    "variants": ["Male", "Female", "Farm"],
    "parts": {
      "male": ["Ola:5", "Lars:4", "Magnus", "Håkon"],
      "female": ["Kari:5", "Ingrid", "Silje"],
      "surname": ["Hansen:6", "Olsen", "Haugen"],
      "father": ["Sigurd", "Olav"],
      "farm": { "syllables": [["Hau", "Bak", "Myr"], ["gen", "voll", "rud"]] }
    },
    "templates": {
      "Male": ["{male} {surname}:6", "{male} {farm}:3", "{male} {father|sen}:1"],
      "Female": ["{female} {surname}:6", "{female} {father|sdatter}:1"],
      "Farm": ["{farm}"]
    }
  }
}
```

| Field | Meaning |
|---|---|
| `generator.variants` | The variants a GM picks from, in order. The first is the default. Variants that aren't listed but have templates come after. |
| `generator.templates` | For each variant, a list of templates. One is picked at random, by weight. |
| `generator.parts` | Named parts that templates fill in, see below |
| `generator.kinds` | Optional. What the names are for: `Person` (characters and creatures), `Place` (locations), `Faction` (factions), `Item` (library items), or an entity type name such as `Spaceships`. Without a name setting, the picker offers only the generators whose kinds fit, or all of them when none fit. |
| `generator.scripts` | Optional. Ways of writing the same names, e.g. `["Pinyin", "Characters"]`, or the five languages of `viking.json`. The first is the default. Words then hold one spelling per script, separated by `\|`: `"Wang\|王"`. |
| `generator.joiner` | Optional. Per script, what replaces the spaces in templates, e.g. `{ "Characters": "" }` |

Weights: any word or template can end in `:number`, e.g. `"Ola:5"`. The default is 1, and 0 means never. `{ "v": "Ola", "w": 5 }` works too.

A part is one of:

| Part | Example | Makes |
|---|---|---|
| Word list | `["Ola:5", "Lars"]` | One word, picked by weight |
| Syllables | `{ "syllables": [["Ae", "Syl"], "elfMid", ["ion", "riel"]], "count": [2, 4] }` | A word built from 2 to 4 syllables: the first from the first pool, the last from the last pool, the ones in between from the middle pools in turn. A pool is a list of words or the name of a word part. `count` defaults to the number of pools, at most 12. |
| Pattern | `{ "pattern": "LD-LD" }` | `L` is a random capital letter, `D` a digit, anything else stays as it is: `T4-Q9` |
| Sample names | `{ "markov": ["Gromdak", "Durgash", "Ushnak"], "order": 2, "length": [4, 9] }` | New names that sound like the samples. It learns which letter follows each `order` letters (1 to 4, default 2). `length` defaults to `[3, 12]`. Names that copy a sample are avoided. Use 10 or more samples. |

A template is text with `{part}` slots. Spaces are tidied, so an empty slot leaves no double space. Slot options go after the part name:

| Slot | Meaning |
|---|---|
| `{surname}` | Fill in the part |
| `{father\|sen}` | Add a suffix: `Sigurdsen` |
| `{clan\|cap}`, `{x\|lower}`, `{x\|upper}` | Capitalise, lower case, upper case |
| `{title?}` | Optional: left out half the time |
| `{title?\|cap}` | Options combine |

A slot naming a part that doesn't exist stays in the name as `{part}`, so mistakes show.

GMs can see a preview of every variant when they edit a Names item in a library.

### Name settings

`nameSettings` says which generator a system uses for each of its types. A system with one world has one setting. A system with many worlds has several, and each campaign chooses one when it is created and can switch later in its settings. The first setting is the default. A campaign can also turn name suggestions off.

```
DND = system
{
    libraries = ["/systems/names/fantasy.json", "/systems/names/norwegian.json", "/systems/names/viking.json"]
    nameSettings = [
        nameSetting
        {
            name = "Classic fantasy"
            characters = generator { library = "Fantasy folk" variant = Class.Race }
            creatures = [generator { library = "Fantasy folk" variant = "Monster" }, generator { library = "Fantasy folk" variant = "Orc" }]
            Location = [generator { library = "Fantasy places" variant = "Village" }, generator { library = "Fantasy places" variant = "Tavern" }]
            'Melee weapons' = generator { library = "Fantasy things" variant = "Weapon" }
        },
        nameSetting
        {
            name = "Norse saga"
            characters = [generator { library = "Viking" variant = "Man" }, generator { library = "Viking" variant = "Woman" }]
            Location = generator { library = "Norwegian" variant = "Farm" }
        }
    ]
}
```

- Keys are type names: `characters`, `creatures`, `Location`, `Factions`, `Other`, an `extraEntityTypes` name, or a library type such as `'Melee weapons'`. Library creatures use `creatures`.
- A value is one `generator` or a list. A list shows as buttons in the picker, and the first is chosen when it opens.
- `library` is the name of a `Names` item. It must be in one of the system's `libraries`, or in the campaign's own libraries.
- `variant` is optional and is an expression. It is evaluated against the entity being named, in that type's ruleset, so `Class.Race` gives a D&D dwarf dwarf names. A result that isn't one of the generator's variants, an empty one (a new entity) or a missing `variant` uses the generator's first variant.
- Types a setting leaves out get the generators whose `kinds` fit, as when there is no setting.
- Lists merge, so an extension can add settings with its own `nameSettings = [...]`, listed in its own `rules.json` entry.
- `systems/names/settings.frules` has shared settings (`fantasyNameSetting`, `norseNameSetting`, `modernNorwayNameSetting`, `easternNameSetting`, `spaceNameSetting`, and one per genre file: `neonStreetsNameSetting`, `gothicHorrorNameSetting`, `cosmicHorrorNameSetting`, `grimdarkNameSetting`, `oldWorldNameSetting`, `nightWorldNameSetting`, `desertRealmsNameSetting`, `swordAndSorceryNameSetting`, `wastelandNameSetting`, `weirdWestNameSetting`, `highSeasNameSetting`, `feudalJapanNameSetting`, `gaslightNameSetting`, `blueCollarSpaceNameSetting`, `mythicGreeceNameSetting`, `arthurianNameSetting`, `ancientEgyptNameSetting`, `superheroesNameSetting`, `spyThrillerNameSetting`, `faerieCourtsNameSetting`). Include it and list the ones that fit: `nameSettings = [fantasyNameSetting, spaceNameSetting]`. Define your own setting rather than merging into a shared one, because same-named definitions merge and lists would add up.
- List the same setting names, in order, in the system's `rules.json` entry as `"nameSettings"`. The create campaign dialog reads them from there.

The campaign stores its choice in its configuration as `names`: `["Norse saga"]` for a setting, `[]` for off. Without it the campaign uses the first setting. An unknown name also falls back to the first.

## Rulesets

`ruleset { ... }` is the sheet for one entity type. Each field is a section of the sheet, normally a `table`, `keyvalues` or `list`.

`rulesetConfiguration = { ... }` (or `= configuration { ... }`) inside a ruleset sets library options:

```
rulesetConfiguration =
{
    defaultImage = "/images/spell.svg"
    sortedBy = sort { prefix = "Level" sort = Stats.level }
    filters = [
        filter { name = "Level" prefix = "Level" filter = Stats.level },
        filter { name = "Type" prefix = "" filter = split (",", Stats.Type) }
    ]
}
```

`encounterStats = { Level = Hero.Level }` in the same block gives the numbers an entity brings to `encounterDifficulty` (see the system block). It is worked out on each entity's own sheet, like a field's `value`, and should be a record such as `{ XP = creatureXP (Basics.Challenge) }`.

`tokenSize = sizeSquares (Basics.Size)` in the same block gives how many squares wide the entity's token is when it is first put on a battlemap. It is worked out on the entity's own sheet and should be a whole number; it is kept between 1 and 10, and without it a token takes one square. `sizeSquares` from `common.frules` turns Tiny…Gargantuan and Colossal into 1, 2, 3, 4 or 6 squares. The gamemaster can still resize a token on the map.

`movement = Basics.Speed` in the same block is how far the entity moves in one round, and `dash = Basics.Speed * 2` (optional) how far with a double move such as a dash. When a token is selected, has the turn or is being dragged, the battlemap shades the squares it can reach with each, going round walls, windows and closed doors, and the drag label says whether the drop is within the move, the dash or beyond. Each is a measure such as `30 ft` or `9 m`; a plain number is in the system's `distanceUnit`. Text such as a stat block's `"30 ft., fly 60 ft."` is read with `measureIn`. A missing or zero `movement` shows no range, and a `dash` no longer than the move shows no dash band. Systems that declare `movement` get the "Movement range" badge on the Systems page.

`important = [...]` in the same block lists the fields shown in the compact "important only" view (the session sidebar) for entities that have not marked their own. Name tables (`Combat`) or single rows (`Combat.HP`). Pick what matters most in combat, e.g. `rulesetConfiguration = { important = [Combat, Attributes, Conditions] }`. Fields among them that are `editable = live` can be edited in that view.

`kind = <expr>` in the same block names what the entity is, such as a race, ancestry or creature type: `kind = Class.Race`. When the gamemaster makes a token unknown to players on a battlemap, its label starts as this text, so players see "Dwarf" instead of the name. Without it the label starts empty and players see "Unknown".

### Wizards

`wizards = [...]` in a ruleset's `rulesetConfiguration` gives that entity type step-by-step wizards. Any ruleset can have them: `characters`, `creatures`, extra entity types and library types. A wizard with `creation = true` is offered in the add menu as "Character (wizard)". When the gamemaster adds a blank character, it is marked so that the creation wizard opens for its player the first time the player opens the campaign. A wizard with `available` shows a button in a bar above the sheet for as long as `available` is true, such as a level up wizard.

A wizard can also be opened by a button on the sheet, where a plain button would go but the player has to roll or decide something first, such as a day of rest whose rolled points the player spreads over several scores. Name the wizard in the button with `wizard = dayOfRest` instead of `onClick`, and give the wizard `fromButton = true` so it stays out of the bar above the sheet. The button is greyed out with "Nothing to change now" while the wizard's `available` is false, so a rest wizard should be available only while there is something to heal.

```
dayOfRest = wizard { name = "Day of rest"  fromButton = true  available = isHurt (characterTable)  steps = [ ... ] }
characterTable = ruleset
{
    rulesetConfiguration = { wizards = [dayOfRest] }
    Checks = table { 'Day of rest' = button { wizard = dayOfRest  editable = live } }
}
```

The wizard still has to be listed in `wizards`.

Write each wizard as its own top-level `wizard { ... }` and list them by name. A top-level value without parameters is worked out once when the rules load, which would turn a list of wizards into plain data.

```
makeCharacter = wizard {
    name = "Create character"
    creation = true
    steps = [
        step {
            title = "Species"
            text = "Your species gives your size and speed."
            choose = choice { field = Class.Race  options = map ((r)->{ name = r.Name  text = r.Size }, libraryRaces) }
            blocked = if Class.Race == "Unknown" then "Choose a species" else ""
        },
        step {
            title = "Ability scores"
            blocks = ['Ability scores']
            blocked = if sum (scores (characterTable)) > 72 then "Too high" else ""
            result = [ set { field = Basics.HP  value = 8 + 'Ability scores'.Con.Modifier } ]
        },
        step {
            title = "Spells"
            visible = Class.Caster
            pick = pick { type = "Spells"  options = map ((s)->s.name, library.'Spells')  count = 2 }
            add = [ items { type = "Other items"  names = ["Spellbook"] } ]
        }
    ]
}
levelUp = wizard { name = "Level up"  available = Basics.XP > 300  steps = [ ... ] }
characterTable = ruleset { rulesetConfiguration = { wizards = [makeCharacter, levelUp] } ... }
```

Every part of a step is an expression on the entity the wizard is filling in, worked out like a field's `value`. A wizard never changes the sheet itself: it returns values, and the app builds a new draft from them. Back returns to the draft as it was. The draft is saved only at the end.

- `title`, and `text` shown above the step.
- `visible`: false leaves the step out. It is checked when the player moves on, so a step the player is on stays until they leave it.
- `blocked`: a reason the step can't be left yet, or `""`. A rule that fails, or gives something other than text, blocks the step and says it can't be checked, so give the fields it reads a `default`.
- `choose = choice { field = Table.Field  options = [...] }` shows the options as cards and sets the field to the chosen one's name. An option is a text or `{ name = ...  text = ... }`.
- `blocks = [Table, ...]` shows those blocks of the sheet, to edit as on the sheet.
- `pick = pick { type = "Spells"  options = [...]  count = n }` lets the player tick `count` library items of that secondary type. They are added to the entity, and the step is blocked until exactly `count` of the options are ticked.
- `result = [ set { field = Table.Field  value = ... }, ... ]` sets fields when the player leaves the step. `result` can also be a `changes` value (see [Changes](#changes)), such as `result = startingHitpoints (characterTable)`, and a list can mix `set` with changes. A result that is `refused (reason)` blocks the step with that reason, so `if Class.Level > 1 then refused ("Already trained") else changes { ... }` keeps the player on the step.
  A list field can be set too, to a list of records: `set { field = Talents  value = concat (Talents, [{ Name = "Mighty"  Description = "+1 to melee attacks" }]) }` adds a row. Inside a record literal a bare `Table.Field` names the field's definition, not its value, so build the row in a function from parameters, or write `characterTable.Table.Field`.
- `add = [ items { type = "Gear"  names = [...] }, ... ]` adds those library items when the player leaves the step, unless the entity has an item of that name already.
- `rolls = [ roll { field = Table.Field  dice = "3d6" }, ... ]` gives the step a Roll button. Pressing it rolls every roll of the step at once, sets each field, and shows the dice and the result next to the field's name. The step is blocked until it is rolled. Each `roll` has:
  - `field`, the field it sets, and `label`, the name shown (the field's name if left out).
  - `dice`, the dice as text, worked out on the draft, so it can depend on an earlier choice: `"3d6"`, `"d8"` (one die), `"1d8+2"`, `"2d6+1d4"`, `"4d6kh3"` (keep the highest 3), `"3d6kl1"` (keep the lowest). Dice text that can't be read blocks the step and says why.
  - `plus` (0 if left out) and `times` (1 if left out): the field is set to `plus + times * total`. Both are worked out on the draft before the roll, so `plus = Combat.MaxHP` reads the old value.
  - `min`: the lowest value the field gets, such as 1 hit point.
  - `visible`: false leaves the roll out, so a step can roll only for the skills that were ticked in play: `roll { field = Skills.Climb.Value  dice = "1d10"  plus = Skills.Climb.Value  visible = Skills.Climb.Improve }`. A step whose rolls are all left out has no Roll button and isn't blocked.

  A step is rolled once. `rerolls = n` on the step lets the player roll the whole set again n more times; a reroll works from the values as they were before the first roll. The step's `blocked` is checked after rolling, so it can ask for a reroll ("Your scores are too low; roll again"). `result` runs when the player leaves the step, after the rolls, so it can read the rolled values. Going back to a rolled step shows its roll; going back past it undoes the roll, and the step is rolled again.

```
step {
    title = "Roll your character"
    text = "Roll 3d6 for each ability, in order, then your hit points and gold."
    rerolls = 1
    rolls = [
        roll { field = Abilities.STR  dice = "3d6" },
        roll { field = Abilities.DEX  dice = "3d6" },
        roll { field = Combat.HP  dice = hitDieOf (Class.Class)  plus = Abilities.ConBonus  min = 1 },
        roll { field = Wealth.GP  dice = "3d6"  times = 10 }
    ]
    blocked = if Abilities.STR + Abilities.DEX < 12 then "Your scores are too low; roll again" else ""
}
step { title = "Hit points"  rolls = [ roll { field = Combat.MaxHP  dice = "1d8"  plus = Combat.MaxHP + Abilities.ConBonus  min = Combat.MaxHP + 1 } ] }
```

Keep values the wizard needs but the sheet doesn't show in a table with `visible = none`. A record field shadows a parameter of the same name, so `{ text = text }` refers to itself; name the parameter something else.

## Section types

### table

A labelled group of fields, one row per field.

```
Basics = table
{
    tableLayout = layout { columns = 2  rowTitle = hidden  size = wide }
    Fight = integer { default = 0  valuedice = 1d20 }
    Notes = string { multiline = true }
}
```

A field can also be a plain expression (`HitDie = hitDie (Class.Main.Name, Class.Main.Levels)`), which is shown read-only. Tables nest.

### keyvalues

A table where every row has the same value type, and the row names are keys.

```
Attributes = keyvalues
{
    singular = "Attribute"
    editablekeys = campaign
    keys = ["Str", "Dex", "Con", "Int"]
    valueType = enum
    {
        default = "Fair"
        possiblevalues = fudgevalues
        valuedice = 4df
    }
}
```

- `keys`: the starting keys.
- `editablekeys`: who can add or remove keys. `campaign` (the GM, per campaign) or `character` (the player, per character). Leave it out for fixed keys.
- `valueType = enum { default possiblevalues valuedice }`: a value picked from a list. Stored as the index, shown as the text.
- `valueType = custom { fields }`: each key gets those fields as columns. In them, `Key` is the row's key, unless the row has a field named `Key`.
- `descriptions = { Key = "..." }` and `references = { Key = ["srd", 14] }`: hover text and page references per key, since keys have no field of their own. Quote keys with spaces.

### list

A list of entries the user adds.

```
Gifts = list { singular = "Gift"  editable = character  valueType = nameAndDescription }

'Melee weapons' = list
{
    source = secondary.'Melee weapons'
    singular = "Melee weapon"
    editable = character
    tableLayout = layout { }
}

Features = list { valueType = custom { Level = integer {}  Name = string {}  Description = string {} } }

Languages = list { singular = "Language"  editable = character  valueType = string }
```

- `valueType = nameAndDescription`: name plus description rows.
- `valueType = custom { fields }`: one column per field. Rows read from outside the list, as in `sum (map ((row)->row.Total, char.Styles))`, have their defaults and their computed `value =` fields.
- `valueType = string`: one line of text per row, stored as a plain list of strings. `singular` is the placeholder. Enter adds the next row, and Backspace on an empty row removes it. Use `valueType = string { multiline = true }` for longer texts with formatting and `autocomplete` suggestions.
- `source = secondary.TypeName`: show library items of that type attached to the entity. Leave out `valueType`.
- `filter = expr`: for secondary lists, only show items where `expr` is true, e.g. `filter = spellStats.Stats.level == 1`.
- `autocomplete = listOfStrings`: suggestions when adding.

### custom

A group of fields shown together in one cell, e.g. a skill with a modifier and a rank.

```
Acrobatics = custom { Modifier = modifier { valuedice = 1d20 } }
```

### Field templates

A function whose body is a field (or a `custom` group of fields) can make the same kind of field many times. Writing the field as a call to it puts the field in its place, with the arguments filled in, so it is stored and edited like a field written out in full:

```
skill (base) = custom
{
    Value = integer { default = base  valuedice = d100Roll (characterTable) }
    Half = Value / 2
}

Skills = table { Climb = skill (20)  Dodge = skill (Characteristics.DEX.Value / 2) }
```

Arguments are worked out where the field ends up, so they can refer to the sheet. A template's parameters can have defaults and be named, as for any function: with `skill (base, extra = 5) = custom { … }`, `Climb = skill (20)` and `Swim = skill (extra = 2, base = 10)` are both fields. Only a call that is a field's whole value is expanded; calls inside expressions stay ordinary function calls.

A template's `description` can be built from its parameters by adding texts, as in `named (what) = integer { description = "How good you are at " + what }`; it must still come out as plain text once the arguments are filled in.

A top-level field without parameters works as a type too, for any field type: `die = string { default = "d6"  keys = ["d4", "d6", "d8"] }` and then `Damage = die { default = "d8" }`. The field's own options come first, and the template's fill in the rest.

Such a type's limits also apply to values that aren't fields. `clamp (type, x)` moves the number `x` into the type's `minvalue` and `maxvalue`, and `fits (type, x)` says whether it is already inside them; for a type with `keys`, `fits` says whether `x` is one of them. A limit the type doesn't set doesn't limit. One type can then keep a whole system's wound tracks, results and changes in range:

```
hitpoints = integer { minvalue = 0  maxvalue = 100 }
Current = hitpoints { default = 10  editable = live }
heal (c, n) = changes { (root.Hitpoints.Current) = clamp (hitpoints, c.Hitpoints.Current + n) }
die = string { default = "d6"  keys = ["d4", "d6", "d8"] }
Valid = bool { value = fits (die, Damage) }
```

A field works as the type too: `clamp (Hitpoints.Current, x)` uses the limits written on that field. A system that defines its own `clamp` or `fits` keeps it, and it is used instead.

### Your own section types

Any parameterless assignment that is a table can be used as a type:

```
hitpoints = table
{
    Current = integer { editable = live  default = Max }
    Max = integer { value = maxHitpoints (Class.Main.Name, Class.Main.Levels, 'Ability scores'.'Con'.Modifier)  editable = none }
}

characterTable = ruleset { Hitpoints = hitpoints {} }
```

## Field types

| Type | Options |
|---|---|
| `integer` | `default`, `minvalue`, `maxvalue`, `value` (computed, read-only), `valuedice` (a stored number with `editable = live` shows its input with a Roll button next to it), `render` (text shown instead of the number; the editor then shows −/+ buttons around it), `step` (how much each −/+ click changes the stored number, default 1) |
| `measure` | A number with a unit. `unit` (the field's own unit, such as `"ft"`), `default` and `value` (plain numbers are in `unit`, or give a measure), `description`. Shown in the reader's units; the player can type `9` (in the shown unit) or `30 ft`. A stored plain number from an older `integer` field is read in `unit`. Example: `Speed = measure { unit = "ft"  value = raceSpeed (Race)  editable = none }` |
| `modifier` | Like `integer`, shown with a sign (`+2`), or as its `render` text (Fate shows `render = ladder (Fight)` as "Good +3") |
| `string` | `default`, `multiline = true`, `keys = [...]` (dropdown), `bonus` |
| `bool` | `default` (unset reads as `false`), `radiogroup = "name"` (bools sharing a group act as radio buttons) |
| `selector` | A slider with one position per option. `options = [...]` (the stored text, read with `==`), `default` (an option; unset reads as this), `labels = [...]` (shown text; the first and last sit at the slider ends), `colors = [...]` (`"red"`, `"white"`, `"green"`, `"blue"` or `""`), `hold = [...]` (`"Shift"`, `"Ctrl"`, `"Alt"` or `""`: holding that key picks the option while held). When the selected option is not the default, every dice roll whose dice change because of it is shown in that option's color. Usually `editable = live` and `save = nosave`. Example: `Roll = selector { options = ["Disadvantage", "Normal", "Advantage"] labels = ["Dis", "Normal", "Adv"] colors = ["red", "white", "green"] hold = ["Ctrl", "", "Shift"] default = "Normal" editable = live save = nosave }`, then `if char.Basics.Roll == "Advantage" then ...` |
| `slots` | Checkboxes. `number` (how many), `value` (computed fill), `labels = [...]` (a label under each box, e.g. harm levels), `allowedchange = increase` or `increaseAndClear`, `overflow = allow`, `overflowValue` (what spills into the next track). The stored count is `Name.realvalue`. |
| `clock` | A progress clock: a circle of `segments` (or `number`) parts. Each click fills one, and Clear empties it. Stored and read like slots (`Name.realvalue`), and it takes the same options, including `indicator`. |
| `button` | `onClick = changes { (root.Table.Field) = expr ... }`, or any expression that gives changes, such as `onClick = longRest (characterTable)`. See [Changes](#changes). The button is shown greyed out, with the reason on hover, when there is nothing to change or the changes can't be used. Or `wizard = dayOfRest`, naming a top-level wizard, for a button that has to roll or ask the player first: it opens that wizard (see [Wizards](#wizards)). Give a button `onClick` or `wizard`, not both. |

### Options on any section or field

| Option | Values |
|---|---|
| `editable` | `character` (default; the player edits in the editor), `campaign`, `live` (edited during play), `none` (never) |
| `visible` | `editor` (editor only), `live` (play view only), `none` (hidden), anything else is visible. Can be an expression, e.g. a function returning `visible` or `none`. |
| `tableLayout = layout { }` | `columns` (1 to 5), `rowTitle = hidden`, `size = wide`, `bodymap` (see below) |
| `singular` | Label for one entry, used on add buttons |
| `description` | Hover text on the field's or section's name, e.g. `description = "Raw physical power."`. One short sentence, in our own words. |
| `label` | The name shown on the sheet and read by screen readers, when it should differ from the field's name, e.g. `Fudgepoints = integer { label = "Fudge points" }`. Stored values keep the field's name, so adding a label to an existing field is safe. |
| `checks` | Rules the section or field must keep, as a list of `check { holds = …  message = "…" }`. See [Checks](#checks). |
| `reference` | A book page, `["srd", 6]`, or a list of them, `[["srd", 6], ["Core", 12]]`. The key is a `documents` key in a library the campaign has, including the system's built-in `libraries`; it opens that PDF at the page. Any other key is shown as text ("Core p. 12"). Shown when the reader turns on Page references. |

A table of hit locations can show a body diagram beside it with `bodymap` in its layout. Each field it names becomes a part of the figure, shown with the field's value; clicking a part goes to its row.

```
Armour = table
{
    tableLayout = layout { columns = 4  bodymap = bodymap { Head = "head"  'Right Arm' = "rightArm"  'Left Arm' = "leftArm"  Body = "torso"  'Right Leg' = "rightLeg"  'Left Leg' = "leftLeg" } }
    Head = integer { default = 0 }
    ...
}
```

- Places: `head`, `chest`, `abdomen`, `torso` (chest and abdomen), `rightArm`, `leftArm`, `arms` (both), `rightLeg`, `leftLeg`, `legs` (both). A list such as `["chest", "abdomen"]` covers several.
- A number field with a `maxvalue` (Deadlands' wound levels) is shaded by how close it is to it.
- For a `custom` row per location, `wounds = "Damage"  limit = "Max"` name its damage and hit point fields: the part shows the points left ("3/5") and is shaded by the damage. Without them it shows the row's first number.
- Only a `table` takes it. Give the ruleset a `hitLocation` (see [Attacks](#attacks-defences-and-damage)) so the damage pop-up lights up the place that was hit.

`default` and `value` can reference other fields, e.g. `default = Max`.

### Checks

A check is a rule the sheet must keep that relates several fields, with the message to give when it doesn't: mana at most its maximum, at most two stances ticked, stress no higher than the trauma threshold. Put `checks` on any table, `custom` group, field, field type or ruleset, or on the `custom` row type of a `keyvalues` or `list` section, where every row is checked:

```
Mana = table
{
    Current = integer { default = 0  editable = live }
    Maximum = integer { value = Attributes.Will * 2 }
    checks = [ check { holds = Current >= 0 and Current <= Maximum  message = "Mana must be between 0 and the maximum" } ]
}
```

- **Where names are looked up.** `holds` is worked out like a field in the place the check is written, so a check on a table reads that table's fields by name, and a check on a ruleset can reach every table (`Mana.Current + Stress.Level <= 10`). A check in a field type applies to every field made from it.
- **The gamemaster sees what fails.** Above the sheet, the gamemaster gets a list of the checks the sheet breaks, with their messages. Players don't see it. A check that can't be worked out is listed too, with why.
- **Changes are refused.** A button, or the system's `takeDamage`, whose changes would break a check that holds now is greyed out with the check's message, and nothing is applied. A check that already fails doesn't stop other changes, so a sheet that breaks a rule can still be fixed one step at a time. Editing a field by hand isn't stopped; the gamemaster sees the warning instead.

## Changes

A `changes` value describes what a button sets on the sheet. It is data: making it changes nothing, and a button applies it when clicked. A function can return one, so a rest or a heal can be written once, built from smaller pieces and used by any button.

```
recoverHitpoints (character) = changes
{
    (root.Hitpoints.Current) = character.Hitpoints.Max
    (root.Hitpoints.Temporary) = 0
    (root.Hitpoints.'Hit dice'.realvalue) = 0
}

'Long rest' = button { editable = live  onClick = recoverHitpoints (characterTable) }
```

- **Targets.** Each line sets the field on the left. A target always starts with `root.`, the entity, and names the field as it is stored: integers, strings and bools at `root.Table.Field`, slots and clocks at `root.Table.Field.realvalue`, keyvalues rows at `root.Table.Key.Field`, and a field inside a `custom` group at `root.Table.Group.Field`. A radio-group bool also stores the picked name under the group: set `root.Table.group` too. List rows can't be targets. Write one change per line.
- **Values are worked out first.** Every right-hand side is worked out from the sheet as it is before the click, so no change sees another's result. In `(root.Damage.Scratch.realvalue) = character.Damage.Hurt.realvalue` the old Hurt is moved down, even when a later line clears Hurt. Inline in a button, names are looked up from the button's table as usual; in a function, read the sheet through a parameter (pass `characterTable`).
- **A list of records.** `changes { ... }` gives a list with one `{ Field = "root.Hitpoints.Current"  Value = 12 }` record per line, in order. List functions work on it, so a rule or a test can look at changes without applying them: `count (longRest (characterTable))`, `map ((c)->c.Field, heal (characterTable))`. A record written by hand works too, which lets a path be built as text: `map ((level)->{ Field = "root.Spells." + level + ".Slots.realvalue"  Value = 0 }, spellLevels)`.
- **Nothing to change.** `changes {}` is the empty list. A button whose changes are empty is greyed out with "Nothing to change now".
- **Conditional changes.** Leave changes out with `if` (`else` is required, so give `changes {}`), or drop some with `filter`.
- **Composition.** `combine (a, b, ...)` joins changes into one, in order. It also joins lists of changes, so `combine ([a, b])` is the same as `combine (a, b)`. If anything it joins can't be worked out, the whole result can't be either.
- **The same field twice.** When two changes set the same field, the later one wins: a later line in a block, or a later argument to `combine`. This is the only place where order matters, so `combine (defaults (c), overrides (c))` puts the exceptions last.
- **Refusing.** `refused ("You can't rest in combat")` is a change that applies nothing and says why. A button whose changes are refused is greyed out with the reason on hover, and `combine` with a refusal is refused, so one rule can stop a whole rest: `longRest (c) = if c.Combat.InCombat then refused ("You can't rest in combat") else combine (recoverHitpoints (c), recoverSpells (c))`. The same holds for a wizard step's `result`, a roll's `PushSets` and the system's `takeDamage`, where the gamemaster sees the reason instead of applying the damage. A refusal is a `{ Refused = "reason" }` record in the list, so `count` includes it.
- **Errors.** A button won't apply changes that can't be used, and says why on hover: a target without `root.`, a table or field the sheet doesn't have, a value that isn't a number, text or true/false, or a right-hand side that fails. Nothing is stored then. A line like `x = 1` inside `changes` isn't a change, and is an error.

Fudge's Heal moves every wound one step down, and does nothing when there are none:

```
woundBoxes (char) = char.Damage.Scratch.realvalue + char.Damage.Hurt.realvalue + char.Damage.'Very hurt'.realvalue + char.Damage.Incapacitated.realvalue + char.Damage.'Near death'.realvalue

heal (char) =
    if woundBoxes (char) == 0 then changes {}
    else changes
        {
        (root.Damage.Scratch.realvalue) = char.Damage.Hurt.realvalue
        (root.Damage.Hurt.realvalue) = char.Damage.'Very hurt'.realvalue
        (root.Damage.'Very hurt'.realvalue) = char.Damage.Incapacitated.realvalue
        (root.Damage.Incapacitated.realvalue) = char.Damage.'Near death'.realvalue
        (root.Damage.'Near death'.realvalue) = 0
        }

Heal = button { editable = live  onClick = heal (characterTable) }
```

D&D's Long rest is built from smaller pieces, each usable on its own:

```
recoverExhaustion (character) =
    if character.Conditions.Exhaustion > 0 then changes { (root.Conditions.Exhaustion) = character.Conditions.Exhaustion - 1 }
    else changes {}

longRest (character) =
    combine (
        recoverHitpoints (character),
        recoverExhaustion (character),
        recoverResources (character),
        recoverSpellSlots (character)
    )

'Long rest' = button { editable = live  onClick = longRest (characterTable) }
```

An unset slots or clock reads `realvalue` as 0.

## Extensions and multi-file systems

Assignments with the same name at the same level are merged: constructors combine their fields (recursively), and lists concatenate. An extension only needs the parts it adds:

```
Fudge = system { 'Spells' = spellStats  secondaryTypes = ["Spells"] }

spellStats = ruleset { rulesetConfiguration = { defaultImage = "/images/spell.svg" } }

characterTable = ruleset { Spells = list { source = secondary.Spells  singular = "Spell"  editable = character } }
```

Lists only grow when they merge, so an extension can't take an item out of a base list without replacing the whole list (see [Replacing a definition](#replacing-a-definition)). To swap a built-in library for another, list the old path in `removedLibraries` and the new one in `libraries`:

```
Fudge = system { removedLibraries = ["/systems/Fudge/gear.json"]  libraries = ["/systems/Fudge/extensions/scifi-gear.json"] }
```

### Replacing a definition

Merging only adds. To override a base system's function, list or record instead, write `replace` before the name at the top level of the file. Everything of that name written before it is thrown away, and the new definition takes its place:

```
replace woundFromPoints (points) = if points >= 6 then "Out" else "Fine"

replace spellPotencies = ["Weak", "Strong"]
```

- The new definition may take other parameters than the old one.
- Definitions of the name written after the `replace` merge with the replacement as usual.
- An extension is read after its base system, so it can replace anything the base defines. When nothing of that name comes before the `replace`, the file doesn't load, and the error names it: `replace malus: there is no malus before it to replace`.
- Only whole top-level definitions can be replaced. To change one field of a ruleset, replace the function or template that field calls.

Register an extension under its base system in `rules.json`:

```json
{
  "name": "Fudge",
  "location": "/systems/Fudge/fudge.frules",
  "description": "Simple Fudge rules",
  "extensions": [
    { "name": "Spells", "location": "/systems/Fudge/extensions/spells.frules", "description": "Simple rule-less spells" }
  ]
}
```

A large system can be split into files that the entry file pulls in with `#include` (see `DND/DND.frules`). Each file can add to `characterTable` and the merge puts it together.

## Library data

`library.'TypeName'` is a list of `{ name, data }` for every library item of that type in the campaign. `data` holds the item's ruleset values, e.g. `x.data.classStats.Stats.HitDie`. Items attached to the entity, `secondary.'TypeName'`, have the same `data`.

A field nobody typed into reads as its `default` (a string with `keys` as its first key), as on the sheet, so `weapon.data.weaponStats.Stats.Range` needs no fallback when Range has a default. Where a path may be missing altogether, read it with `valueAt (weapon.data, "weaponStats.Stats.Range", "")`, which gives the fallback instead of failing. See `DND/Generated/CharacterClasses.frules` for turning library items into records with `map`.

## Tests

A test checks that the rules do what the game says, in frules itself. Write it at the top level of a rules file:

```
'Healing moves each wound one step down' = test
{
    given = { Damage = { Hurt = { realvalue = 1 } } }
    holds = (after (heal (characterTable))).Damage.Scratch.realvalue == 1
}
```

| Field | Meaning |
|---|---|
| `given` | Stored values to start from, on a fresh sheet with its defaults. Write them where a button would store them (see [Changes](#changes)): `{ Health = { Wounds = 2 } }`, a slot's `{ realvalue = 1 }`, a keyvalues row's `{ Str = { Value = 14 } }`. Leave it out to test a fresh sheet. A field the sheet doesn't have breaks the test. |
| `holds` | A condition that must be true. It reads the sheet by its ruleset's name, as a field does (`characterTable.Health.Left`), and can call any function. |
| `sheet` | The entity type to test, such as `sheet = "creatures"`. `characters` when left out. |

`after (change)` in `holds` is the whole sheet worked out again with the change applied to the given values, computed fields included: `(after (longRest (characterTable))).Hitpoints.Current == 20`. Each `after` starts from the given values, so `holds` can compare two changes; to apply one change after another, `combine` them. `after` only works in a test.

A test passes, fails (`holds` is false) or is broken: a value can't be worked out, a change sets a field the sheet doesn't have, or `holds` isn't true or false. A broken test says why. The rules REPL runs every test with `:tests`, and the app's test suite runs every system's tests, so a rule change that breaks one is caught before it ships. Tests don't show on any sheet.

## Dependencies

The rules REPL can show how a compiled system's fields and definitions depend on each other. Type one of these commands in place of an expression:

| Command | Shows |
|---|---|
| `:reads characterTable.Stats.DexMod` | The fields and definitions the field's formulas name: its `value`, `default`, `visible` and other options, buttons' `onClick`, and the fields a function reads when the field passes it the sheet, as in `heal (characterTable)`. |
| `:dependents characterTable.Stats.Dex` | Everything that depends on the field, directly or through other fields and functions. A table's dependents include those of its fields. |
| `:cycles` | Fields whose `value`s depend on each other in a circle, such as `A = integer { value = B + 1 }` and `B = integer { value = A + 1 }`. None of them can be worked out. A function that calls itself is not a cycle, and neither is a field whose `visible` reads a field that reads it back. |
| `:unused` | What nothing in the system uses or names, each with its line: functions and definitions that nothing reachable from the system block (or a [test](#tests)) uses, hidden fields (`visible = none`) that nothing reads, writes or names, and library types in the system block that `secondaryTypes`, `otherLibararyTypes` and `extraEntityTypes` never list. Leftover helpers show here, or a name spelt differently where it is used. Names the app reads by convention, such as `combatOutcome` or an `Initiative` field, and hidden fields with options the app reads, such as `indicator`, are never listed. Helpers from `common.frules` and `names/` are left out. |

Names are full paths from the top level, with quotes around names with spaces: `characterTable.'Ability scores'.Dex`. The analysis reads the formulas, not a sheet, so it can't follow a name built from text, such as a field looked up with `valueAt`.
