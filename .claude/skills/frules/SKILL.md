---
name: frules
description: Write, extend or fix Fudger game system rules in the .frules language (the files in fudger2-rules/systems that define character sheets, creatures, library item types, dice and calculations for a tabletop RPG system), and the name generators in systems/names. Use when the user asks to add a new game system, add or change fields on a character/creature sheet, add a secondary/library type, write formulas or dice rolls, add an extension, add or change name generators or name settings, add a character creation, level up or other step-by-step wizard, or fix a .frules parse error.
---

# Writing frules

`.frules` files describe a tabletop RPG system for Fudger: which entity types exist, what their sheets look like, which fields players can edit, and how values and dice rolls are calculated. Rules live in `systems/` in this repo, and each system is registered in `systems/rules.json`. They are parsed by the Elm code in the sibling app repo, `/home/jarl/Development/fudger2/Web/GameSystemParser/src`, and rendered by `/home/jarl/Development/fudger2/Web/src/Sheet`.

Read [reference.md](reference.md) for the full language before writing anything non-trivial, and [internals.md](internals.md) for where the code is, the built-in functions (listed in the app's code, not in reference.md), how to test rolls and the tools in this repo. reference.md is `systems/frules-reference.md` (also linked as `docs/frules-reference.md`), which the rules REPL shows to rule authors, so keep code paths, branches, test helpers and tools out of it and put them in internals.md (`docs/frules-internals.md`). Look at an existing system that resembles the one you are building:

- `Fudge/fudge.frules` — small, complete; enums, slots with overflow, a heal button, secondary item lists, an extension
- `edge/edge.frules` — minimal; custom dice roll, keyvalues with custom value types
- `DND/` — split across many files; library lookups, computed values, regex bonuses, advantage/disadvantage rolls, conditional visibility, and a creation and level up wizard in `Wizard.frules`
- `starwars/sw.frules` — extra entity types (spaceships), custom CSS, one name setting
- `names/*.json` and `names/settings.frules` — name generators (library items of type `Names`) and shared name settings

## Workflow

1. Read `rules.json` and a similar existing system. Learn the game from its rules (an SRD or quickstart where there is one), not from memory: how a roll is read (sum, pool, roll-under, ladder), what counts as a critical, how damage and healing work, how initiative goes, and what a creature's stat block holds. Note what is open content and under which licence before planning libraries or PDFs (see [Licences](reference.md#licences-and-credits)).
2. Write the file(s). Start with `#include "/systems/common.frules"` if you need `compare`, `nameAndDescription` or `entityTypeDescription`. Make each sheet look similar to the game's official character sheet: the same sections in the same order and places, the same field names and groupings, and a similar feel (colours, fonts, borders) through custom CSS where the system has it. A player who knows the paper sheet should find things where they expect them. Copy the layout and look, not the official artwork or logos. Build the stylesheet on `systems/sheet.css` (see Styling a sheet in reference.md), and look at the result: a sheet with only colours set looks nothing like the paper one.
3. Define one `system` at the top level, and point `characters`, `creatures` and every name in `secondaryTypes` at a `ruleset`.
4. Register a new system (or extension) in `rules.json`, with `tags` and, when it ships open content, `credits` (see [The rules.json entry](reference.md#the-rulesjson-entry)). If it has `nameSettings`, list the same setting names there as `"nameSettings"`.
5. For names, add the files from `names/` that fit the setting to `libraries`, and pick or write `nameSettings` (see [Name generators](reference.md#name-generators)).
6. Write a play guide, `guide.md` next to the system's files, and point to it with `"guide"` in the system's (or extension's) `rules.json` entry. It tells an AI gamemaster how to play: how rolls are judged, combat, damage and healing, and which sheet fields matter. Use your own words, and keep it short. The MCP's `get_rules` tool serves it.
7. Validate by parsing (see below). Fix and repeat until it passes.
8. Test the rules in frules, with `test` definitions next to the rules they check, and only what frules tests can't check in the app's `tests/NewSystemsTests.elm` (see [Tests](#tests)). Render both sheets to look at them.
9. Write a sample character and make the sheet image shown in the create campaign dialog (see [Sheet image](#sheet-image)).
10. Go through the checklist below.

## Checklist for a complete system

A system that only parses is a draft. Before calling it done, check each of these, or say why the game has none:

- **Both sheets.** `characters` laid out like the official sheet; `creatures` like the book's stat block, compact, with only what a GM needs at the table. Extra entity types (ships, vehicles, factions) where the game has sheets for them.
- **Every roll does what the game does**, with outcome words, criticals, margins or successes in the result, `ask` for difficulties only the GM knows, and `Push` where the game lets you reroll (see [Results](reference.md#results-with-an-outcome-and-pushing)). A penalty or bonus that adds or removes dice, such as a target's Defense, is asked with the pool form of `ask` (see [An answer that changes the pool](reference.md#an-answer-that-changes-the-pool)), not put in a sheet field. When the roll also asks a Difficulty, ask both in one prompt (see [Two numbers in one prompt](reference.md#two-numbers-in-one-prompt)).
- **Every extra entity type has its own icon**: a simple SVG drawn for it (see `starwars/spaceship-entity.svg` and the app's `/images/*.svg`), never a placeholder such as `/images/armour.svg`, an AI-made raster or official art.
- **Initiative**: a rolled `Initiative` field, `initiativeDeck` for card initiative, or `initiativeRolls`, and `initiativeCompare` in the game's order.
- **Battlemap actions** for every attack, with `reach` and `range` in the system's `distanceUnit`, and `squareSize` where the game uses a grid.
- **Attack resolution** for those attacks: `defence` (a fixed number such as AC) or `defend` rows (Dodge, Parry), `takeDamage` with `changes`, and `combatOutcome`, `opposedRolls`, `automaticDamage` or `damageDiceCount` where the game needs them (see [Attacks, defences and damage](reference.md#attacks-defences-and-damage) and the fudger2 `attack-resolution` skill). Test `takeDamage` on characters and creatures separately. Every system with `action` attacks needs `takeDamage` on both: `Web/tests/CombatCorpusTests.elm` in fudger2 fails without it, unless the system is on its exception list with a reason (only where resolving an attack truly makes no sense).
- **Indicators** for conditions, wounds and down states, in the shared colours.
- **`important`** in each ruleset's `rulesetConfiguration`: what the GM needs in the session sidebar.
- **`editable = live`** on everything that changes in play (HP, stress, conditions, ammo, resources), and a heal or reset `button` where the game has rests.
- **Library types** in `secondaryTypes` for the game's gear, spells, powers or moves, with `filters` and `sortedBy`, and a built-in library of open content where the licence allows (check it with `tools/check_library.py`).
- **`quickdice`** with the game's dice, **`hints`** for the create campaign dialog, and **`guide.md`**, kept in step with each other.
- **Name settings** that fit the world.
- **`description`** on main stats, and `reference` only to pages you have checked in a shipped PDF.
- **Wizards** where the game has a set way to make or advance a character: a creation wizard, and a level up or advancement wizard (see [Wizards](#wizards)).
- **A sheet image**: `sheet-sample.json` with a believable character, and the `sheet.webp` and `"sheetImage"` the app's `sheet-image.py` makes from it.

## Tests

Write tests in frules first. Parsing doesn't show that a rule gives the right result, so every formula, computed value and change you add or fix gets a `test` next to it in the system's files: `'Name' = test { given = { … }  holds = (after (change)).Table.Field == … }` (see [Tests](reference.md#tests)). A computed value is a `holds` on the `given` sheet; a rest, healing, a button's function or a level up is an `after (change)`; a creature is `sheet = "creatures"`. The app's `RulesCorpusTests` runs every system's tests, and the rules REPL runs them with `:tests`; `:cycles` and `:unused` there find fields that depend on each other in a circle and leftover definitions, hidden fields and library types; `Web/unused-rules/unused-rules.sh` in the app repo lists what is unused across all systems.

Use the app's Elm tests only for what a frules test can't check: a roll with set dice and its text, a push, the asked number, sheets drawing, a button clicked in the play view, and wizard steps. `Web/tests/NewSystemsTests.elm` has one `named` list of checks per system, built from helpers that load a system from the corpus, and the app's `tests/CorpusTests.elm` runs them with each system parsed once:

```elm
named "Vaesen"
    [ sheetsDraw vaesen [ "characters", "creatures" ]
    , rollShows vaesen "vaesenRoll (3)" 0 [ [ 6, 2, 6 ] ] "2 successes"
    , offersPush vaesen "vaesenRoll (2)" 0 [ [ 1, 2 ] ] True
    , askedShows pf1e "pf1Attack (19)" 5 15 [ [ 19 ] ] "24 vs AC 15: Critical threat"
    , valueIs vaesen "characterTable.Skills.Agility.Pool" (Number 3)
    ]
```

- `sheetsDraw` fails on any "not supported" cell, which catches field types and references that parse but don't render.
- `rollShows location expression baseline throws expected` rolls an expression as if each dice group came up with the given numbers, one list per group, and compares the result's text. `askedShows` adds the asked number, `unsetShows` leaves it unset, and `asks` checks the prompt's label.
- `offersPush` and `pushSets` check the push button and the sheet changes it makes; `pushShows location expression asked throws pushThrows expected` rolls the push and checks its text (for stress-die chains and rerolls). `dieCountsAre location expression answer counts` checks how many dice each group rolls after an answer, for the pool form of `ask`; `asksSecond` and `twiceAskedShows` check a roll that asks two numbers, and `twiceDieCountsAre` one whose two numbers both change the pool. `valueIs` checks a computed value on a fresh character; prefer a frules test for that.
- Buttons are tested in `Web/tests/RestButtonsTests.elm`: `clicks location entityType before buttonName expected` sets the `before` values, clicks the button in the play view, and checks the updates it sends. `Web/tests/ButtonsCorpusTests.elm` checks that every button of every system can be used on a fresh sheet; a greyed-out button fails it with the reason. What a button's function changes is a frules test with `after`; test the click here only when the play view itself matters.

Test the edges the game cares about, in frules where you can: a critical, a fumble, exactly the target, zero dice, an empty optional group, and a push after a partial success. The expression is added to the system as `testRoll` or `testValue`, so those names are taken. Add the system's location as a constant next to the others. Run it with `./test.sh tests/CorpusTests.elm`, with `RULES_DIR` from a worktree. The tests are app-repo commits, on their own branch.

Give the main stats a `description` (hover text). Give them a `reference` only where you have checked the page in a PDF the system ships: `python3 -I tools/sheet_references.py <book>.pdf "Heading@first-last" ...` prints the pages where a heading stands on its own line. Don't write page numbers from memory. If many fields share one page, put the reference on their section only.

## Wizards

A wizard walks a player through filling in a sheet step by step: making a character, levelling up, buying an advance. The language is in [Wizards](reference.md#wizards); `DND/Wizard.frules` is the full example. Write one when the game has a fixed order of choices (class, background, species, abilities, skills, gear, spells), or a step that is easy to get wrong by hand (point buy, ability bonuses, feats owed at a level).

1. **Follow the book's order.** One choice per step, in the order the rules give them, with a `text` in our own words that says what the choice decides. Put choices that change what comes later first, such as the class before skills and spells.
2. **Choices come from the library.** Offer `options` built from `library.'Type'` items, so a gamemaster's own classes or backgrounds show up too. The options' `text` should help the player choose: hit die, abilities, skills, the item's size or speed.
3. **Keep what the wizard needs in the library, not in text.** If the wizard has to know a class's skill list, starting gear or spells known by level, give the library type structured fields for them (as `classStats` has `Skill choices` and `Equipment A`). Fill them in the library's import script, not by parsing text in frules.
4. **Check every step that can be wrong with `blocked`,** with a reason that says what to do: "Choose 2 more", "Use each of 15, 14, 13, 12, 10 and 8 once". A `pick` checks its count on its own.
5. **Show sheet blocks for what the sheet already edits well** (`blocks = ['Ability scores']`, `blocks = [Skills]`), and use `choose` cards and `pick` for choices from a list.
6. **Use `result` and `add` for what follows from a choice:** a bonus added to scores, gold, starting items. They run when the player leaves the step, and Back undoes them.
7. **Use `rolls` for what the book has you roll:** abilities in order, starting and level up hit points, starting gold. One `roll { field  dice  plus  times  min }` per field, `rerolls` where the game allows a new set, and `blocked` for "too low, roll again". Don't make the player roll on paper and type it into a block.
8. **A creation wizard has `creation = true`.** Give every other wizard an `available` rule that is true only while there is something to do, such as the sheet's own "level up pending" rule, so its button doesn't sit on every sheet. The button shows in a bar above the sheet.
11. **A rest or recovery that has to roll or ask is a wizard opened from a sheet button.** When the book has the player roll and then spread or choose (Dark Conspiracy: a day of rest gives back 1D + END DM points to spread over END, STR and DEX), don't make a button that guesses or a field to type the roll into. Write the wizard with `fromButton = true` and an `available` that holds only while there is something to recover, and put `'Day of rest' = button { wizard = dayOfRest  editable = live }` where the rest button belongs. The wizard: a `choose` step for the kind of rest, a `rolls` step, a step that shows a table of the points to spread (`blocks`, with `blocked` for "2 points left to spread" and "STR has lost only 1 point") and a `result` that applies them and sets the helper fields back to 0. Keep the helper fields in a table that is shown only while there are points to spread (`visible = restShown (Rest.Points)`), since a table with `visible = none` is hidden in the wizard too. `systems/darkconspiracy/darkconspiracy.frules` is the example; test it like `Web/tests/SystemWizards/DarkConspiracy.elm`.
9. **A choice the GM makes once for the whole campaign is a campaign rule, not a step.** The ability score method (standard array, point buy, rolled) is set in the campaign settings through `campaignRules` in the system block; the wizard reads it with `campaignRule ("Ability scores")` and says which method the GM chose. Test it with `campaignRule "Ability scores" "Point buy"` among the draft's values in `TestHelpers.Wizards`.
10. **Values only the wizard needs**, such as the ability method or the equipment option picked, go in a table with `visible = none` on the character, each with `default = ""`.

Test a wizard in the app repo like `Web/tests/DndWizardTests.elm` does. It loads the system from the corpus, builds a small library from JSON, sets the draft's values, and checks each step's options, `blocked` reason, picks, `result` and `add`, and when `available` holds. `Web/tests/WizardPageTests.elm` tests the wizard dialog itself. Then try it in minikube: run the creation wizard to the end, and open the other wizards from the bar above the sheet.

Gotchas:
- **Write each wizard as its own top-level `wizard { }`** and list them by name in `wizards = [...]`. A top-level list without parameters is worked out once when the rules load and loses its structure, so `myWizards = [wizard {...}]` finds no wizards.
- **Give every field a rule reads a `default`.** A rule that reads a field with no value fails, and a failing `blocked` now stops the step with "This step can't be checked" instead of a reason the player can act on (app branch `claude/engine-ergonomics` or later). A string with `keys` defaults to its first key, not `""`.
- **A record field shadows a parameter of the same name.** `option (name, text) = { name = name  text = text }` refers to its own fields. The parser refuses it and names the place (app branch `claude/engine-ergonomics` or later); older apps overflow the stack. Name the parameters `optionName` and `wording`.
- **`visible` is checked as the player moves on.** A step whose rule hides it once it is done, such as "feats owed > 0", stays until the player leaves it, so write `blocked` for the step and `visible` for whether it is needed at all.
- **Count what the player can't pick.** If `pick` asks for "feats owed" but the character can have feats the options don't list, subtract those from `count`, or the step can never be passed.

## Sheet image

The create campaign dialog shows a picture of each system's character sheet, filled in, next to the system list. It comes from `sheet-sample.json` next to the system's rules, drawn by the app's `Web/sheet-image.py`, which writes `sheet.webp` beside the sample and sets `"sheetImage"` in the system's `rules.json` entry. Commit all three.

```bash
cd /home/jarl/Development/fudger2/Web
./sheet-image.py --rules <worktree>/systems --dump <folder>     # the fields to fill in
./sheet-image.py --rules <worktree>/systems <folder> ...        # draw these systems
./sheet-image.py --rules <worktree>/systems                     # redraw every system with a sample
```

A system is named by its folder in `systems/` or its `rules.json` name. The sample sets values the way the MCP's `create_entity` does, with the names `--dump` (and `describe_sheet`) list. Nested objects and dotted names both work, enums by name, rows as lists:

```json
{
  "values": {
    "Investigator": { "Occupation": "Journalist", "Age": 34 },
    "Characteristics": { "STR.Value": 45, "INT.Value": 80 },
    "Other Skills": { "Photography": { "Value": 45 } },
    "Talents": [ { "Name": "Stealthy", "Description": "Once per day, become invisible." } ]
  },
  "secondary": {
    "Weapons": [ { "name": "Longsword" }, { "name": ".32 Revolver", "values": { "Stats": { "Damage": "1d8" } } } ]
  }
}
```

- `secondary` adds library items by type. An item named as in the system's built-in library takes its data from there, and its `values` change that data. Other items are built from their `values` alone.
- Values are set one at a time, in the sample's order, so set a field before the ones whose choices depend on it (DnD's class before its subclass).
- A value the sheet doesn't have, or that is out of range, stops that system with the error. So does a sheet that doesn't draw; the page's console errors are printed with it.

Make the character believable for the game: a real class or career at a low-to-middle level, stats that add up, skills that fit, a few wounds or spent resources, gear from the built-in library, and short lines of background in the game's voice. Fill every section a player would fill; leave computed fields alone. Then read the picture, at least the top and anything that looks empty, like any rendered sheet.

## Validate

The Elm test suite parses every system listed in `rules.json`, resolving `#include`s, and reports the line and column of the first parse error:

```bash
cd /home/jarl/Development/fudger2/Web && ./test.sh tests/CorpusTests.elm
```

For name generators and settings, also run `./test.sh tests/NameLibrariesTests.elm`. It makes names for every variant of every file in `names/`; `CorpusTests` checks that every setting points at a `Names` item and variant the system ships, and that `rules.json` lists the same settings.

The test lives in the fudger2 app repo, runs in Docker, and reads this repo's `systems/` by default (override with `RULES_DIR`). To check a draft without touching `rules.json`, copy `common.frules` and the draft into a scratch folder laid out like `systems/` with its own `rules.json`, and point `RULES_DIR` at it. Includes are resolved by path starting with `/systems/`, so keep the same paths.

From a nested worktree, the test can't find the rules on its own: set `RULES_DIR` to the worktree's `systems/`.

For a built-in library, `python3 tools/check_library.py <system>.frules <library>.json` checks that every item names a type and ruleset the system has, and that every table and field it fills in exists. Libraries made by a script in `tools/` (`srd2024.py`, `cepheus_import.py` and the `*_import.py` files) are fixed in the script and regenerated, not edited by hand.

Pictures: every library type's ruleset gives a `defaultImage`. Use the shared icon for its kind in `systems/icons/` (`talent.svg`, `flaw.svg`, `power.svg`, `sword.svg`, `gun.svg`, `pack.svg` ...), so the same kind of item shows the same picture in every system, and draw a new icon there only for a kind none of them fits. Icons are 25 by 25 line drawings in the style of the others, with one dot set in a break in a line. After writing or regenerating a library, run `python3 tools/library_images.py systems`: it gives each creature, spell and item a picture from `systems/icons/kinds/` by its name (and by its creature type or damage), the same picture for the same name in every system, and leaves entries that have their own picture alone. To change what matches, edit the word lists in that script and run it again.

`Web/sheet-image.py` (see [Sheet image](#sheet-image)) also renders a sheet from a worktree. An older preview: `~/claude-sheet-preview/render.py /systems/<system>/<file>.frules [characters|creatures]` renders it headless to a PNG in `~/claude-sheet-preview/shots/`. It reads the main checkout in `/home/jarl/Development/fudger2-rules`, not a worktree, and needs its server on 127.0.0.1:8766. `~/claude-sheet-preview/all.py <system>/<file> ...` renders several at once. The preview predates asked rolls and shows them as plain numbers, so check those in the tests instead. Read the PNG: look for empty blocks, cut-off text, rows that don't line up, and a layout that doesn't match the paper sheet.

Rules that use an engine feature not yet in production need the app deployed first. Say so in the commit message.

Parsing only proves the syntax. Names that don't resolve and values of the wrong type fail silently at runtime (a blank cell, `0`, or "X not supported"), so double-check every reference against the table it points to.

## Gotchas that break files

- **No comments.** The language has `//` comments, but don't add any to rule files.
- **No `#include` text in strings**, and put every `#include` at the top of the file. The include resolver looks for `#include` anywhere in the file. Other `#` characters, such as colours like `"#d64545"`, are fine.
- **Bare names are letters and digits only.** No `_` or `-`. Anything else needs single quotes: `'Very hurt'`. Quoted names allow only letters, digits and spaces.
- **Strings use double quotes and have no escapes.** A string can't contain `"`. Backslashes are kept as-is, which is handy for regexes.
- **Operators:** `+ - * /`, `==`, `!=`, `>`, `<`, `>=`, `<=`, `and`, `or`, and the functions `not`, `mod` and `abs`. These need the app from branch `claude/rpg-engine-features` or later. `if` and `switch` always need `else`.
- **Every function is called as `f (a, b)`**, including the built-in `max` and `min`.
- **A call at the top level must have its `(` on the same line as the function name.** Inside parentheses, newlines are fine.
- **Same-named definitions merge.** Two `characterTable = ruleset {...}` blocks combine their fields, and two lists concatenate. This is how extensions and multi-file systems add to a base system, but it also means an accidental duplicate name silently merges. Write `replace name = …` at the top level to override a definition instead of merging with it.
- **An option can't name itself.** `visible = if Character.Kind == "Magus" then visible else none` reads its own `visible`; the parser refuses it (app branch `claude/engine-ergonomics` or later). Write `visible = visibleIf (Character.Kind == "Magus")`, or `visibleIf (cond, editor)` to hide it only in play.
- **Don't name a parameter after a field option it sets.** In `strike (reach) = custom { Hit = modifier { reach = reach } }` the name on the right means the option itself; the parser refuses it (app branch `claude/engine-ergonomics` or later). Use another name, such as `reachFeet` or `dieSize`.
- **`otherLibararyTypes` is spelled with the typo.** The code reads that exact name.
- **Don't add to a shared name setting.** Merging into `fantasyNameSetting` from one system would change it for all of them, and its lists would add up. Write your own `nameSetting` instead.
- **Name generators are JSON, not frules.** `#` and quotes are fine there, and names must be original, not taken from published settings.
- **`toInt` of text with a unit is `0`.** `toInt ("30 m")` and `toInt ("Range 80")` both give 0, so ranges read that way silently become "next to the target". Use `measureIn (text)`, which reads `"90 feet"` as `90 ft` (app branch `claude/relaxed-montalcini-69d064` or later), or `numberIn (text)` for the bare first number.
- **A measure doesn't mix with a plain number.** `Speed - 5` is an error when Speed is a `measure`; write `Speed - 5 ft`. Battlemap options (`reach`, `range`, `areaSize`, `auraSize`) still take plain numbers in `distanceUnit`. Write inches as `inch`, since `5 in` reads as `let ... in`.
- **`fold` needs a lambda.** `fold (0 lb, addWeight, items)` gives no value; write `fold (0 lb, (total, w)->addWeight (total, w), items)`. `withSign (n)` and `pluralOf (n, one, many)` replace the usual `signed` and `plural` helpers; a system can't define a function with a built-in's name.
- **A dice group with no dice has empty `rolls`.** It is left out of the roll window and the chat (app branch `claude/engine-ergonomics` or later), so `label = ""` for an empty group is no longer needed. Read its first die with `firstOr (rolls, 0)`.
- **Parameterless field types.** `attr = custom { ... }` used as `Str = attr {}` works everywhere. `die = string { ... }` or `stat = modifier { ... }` used the same way needs the app from branch `claude/engine-ergonomics`; older apps draw "string not supported".
- **A roll's dice list from a function.** `(pool (3), lambda)` and `(pool, lambda)` roll the list of dice the expression gives (app branch `claude/engine-ergonomics` or later). Older apps need the list written out in the pair.
- **Don't define `testRoll` or `testValue`.** The tests in the app add those names to the system, and a same-named function merges with them.
- **Quoted names can't hold `-`, `(`, `)`, `.` or `/`.** `'Flat-footed'`, `'Dmg (M)'` and `'AP/HP'` fail to parse, and the error points at the start of the ruleset, not the field.
- **A computed field in a list row is not stored,** but a row of a `custom` list read from outside (`first (char.'Combat Styles').Total`) now has its `value =` fields worked out (app branch `claude/engine-ergonomics` or later). On older apps work it out again from the stored fields (`Base + Bonus`).
- **A default is shown but not stored.** Library items, attached items and `custom` list rows read from outside get the defaults their fields declare (app branch `claude/engine-ergonomics` or later), so `weapon.data.weaponStats.Stats.Damage` needs no fallback when Damage has a default. Use `valueAt (weapon.data, "weaponStats.Stats.Damage", "")` where the path itself may be missing; it replaces the nested `valueOr` chain and the `noStats` record.
- **An `editable = live` number with `valuedice`** shows its input with a Roll button next to it (app branch `claude/engine-ergonomics` or later). On older apps keep a separate computed field for the roll (`Roll = modifier { value = Current  valuedice = ... }`).
- **`description` must come out as plain text.** The app doesn't evaluate it, but texts added together are joined, so a field template can write `description = "How good you are at " + what` (app branch `claude/engine-ergonomics` or later). Anything else, such as a field reference, is ignored; put per-key text in the section's `descriptions`.
- **A button that has to roll or ask opens a wizard** with `wizard = <top-level wizard>` instead of `onClick` (see Wizards, item 11). It is greyed out with "Nothing to change now" while the wizard isn't available.
- **Buttons take `changes`, not `updates`.** `onClick = changes { (root.Table.Field) = expr }` or a function that returns changes (see Changes in reference.md). `updates { }` is gone: a button that still has it is greyed out. Every target starts with `root.`, and a target the sheet doesn't have greys the button out instead of being stored silently.
- **Button targets must match how the field is stored.** Integers, strings and bools are stored at `(root.Table.Field)`, slots and clocks at `(root.Table.Field.realvalue)`, and keyvalues rows at `(root.Table.Key.Field)`. A radio-group bool also stores the picked name under the group: set `(root.Table.group)` too. List rows can't be targets. Add `editable = live` so the button shows in play.
- **A string a button copies needs a `default`.** A right-hand side that reads an unset string without one can't be stored, and the button is greyed out; `default = ""` fixes it.
- **One change per line.** Inside `changes { }`, a value that ends in a bare name followed by the next target on the same line, `(a) = 'Max HP'  (b) = 0`, parses as a call `'Max HP' (b)`, and the second change is lost.
- **A bool without a default reads as `false`** (app branch `claude/engine-ergonomics` or later). On older apps give it `default = false`, or a button that copies it stores nothing useful.
- **Ship types are called `Spaceships`.** Name generators offer ship names to the `Spaceships` kind, so an extra entity type called Starships gets no ship names.
