# The future evolution of frules

A language design report. It looks at what frules is today, how it should grow as an extensible domain-specific language (Level B), and what to build first.

The current behaviour described here was checked against the implementation (`fudger2/Web/GameSystemParser/src`) and the rules corpus (`systems/`, 293 `.frules` files, 150,846 lines), not taken from the illustrative syntax in the brief. Where this report says "today", it means the code as of 5 December 2026. That includes `changes` values for buttons, which landed that day, and `let`, built from this report (section 10).

## Contents

1. Current language assessment
2. Design principles
3. Small improvements
4. Medium extensions
5. Ambitious capabilities
6. Unified language model
7. Syntax proposals
8. Dependency analysis
9. Prioritised roadmap
10. Recommended next implementation

---

## 1. Current language assessment

### 1.1 What frules is

A file is a list of assignments: constants, functions (`f (a, b) = …`) and constructors (`name { field = value … }`). `#include` splices other files in as text, and assignments with the same name merge. That merge is how extensions and multi-file systems work.

The implementation is one Elm program, used by the web app and by the sheetworker:

| Part | Where |
|---|---|
| Parser | `GameSystemParser.elm` (elm/parser) |
| Syntax tree | `CharacterState.elm` (`Expression`, `Assignment`, `ConstructorDef`) |
| Evaluator | `Interpreter/Eval.elm` |
| Built-in functions, with their documentation | `Interpreter/Builtins.elm` |
| Static checks | `SelfReferences.elm` (nothing refers to itself, so no recursion), `ReservedNames.elm` (built-ins can't be redefined) |
| Rewrites | `FieldTemplates.elm` (field templates), `Optimizer.elm` (constant folding, `valueOr`), `Precompiler.elm` (`#include`) |
| Change values | `Changes.elm` (what a button's `changes` sets, and why it can't be used) |
| Tooling already built on the expression tree | `Interpreter/Explain.elm` ("Why is this number?"), `Interpreter/Memo.elm` (call graph for memoising functions of the entity) |

### 1.2 Values and types

Values are `Text`, `Number` (whole numbers only), `Boolean`, lists, records, functions (closures) and dice.

There is no static typing. Types show up in two places only:
- **Field types** on the sheet (`integer`, `modifier`, `string`, `bool`, `selector`, `slots`, `clock`, `button`), with options such as `minvalue`, `maxvalue` and `keys`.
- **Parameterless field templates**, which already act as user-defined field types: `die = string { default = "d6"  keys = ["d4", "d6", "d8"] }`, then `Damage = die { default = "d8" }`.

### 1.3 The expression language

| Construct | Status today |
|---|---|
| Arithmetic `+ - * /` (integer division), comparisons, `and`/`or`, `not (x)` | Supported |
| `if … then … else …` | Supported; `else` is required |
| `switch v case a then x … else y` | Supported, desugared to `if` with `==` |
| Lambdas `(x)->…` | Supported; closures |
| Calls | Only on a name: `f (x)`. A function held in a parameter can be called by that name. `record.f (x)` can't be parsed. |
| Records | `{ A = 1  B = 2 }` or `name { … }`. Fields are lazy and can read their siblings, like a table. |
| Property access | `expr.Field` on any record |
| `let … in` | Supported from December 2026 (section 10) |
| Strings | No escapes, no `"` inside, no interpolation |
| Comments | None. The corpus has no comments at all, because there was no comment syntax. `//` comments have since been added (3.2). |

Built-in functions: `map`, `filter`, `fold`, `first`, `item`, `count`, `sort` (numbers only), `reverse`, `concat`, `combine` (joins changes), `toList`, `sum`, `max`, `min`, `mod`, `abs`, `not`, `contains`, `toLower`, `split`, `replace`, `toString`, `toInt`, `numberIn`, `withSign`, `pluralOf`, `firstOr`, `valueAt`, `intValueFromEnumString`, `ask`, `raises`, `distance`, `distances`, `campaignRule`, `bonusFrom`, `bonusWithValue`, `visibleIf`. Missing: `find`, `any`, `all`, `sortBy`, `groupBy`, `join`.

### 1.4 State changes today

Three mechanisms describe "set these fields to these values":

1. **Buttons** take a `changes` value: `onClick = longRest (characterTable)`, where `longRest` returns `changes { (root.Hitpoints.Current) = character.Hitpoints.Max … }`. A `changes` value is a list of `{ Field  Value }` records, so functions can build, return, filter and inspect it, and `combine` joins several. All 592 buttons in the corpus were rewritten from the older `updates { … }`, which is no longer run.
2. **Wizard steps:** `result = [ set { field = Basics.HP  value = … } ]`.
3. **Roll results:** `PushSets = [ { Field = "characterTable.Status.Stress"  Value = stress + 1 } ]`, with a path written as text from the ruleset's name instead of from `root`.

Buttons now have a real change value. Wizards and pushes still have their own shapes for the same idea.

### 1.5 Strengths

- **Small and declarative.** A system is data plus pure expressions. Rules never mutate anything.
- **Records everywhere.** Tables, rulesets, constructors and returned results all evaluate to the same lazy record, with the same scoping. This is the strongest unifying idea in the language, and the proposals below lean on it.
- **First-class dice.** `([dice], lambda)`, `ask`, explosions, faces, pushes and outcomes cover 234 very different systems.
- **Composition by merging.** `#include` plus same-name merging gives extensions without any module system.
- **Explanations already exist.** "Why is this number?" walks the expression tree.

### 1.6 Limitations, with evidence from the corpus

| Limitation | Evidence |
|---|---|
| String building is noisy | `toString` is used 3,080 times, 1,593 of them in `+ toString (…) +` chains. `swordswizardry.frules:263` has 12 on one line. |
| Long positional argument lists | Up to 10 positional parameters (`oldgods.frules:48`, `tde5.frules:68`), and about 844 calls pass a bare `true` or `false` |
| The whole entity is threaded by hand | `characterTable` is passed as an argument 3,538 times |
| No names for intermediate values | Repeated sub-expressions, such as `natural + bonus` three times in `pf2Result` (`pf2e/core.frules:27`), and helper functions that only exist to name a value |
| Missing list operations | `count (filter …)` 385 times, `first (filter …)` 21 times, `fold` 118 times |
| Absence is implicit | `== ""` checks 391 times. `firstOr` and `valueAt` exist because a missing value has no name. |
| Enums are untyped strings | `keys = [ … ]` 2,089 times and `switch` 1,076 times compare strings, so a typo silently takes the `else` branch |
| Errors are silent | An argument that fails becomes an empty record, list items that fail are dropped, an `if` whose test fails takes `else`, and missing or extra arguments are ignored. The only errors anyone sees are parse errors, and those give a row and column in the spliced text (after `#include`) with raw parser terms. |
| Three shapes for state changes | Buttons use `changes`, wizards `set { field  value }` and pushes `{ Field  Value }` with a different path root |
| No documentation inside the rules | Zero comments; only `description =` on fields |

---

## 2. Design principles

Level B means rule authors define types, records, functions, constraints and reusable mechanics inside one fixed programming model, and never extend the language itself. For frules, that comes down to these rules:

1. **Every feature must reduce to one of five concepts** (section 6): expressions, functions, records, lists and changes. A proposal that needs a sixth concept has to justify it.
2. **Records are the type system.** A "type" is a record shape, optionally with constraints and checks. There are no classes, no inheritance and no user-written type parameters.
3. **Values, not effects.** Anything that changes state is a value that describes the change. The app applies it; rules never run commands.
4. **Grow what exists.** Extend `switch` rather than add `match`; extend field templates rather than add `type`; give wizards and pushes the `changes` value buttons already have, rather than a fourth shape.
5. **Silent failure must become visible failure.** It doesn't have to be fatal, but the author has to be able to see it, with a place in the source.
6. **No breaking changes to stored data.** Sheets are stored as JSON keyed by field names. Enum values, constraint checks and changes must read and write the same JSON.
7. **Tooling comes from the expression tree**, not from extra syntax: explanations, dependency graphs and documentation.
8. **Static checking is gradual.** The language stays dynamic. A checker can find typos, wrong argument counts and unknown fields at load time without anyone writing a type.

---

## 3. Small improvements (Horizon 1)

Each proposal gives the brief's ten points in a compact form.

### 3.1 `let` expressions — **Small. Built.**

1. **Problem.** A value used several times in a function is written out several times, or gets a helper function that exists only to name it.
2. **Today.** Not supported. Fields inside a record can name parts, but they leak into the result.
3. **Missing.** Private local names.
4. **Syntax.** `let total = natural + bonus  degree = degreeOf (total, dc) in { Value = total  Outcome = degree }`. The bindings use assignment syntax, as in a table, and may go on their own lines.
5. **Semantics.** The bindings are a new scope, like a table's. They are lazy, may refer to each other in any order, may be functions, may not refer to themselves, and may not redefine a built-in.
6. **Level B fit.** Pure naming. It adds no new kind of value.
7. **Complexity.** Low. One syntax-tree node, and one case in every pass that walks expressions.
8. **Compatibility.** Full. `let` and `in` are keywords only where an expression starts, so `letter` and `index` are still names. All 293 corpus files parse and evaluate as before.
9. **Depends on.** Nothing. Later features (switch bodies, functions that build `changes`, tests) use it.
10. **Use case.** `pf2Result` in `pf2e/core.frules` works out `natural + bonus` once and the degree of success once.

### 3.2 Comments and documentation comments — **`//` built. `///` doc comments not wanted.**

1. **Problem.** There is no way to explain a rule in the file itself.
2. **Today.** No comment syntax at all.
3. **Missing.** Line comments, and doc comments that tools can read.
4. **Syntax.** `// note` ends at the line break. `/// text` before an assignment documents it:
   ```
   /// The character's initiative: Dex plus any bonus.
   initiative (char) = char.Dex + char.InitiativeBonus
   ```
5. **Semantics.** `//` is whitespace. `///` lines attach to the next assignment as its documentation. **Built (December 2026):** `//` and `///` are both comments, wherever whitespace may go, and `#include` is followed only when it starts its line, so a commented-out include is ignored. `///` is only a comment: it isn't attached to anything (see the decision below).
6. **Fit.** Neutral. Doc comments let the REPL, the editor's autocomplete and an MCP tool describe user functions as they already describe built-ins (`Builtins.documented`).
7. **Complexity.** Low for `//`, which only replaces `spaces` in the parser. Medium for `///`, which needs a field on `Assignment`.
8. **Compatibility.** `//` must not break strings or URLs. Strings are lexed first, so `"https://…"` is safe.
9. **Depends on.** Nothing. Good errors (3.9) would use the same position data.
10. **Use case.** Explaining a house rule or an edition difference next to the formula it changes.

**Decision** (December 2026): the user doesn't want `///` doc comments. `//` comments stay, as plain whitespace; nothing attaches them to definitions, and tools describe user functions without them.

### 3.3 String interpolation — **Small. Built.** The corpus had no string with a brace, and a corpus test keeps it that way for any brace that is not an interpolation.

1. **Problem.** The 1,593 `+ toString (…) +` chains.
2. **Today.** Not supported.
3. **Missing.** Embedding expressions in text.
4. **Syntax.** `"{natural + bonus} vs DC {dc}"`, with `{{` for a literal brace.
5. **Semantics.** Desugars to `+` and `toString`, so it has the same meaning and the same explanation terms as today's chains. A number is formatted as `toString` does, and `withSign (x)` can still be used inside: `"{withSign (bonus)}"`.
6. **Fit.** Good.
7. **Complexity.** Low in the parser. It needs a corpus scan first.
8. **Compatibility.** This is the one real risk: an existing string with a `{` would change meaning. Gate it with a corpus test that counts strings containing `{`, and fix any by hand before turning interpolation on.
9. **Depends on.** Nothing.
10. **Use case.** `Text = "{successes} successes, {banes} banes"` in Year Zero rolls.

### 3.4 Better list operations — **Small. Built.**

1. **Problem.** `count (filter …)` 385 times and `first (filter …)` 21 times; sorting records needs `fold`.
2. **Today.** `map`, `filter`, `fold`, `sum`, `sort` (numbers), `count`, `first`, `firstOr`, `concat` and `reverse` exist.
3. **Missing.** `find (fn, list)`, `any (fn, list)`, `all (fn, list)`, `sortBy (fn, list)`, `groupBy (fn, list)` (a list of `{ Key  Items }`) and `join (separator, texts)`.
4. **Syntax.** Ordinary built-in calls.
5. **Semantics.** `find` gives no value when nothing matches, which fits section 3.6. `groupBy` keeps the order of first appearance.
6. **Fit.** Built-ins, not new syntax.
7. **Complexity.** Low. Each is a few lines in `Builtins.elm`, and gets its REPL documentation for free.
8. **Compatibility.** A rule system that already defines a function with one of these names would be refused (`ReservedNames`). Check the corpus first and rename those.
9. **Depends on.** Nothing.
10. **Use case.** `any ((c)->c.Name == "Prone", Conditions)` instead of `count (filter (…)) > 0`.

### 3.5 Named arguments and default parameters — **Small to medium. Built.** A default becomes `let x = orElse (x as given, default)` inside the function, and named arguments are put in place once the whole system is parsed. A missing argument without a default is a checker warning, not yet an error.

1. **Problem.** Ten positional parameters, bare `true`/`false` arguments, and arguments that go missing without anyone noticing.
2. **Today.** Positional only. Missing arguments are silently unbound.
3. **Missing.** Naming arguments at the call, and defaults in the definition.
4. **Syntax.**
   ```
   weaponDamage (dice, kind = "slashing", magical = false) = …
   weaponDamage (2d6, magical = true)
   ```
5. **Semantics.** Positional arguments first, then named ones. A parameter with a default may be left out. A call that leaves out a parameter without a default, names an unknown parameter or passes too many arguments is an **error at load time**, with the call's position.
6. **Fit.** Good. It removes the commonest silent failure.
7. **Complexity.** Medium. It touches the parser, binding (`Eval.bind`), field-template substitution and memoisation keys.
8. **Compatibility.** Positional calls are unchanged. Making a missing argument an error may surface existing bugs in the corpus, so roll it out as a warning first.
9. **Depends on.** Source positions (3.9), for a useful message.
10. **Use case.** `skillDice (n1, a1, n2, a2, n3, a3, sr, penalty, fate)` in `tde5/tde5.frules` becomes readable at each call.

### 3.6 Optional values — **Small. Built** (`orElse`, `has`, `nothing`, and `case nothing` in `switch`).

1. **Problem.** Missing data is represented by `""`, `0`, empty lists, and the evaluator's own "no value".
2. **Today.** frules already has an absent value: `first ([])`, a missing field and a failing expression all give "no value". `firstOr`, `valueAt`, and the way `max`, `min` and lists skip absent items are built around it.
3. **Missing.** A name for it, and one way to test for it and fall back.
4. **Proposal.** No `Option` or `Maybe` wrapper. That would mean wrapping and unwrapping throughout 150,000 lines for little gain in a dynamic language. Instead:
   - `orElse (x, fallback)`: `x` if it has a value, otherwise `fallback`. This generalises `firstOr` and `valueAt`.
   - `has (x)`: true when `x` has a value.
   - `nothing`, a name for the absent value, and a `case nothing then …` arm in `switch` (section 4.3). Not `none`: `none` already means "hidden" or "not editable" as an option value.
5. **Semantics.** Absence is a value state, not a type. It travels through property access, so `orElse (character.Weapon.Damage, 0)` works when there is no weapon.
6. **Fit.** It names what already exists.
7. **Complexity.** Low.
8. **Compatibility.** Full.
9. **Depends on.** Nothing. The static checker (3.9) can later warn about reading a field that may be absent.
10. **Use case.** `orElse (first (secondary.Armour).data.AC, 10)`.

### 3.7 Record update — **Small. Built.**

1. **Problem.** Building a record that is "this one, but with HP 10" means copying every field.
2. **Today.** `record with { … }` is built. Nested records combine as same-named tables do; any other value replaces the old one. Unlike top-level merging, lists are replaced rather than joined, since `x with { Tags = [] }` should mean an empty list. The update is written as a call to an internal `#with`, so every pass that reads calls already handles it.
3. **Missing.** Nothing.
4. **Syntax.** `character with { HP = 10  TemporaryHP = 0 }`.
5. **Semantics.** A new record with the fields on the right replacing those on the left, using the same rule as top-level merging for nested records (fields combine). The original is unchanged. Fields of the new record that read siblings see the new values, as in a table.
6. **Fit.** It is the language's existing merge, made available as an expression.
7. **Complexity.** Low to medium. Needs care with the laziness of record fields.
8. **Compatibility.** `with` becomes a keyword after an expression; check the corpus for names called `with`.
9. **Depends on.** Nothing. `changes` (5.1) describes the same idea for stored state.
10. **Use case.** Simulating "the character after a hit" when working out encounter odds.

### 3.8 Better errors — **Medium. A prerequisite for much else.**

**Status:** the load-time checker is built (unknown names, unknown functions, argument counts, named arguments, unknown fields of `{ }` records), and so are positions on assignments and a source map: splicing an include leaves `//@file "<url>" <line>` comments that parse errors and warnings read back to name the file and line. Enum literals, absent values in arithmetic and keeping evaluation errors are not.

1. **Problem.** Most failures are silent, and parse errors are hard to read.
2. **Today.** Parse errors give a row and column in the spliced text and raw parser terms (`ExpectingSymbol`). Evaluation errors have a field path and five problem kinds (`Interpreter/Error.elm`), and are usually swallowed into "no value".
3. **Missing.** Source positions in the syntax tree; a source map from spliced text back to file and line; errors that are kept instead of swallowed.
4. **Proposal.**
   - Wrap expressions and assignments with their position (file, line, column).
   - Turn the include splicing into a list of `(file, text)` so positions map back to files.
   - A **load-time checker** that reports unknown names, wrong argument counts, unknown fields of known record shapes, enum literals that aren't in the enum, and absent values used in arithmetic. It doesn't change what rules mean; it only reports.
   - At evaluation time, keep the first error of a field so the sheet editor (gamemaster only) and the REPL can show "Total: `Str` is not a number (line 14 of pf2e/core.frules)" instead of an empty cell.
5. **Semantics.** Unchanged. Errors are reported, never fatal at play time.
6. **Fit.** Essential for a language whose users aren't programmers.
7. **Complexity.** Medium to high: every pass carries positions.
8. **Compatibility.** Full. The checker starts as warnings.
9. **Depends on.** Nothing. Named arguments, enums and constraints depend on it.
10. **Use case.** A typo `'Abilty scores'.Str` today silently gives nothing. It should say which file, line and table.

---

## 4. Medium extensions (Horizon 2)

### 4.1 Constrained types — **Medium. `clamp` and `fits` built.**

1. **Problem.** Ranges and allowed values are repeated on every field (`minvalue`/`maxvalue` 4,446 times), and clamping is repeated in expressions (`min (max …)` 102 times).
2. **Today.** Parameterless field templates are named field types with options, and fields take `minvalue`, `maxvalue` and `keys`. Nothing applies to a value that isn't a field, such as a function's result or a record built in a roll.
3. **Missing.** Constraints on records, which are checks (4.2). `clamp (type, x)` and `fits (type, x)` are built: they read `minvalue` and `maxvalue` (and, for `fits`, `keys`) from a field type or a field. Because Gamma World already defines its own `clamp (n, low, high)`, and defining a function named after a built-in is refused, these two are built-ins a system's own function of the same name overrides.
4. **Syntax.** Keep the existing words and the template mechanism:
   ```
   hitpoints = integer { minvalue = 0  maxvalue = 100 }
   percentage = integer { minvalue = 0  maxvalue = 100  render = toString (value) + "%" }
   Current = hitpoints { default = 10 }
   ```
   Add `clamp (hitpoints, x)` to fit a value into a type, and `fits (hitpoints, x)` to test it.
5. **Semantics.** A field type is a record shape: a base kind plus options. On a field, constraints work as today. On a value, `clamp` and `fits` read the same options. A record type is a template whose fields have types, so a record constraint is just the constraints of its fields. Rules that relate several fields are invariants (4.2).
6. **Fit.** Reuses templates. There is no `type` keyword and no second type system.
7. **Complexity.** Medium.
8. **Compatibility.** Full. **Decimals are left out on purpose**: values are whole numbers, and every game in the corpus works in whole numbers. `Percentage = decimal` would add a numeric kind to every operator for a case that `integer` plus `render` already covers.
9. **Depends on.** Good errors, for reporting values that don't fit.
10. **Use case.** One `wounds` type with `minvalue = 0  maxvalue = 3` used by every wound track in a system.

### 4.2 Invariants (checks) — **Medium. Built.**

1. **Problem.** Rules that relate several fields (mana at most maximum mana; at most two ticked stances) can only be written as computed fields or wizard `blocked` texts.
2. **Today.** Built as proposed: `checks = [ check { holds  message } ]` on any table, `custom` group, field, field type or ruleset (`Checks.elm` in the app). The gamemaster sees failing checks above the sheet, and a button's or `takeDamage`'s changes that would break a check that holds now are refused with its message. Checks that already fail don't block other changes, so a broken sheet can be repaired step by step. Hand edits aren't stopped.
3. **Missing.** Enforcement for wizard results and pushes, which apply their changes elsewhere; "unless the change says otherwise".
4. **Syntax.** The wizard's shape, generalised:
   ```
   Mana = table {
       Current = integer { editable = live }
       Maximum = integer { value = … }
       checks = [ check { holds = Current >= 0 and Current <= Maximum  message = "Mana must be between 0 and the maximum" } ]
   }
   ```
5. **Semantics.** A `check` is a boolean expression evaluated in the record's scope, plus a message. Checks on a table apply to every entity of that ruleset; checks in a template apply wherever the template is used. They are evaluated (a) when the sheet is shown, as a warning the gamemaster sees, and (b) when a change value (5.1) is applied: a change that breaks a check is refused with its message, unless the change says otherwise.
6. **Fit.** One general concept: a predicate with a message, attached to a record. Wizard `blocked` becomes a special case.
7. **Complexity.** Medium, mostly in the app (showing and refusing).
8. **Compatibility.** Full; `checks` is a new option.
9. **Depends on.** Changes (5.1), for enforcement.
10. **Use case.** Blades in the Dark: stress can't go above the trauma threshold without taking trauma.

### 4.3 Pattern matching — **Medium. Built.**

1. **Problem.** `switch` compares one value with `==`, one value per case.
2. **Today.** `switch` (1,076 uses) with `case … then … else …`. A case can list several values (`case "Fire", "Cold" then …`), and `case nothing` matches a missing value (it is `not (has (value))`, so `""` and `0` don't match). The checker warns about case texts that aren't one of the subject field's keys.
3. **Missing.** Exhaustiveness: `else` is required in frules, so there is no switch without one to warn about.
4. **Syntax.** Extend `switch`; no new `match` or `=>`:
   ```
   damageCategory (damage) = switch damage.Type
       case "Fire", "Cold" then "Elemental"
       case "Poison" then "Special"
       case nothing then "None"
       else "Physical"
   ```
5. **Semantics.** A case matches if the value equals any of its values. `case nothing` matches an absent value. When the subject's type is an enum (4.4), the checker warns about values that aren't in the enum and, without an `else`, about missing ones. Record patterns (`case { Type = "Fire" }`) are left out: property access plus `if` covers them.
6. **Fit.** It grows an existing construct.
7. **Complexity.** Low.
8. **Compatibility.** Full.
9. **Depends on.** Enums, for exhaustiveness.
10. **Use case.** Mapping damage types to resistances in D&D.

### 4.4 Enums — **Medium. Built, without `values (type)`.**

1. **Problem.** String sets are spelled out on every field and compared as plain strings.
2. **Today.** `string { keys = […] }`, `selector { options = […] }` and `keyvalues` `enum` (which stores the index, not the text).
3. **Missing.** `values (damageType)`. Built: the load-time checker reads the `keys` of every field, from the field itself, from the field type it is made from or from a list constant, and warns when `==`, `!=` or a `switch` case compares it with a text that isn't one of them. Names with a definition without literal keys, parameters and names the app binds (a row's `Key`) are skipped, which kept the corpus free of false warnings.
4. **Syntax.** A field template, which is already how frules names types:
   ```
   damageType = string { keys = ["Physical", "Fire", "Cold", "Poison", "Psychic"] }
   Type = damageType { default = "Physical" }
   ```
   plus `values (damageType)`, which gives the list.
5. **Semantics.** Values stay strings, so stored JSON is unchanged. The checker knows a field's or template's `keys` and warns when a literal compared with it isn't one of them.
6. **Fit.** No new value kind.
7. **Complexity.** Low for the template use; medium for the checker.
8. **Compatibility.** Full. `keyvalues` `enum` keeps storing indexes.
9. **Depends on.** The checker (3.8).
10. **Use case.** A typo `"Fier"` in a resistance table is reported at load time instead of never matching.

### 4.5 Modules and namespaces — **Medium. Built.**

1. **Problem.** Every function in a system shares one namespace, which is a problem for shared libraries of rules.
2. **Today.** `#include`, same-name merging, and calls through records: `Combat.attack (x)` is parsed as a call to an internal `#call` with the record and the field name, which binds the function's parameters in the record's own scope.
3. **Missing.** Nothing.
4. **Syntax.** A module is a record:
   ```
   Combat = {
       attack (bonus, target) = …
       damage (weapon) = …
   }
   Hit = modifier { value = (Combat.attack (2, 15)).Value }
   ```
5. **Semantics.** A module is just a record whose fields are functions, so modules merge, nest and can be passed around like any record. Name clashes between two included modules are top-level clashes, solved by the module name. No `import` or visibility keywords: a field whose name starts with a lower-case letter is a function or helper by convention, and documentation comments say what is public.
6. **Fit.** It needs no new concept.
7. **Complexity.** Low. The parser allows a call after a property, and the evaluator calls a closure taken from a record.
8. **Compatibility.** Full.
9. **Depends on.** Nothing.
10. **Use case.** A shared `YearZero` module used by Alien, Vaesen and Forbidden Lands.

### 4.6 Generics — **Not recommended.**

frules is dynamically typed, and records are structural, so every function is already generic: `heal (x) = x with { HP = min (x.HP + 10, x.MaxHP) }` works on anything with `HP` and `MaxHP`. User-written type parameters would add notation without adding anything authors can express. If the checker grows, it should infer record shapes (row polymorphism, in type-theory terms), invisibly to authors.

### 4.7 Structured results — **Already supported.**

Roll lambdas already return records (`Text`, `Value`, `Outcome`, `Push`, `PushSets`), and `encounterDifficulty` returns `{ Label  Step  Steps  Detail }`. Any function can return a record. What's missing is only documentation and a convention. A dedicated `Result` type isn't needed: success and failure in games aren't a success/error split but a scale (critical, success, partial, failure), which `Outcome` already carries.

### 4.8 Reusable conditions — **Already supported.**

`isWounded (char) = char.HP < char.MaxHP` is an ordinary function returning a boolean, and can be used anywhere an expression is. The only proposal is the `any`/`all` built-ins (3.4) and documenting the pattern.

---

## 5. Ambitious capabilities (Horizon 3, except 5.1)

### 5.1 Changes as values — **Major capability. Built.** Checks are enforced for buttons and `takeDamage`, not yet for wizard results and pushes.

`changes` landed on 5 December 2026 (fudger2 `402b5209`, fudger2-rules `64f3663`), and it already meets most of the brief's goals:

| Goal from the brief | Status |
|---|---|
| A value, not a command | Built. `changes { (root.T.F) = expr }` is a list of `{ Field  Value }` records, and making one changes nothing. |
| Returnable from functions | Built. `onClick = longRest (characterTable)` |
| Composable | Built. `combine (a, b, …)`; a later write to the same field wins. |
| Conditional | Built. `if … then changes { … } else changes {}`, or `filter`. |
| Reusable | Built. D&D's long rest is `combine` of four smaller functions. |
| Inspectable | Built. It is a list, so `count`, `map` and `filter` read it. |
| Testable on its own | Built. Elm tests inspect it (`Web/tests/ChangesTests.elm`), and tests written in frules apply it with `after` (5.6). |
| Preconditions | Built. `refused (reason)` is a change that applies nothing and says why; `combine` with a refusal is refused. Buttons, wizard steps, pushes and `takeDamage` show the reason. |
| One shape everywhere | Built. Wizard `result` and roll `PushSets` take a `changes` value; their old shapes keep working. Wizard `set` can still store lists and records, which `changes` can't yet. |

What remains, in the brief's ten points:

1. **Problem.** Wizards and pushes describe the same thing as buttons in two other shapes, and a change can't say why it doesn't apply.
2. **Today.** Buttons only.
3. **Missing.** A reason for not applying; one shape for all three; checks (4.2) enforced when a change is applied.
4. **Syntax.**
   ```
   longRest (char) =
       if char.Combat.InCombat then refused ("You can't rest in combat")
       else combine (recoverHitpoints (char), recoverMana (char))

   step { title = "Hit points"  result = startingHitpoints (characterTable) }
   Push = …  PushSets = stressUp (character)
   ```
5. **Semantics.**
   - `refused (reason)` is a change that applies nothing and carries its reason, which the button shows on hover as it does for other changes that can't be used. `combine` with a refusal is refused. That is the `requires` of the brief, written as an ordinary value, so `changes` and `transformation` stay one concept.
   - A wizard step's `result` and a roll's `PushSets` accept a `changes` value. Their current shapes keep working, converted to `{ Field  Value }` records with a `root.` path, so all three are applied by the same code.
   - Applying a change checks the record's `checks` (4.2) on the sheet as it would be afterwards, and refuses with the check's message if one fails. Built for buttons and `takeDamage`.
6. **Fit.** It finishes "values, not effects" without adding a concept.
7. **Complexity.** Medium. `refused` is a built-in; wizards and pushes move to `Changes.elm`.
8. **Compatibility.** Full: the old shapes are converted. `updates { … }` itself is already gone from the corpus.
9. **Depends on.** Checks (4.2), for enforcement. Tests (5.6) build on it.
10. **Use case.** A Blades in the Dark push that adds stress, a wizard step that sets starting hit points, and a rest button can all use one `stressUp`, `startingHitpoints` or `recover` function.

### 5.2 Policies — **Not recommended as a construct.**

A "policy" is a predicate plus an outcome. That is a function returning a record: `deathAtZero (char) = if char.HP <= 0 then { Outcome = "Dead" } else nothing`. Choosing between policies per campaign is what `campaignRules` already does. Variants across systems are what extensions and merging do. A `policy` keyword would be a second way to write a function.

### 5.3 Traits and interfaces — **Not recommended now.**

Structural typing already gives it: any record with `HP` and `MaxHP` works with `heal`. The useful part of a trait is the *documentation* and the *check* that a record has the fields. Both come from a template used as a shape (4.1), plus the checker. Declaring `implements` would add nominal typing to a language that has none.

### 5.4 Dependency graphs — **Tooling, not syntax. Built, except drawing.**

The expression tree already holds every dependency, and `Memo.callGraph` already computes function calls. What's missing is a pass that works out, for every field, the fields it reads, so that tools can:
- report cycles between fields (today only direct self-reference is refused);
- list unused definitions;
- answer "what depends on Dex?";
- draw the graph for authors.

This needs no new syntax. It becomes more precise with `let` (local names stay local) and with source positions.

**Status: built** (December 2026), in `Web/GameSystemParser/src/Dependencies.elm`. For every field and top-level definition it works out what the formulas name, resolving names the way evaluation does (own record, enclosing tables, top level), with `let` bindings, lambda parameters and record fields kept local. A function given the sheet or part of it (`heal (characterTable)`) is followed: each function is summarised once as the paths it reads from each parameter, worked out to a fixed point over the call graph, so the fields it reads count for the caller. From that:
- `cycles` finds circles among fields' `value`s (and top-level constants) with Kosaraju's algorithm; other options, such as `visible`, and recursive functions are left out because they don't loop when evaluated;
- `unused` lists top-level definitions not reachable from the system block or a test, where reaching a ruleset reaches all its fields;
- `dependents` answers "what depends on Dex?" transitively, including what reads Dex's own fields.

The REPL has `:reads`, `:dependents`, `:cycles` and `:unused`. Drawing the graph is left for later: the data is there, but it needs a page.

### 5.5 Feature-based composition — **Supported. `replace` built.**

Extensions (registered in `rules.json`), same-name merging, `campaignRules` and `removedLibraries` already give optional mechanics, house rules and editions. The gap is **override**: merging only adds, so an extension can't replace a function or remove a list item. Proposal: `replace name = …` at top level, which replaces instead of merging, and is reported by the checker if nothing was there to replace. The `include … optional { … }` syntax from the brief isn't needed: optional parts are extensions, chosen per campaign.

**Status: built** (December 2026). `replace name = …` at the top level throws away every earlier definition of the name, and a `replace` with nothing before it is a parse error naming it, so it needs no checker. The rules corpus test now reads each extension after its base system, as the app does.

### 5.6 Tests in frules — **Built: `given`, `holds` and `after`.**

1. **Problem.** System tests are written in Elm (`Web/tests/SystemWizards/*.elm`), which rule authors don't write.
2. **Proposal.**
   ```
   'Long rest restores hitpoints' = test {
       given = { Hitpoints = { Current = 5 }  Combat = { InCombat = false } }
       holds = (after (longRest (characterTable))).Hitpoints.Current == 20
   }
   ```
   A test is a named record: an entity's stored values (`given`), and a condition (`holds`). `after (change)` evaluates the sheet with the change applied. Tests run in the existing test runner over the corpus (`RulesCorpusTests`), and in the REPL.
3. **Property tests.** `forAll` over generated entities is attractive, but generating valid sheets for 234 systems is hard. Defer it until example tests are used.
4. **Depends on.** Changes (5.1), and checks (4.2), whose `holds` field tests reuse.

**Status: built** (December 2026), in `Web/GameSystemParser/src/RuleTests.elm`. A top-level `'Name' = test { … }` takes:
- `given`: a record of stored values, written as button targets are (`{ Damage = { Hurt = { realvalue = 1 } } }` for a slot), set on a fresh sheet. A field the sheet doesn't have breaks the test rather than being ignored.
- `holds`: the condition. It reads the given sheet by its ruleset's name, as fields do.
- `after (change)`: the whole sheet worked out again with the change applied to the given values, computed fields included. Several `after`s in one `holds` each start from the given values, so two changes can be compared; `combine` chains them.
- `sheet = "creatures"`: another entity type than `characters`.

A test passes, fails (`holds` is false) or is broken (a value can't be worked out, a change targets a missing field, `holds` isn't true or false), and a broken test says why. `RulesCorpusTests` runs every system's tests, extensions after their base, so a failing frules test fails the app's test suite; the REPL runs them with `:tests`. Fudge has the first three. `after` is a form the test runner replaces before evaluating, not a built-in, so it can't be used in a sheet.

Left out until checks (4.2) are merged: a test that a change is refused because a check fails. Property tests (`forAll`) remain deferred.

### 5.7 Explainable expressions — **Already supported; improve, don't redesign.**

"Why is this number?" (`Interpreter/Explain.elm`) derives explanations from the expression tree: sums split into labelled terms, terms can be followed into their own formulas, and function arguments are traced back to their source. Provenance doesn't need storing; the tree is enough. Improvements come from the other features: `let` names label terms (already done), and source positions can link to the rule.

**Status:** describing terms with `///` doc comments is dropped: the user doesn't want doc comments. Source positions now exist, so linking a term to its rule is possible, but not built.

### 5.8 Simulation — **Experimental. Keep it out of the core. Design only.**

The roll prompt already estimates odds by evaluating a roll's lambda over many throws (`Web/src/Data/Odds.elm`, which can sample). Combat simulation needs changes (5.1), record update (3.7) and tests (5.6), and then can be a *tool* over the language: run `changes` repeatedly on copies of entities and collect results. It needs no new syntax.

**Design note** (December 2026; not built). Changes and tests now exist, so the pieces a simulator needs are in place:

- **State is entity data.** A simulated entity is an `EntityData` copy: the sheet's stored values. Nothing in a campaign changes. A round is a list of steps, each a function the rules already have, such as `attack (characterTable, target)` returning a roll, or `takeDamage` and `heal (characterTable)` returning changes.
- **A step applies changes the way a test's `after` does.** `RuleTests` already evaluates a change against one entity, turns it into updates with `Changes.toUpdates` and applies them with `Character.setValues`. A simulator runs that in a loop: evaluate the step on the current copy, apply its changes, and continue from the new copy. Changes that name another entity (the target of an attack) need a second `root`, such as `target.`; that is the one language addition simulation would ask for, and it can wait until a system needs it.
- **Dice come from one seeded source.** Rolls inside a step are `Dices` values. Instead of the roll window, the simulator throws them with `Data.Dice.rollAll` under a `Random.Seed`, as `Odds` does when it samples, and feeds the throws to the roll's lambda. One seed per run makes runs repeatable, and the seed is shown so a surprising run can be replayed.
- **Many runs, then a tally.** Like `Odds.stepBy`, the simulator runs a few hundred fights at a time between frames so the page stays responsive, and tallies a result the author picks (`holds`-style expressions over the final copies: who is still standing, rounds taken, damage dealt) into the same `Odds` shape the roll prompt draws as bars. A stop condition (`until = …`) and a round limit end each run.
- **It is a tool, not syntax.** The question would be written in frules as a record in the REPL or a tool page: `simulate { sides = [characterTable, creatureTable]  round = …  until = …  measure = … }`, with no new keyword in rule files. Nothing evaluates it on a sheet, so it can't slow sheets down.
- **Where it would live.** The loop is pure Elm next to `RuleTests.elm` in `GameSystemParser/src`, with sampling and the seed in `Web/src` beside `Data.Odds`, since `Random` and the job stepping are already there. A first version only needs one side against one fixed target.

The risk is cost: a DnD sheet is deep, and a fight evaluates it many times per round. `after` works out the whole sheet; a simulator should read only the fields a step needs, which the dependency analysis (5.4) can tell it in advance.

---

## 6. Unified language model

Five concepts, each built on the ones before it:

| Concept | What it covers |
|---|---|
| **Expressions** | arithmetic, comparison, `if`, `switch`, `let`, interpolation, absence (`nothing`, `orElse`, `case nothing`) |
| **Functions** | named functions, lambdas, named and default arguments, predicates, modules (functions in records) |
| **Records** | tables, rulesets, results, modules, field types (templates), enums (`keys`), constraints (`minvalue`…), checks, record update (`with`), tests |
| **Lists** | lists, dice pools, groups, the list built-ins |
| **Changes** | buttons (built), wizard results, pushes, refusals with a reason (`refused`), tests (`after`) |

How the brief's concepts map onto them:

- **Types** are record shapes and field templates. **Enums** are templates with `keys`. **Constraints** are template options. **Invariants** are `checks` on a record. So invariants work with user-defined types and records automatically.
- **Structured results** are records. **Transformations** are change values, and work on any record because paths are just field names.
- **Modules** are records of functions, types and checks, so they can expose all three.
- **Generic functions** are what dynamic, structural records give for free.
- **Optional values** are a state of any value, not a wrapper type.

There is one way to do each thing:
- name a value: `let`
- name a shape: a template
- state a rule about a shape: `check`
- change state: `changes`

---

## 7. Syntax proposals

A system written with everything in Horizons 1 and 2 still reads as frules:

```
wounds = integer { minvalue = 0  maxvalue = 3  editable = live }

damageType = string { keys = ["Physical", "Fire", "Cold"] }

Combat = {
    attack (bonus, natural, target = 0) =
        let
            total = natural + bonus
            hit = target == 0 or total >= target
        in
        { Text = "{total} vs {target}"  Value = total  Outcome = if hit then "Hit" else "Miss" }

    resisted (kind, resistances) = any ((r)->r == kind, resistances)
}

heal (char, amount) = changes { (root.Health.Wounds) = max (0, char.Health.Wounds - amount) }

characterTable = ruleset {
    Health = table {
        Wounds = wounds { default = 0 }
        Max = integer { value = 3 }
        checks = [ check { holds = Wounds <= Max  message = "Too many wounds" } ]
        'Rest' = button { onClick = heal (characterTable, 1) }
    }
}

'Resting heals a wound' = test {
    given = { Health = { Wounds = 2 } }
    holds = (after (heal (characterTable, 1))).Health.Wounds == 1
}
```

Conventions kept: whitespace between fields, `name { … }` for records and templates, `f (x)` calls, `if/then/else`, `switch/case`, quoted names with spaces, and lower-case names for functions and templates.

---

## 8. Dependency analysis

```
let (done) ──────────────────────┐
comments (//) ───────────────────┤
list built-ins                   │
interpolation                    │
source positions ─┬─ good errors / load-time checker
                  ├─ named & default arguments
                  └─ enums (exhaustiveness) ── switch extensions
record update ─────────────┐
qualified calls (modules)  │
constraints ── checks ─────┼── changes ── tests ── simulation
                           │      │
                           └──────┴── dependency tooling, explain improvements
```

- **Source positions** are the most important prerequisite: errors, named arguments and the checker all need them.
- **Changes** exist for buttons. Finishing them (refusals, wizards, pushes) is the key Horizon 2 step: enforcing checks, tests and simulation all build on them.
- `let`, `//` comments, the list built-ins and interpolation have no dependencies and can ship one at a time.

---

## 9. Prioritised roadmap

### Horizon 1: usability (small, independent, low risk)

| Order | Feature | Benefit | Complexity |
|---|---|---|---|
| 1 | `let … in` | Names, less repetition, better explanations | Low (**done**) |
| 2 | `//` comments (**done**; `///` docs not wanted) | Rules can explain themselves | Low |
| 3 | `find`, `any`, `all`, `sortBy`, `groupBy`, `join`, `orElse`, `has` | Shorter list and absence code | Low (**done**) |
| 4 | String interpolation | Removes the `toString` chains | Low (**done**) |
| 5 | Source positions and a source map for `#include` | Prerequisite for 6 and 7 | Medium (**done**) |
| 6 | Load-time checker (unknown names, argument counts, unknown fields) | Silent bugs become visible | Medium (**done**) |
| 7 | Named and default arguments | Readable calls; no silent arity bugs | Medium (**done**) |

### Horizon 2: expressive power

| Order | Feature | Depends on | Complexity |
|---|---|---|---|
| 1 | `switch` with several values per case and `case nothing` (**done**) | — | Low |
| 2 | Enums via templates, checked by the checker (**done**) | H1.6 | Medium |
| 3 | Record update `with` (**done**) | — | Low to medium |
| 4 | Calls through records (modules) (**done**) | — | Low |
| 5 | `clamp`/`fits` and value-level constraints (**done**) | Templates | Medium |
| 6 | Finish `changes`: `refused (reason)`, and wizard `result` and `PushSets` taking change values (buttons are done) (**done**) | — | Medium |
| 7 | `checks` on records, enforced when changes are applied (**done**) | Changes | Medium |

### Horizon 3: advanced capabilities

| Order | Feature | Depends on | Complexity |
|---|---|---|---|
| 1 | Tests in frules (**done**: `given`, `holds`, `after`; checks wait for H2) | Changes, checks | Medium |
| 2 | Dependency tooling (cycles, unused, "what depends on") (**done**, in the REPL) | — | Medium |
| 3 | Explanation improvements: links to source (doc comments not wanted) | Positions | Low |
| 4 | `replace` for overriding in extensions (**done**) | — | Low |
| 5 | Simulation as a tool (design note in 5.8) | Changes, tests | High; experimental |

Not recommended: a separate `type` keyword, decimals, generics, traits with `implements`, `policy`, `match` with `=>`, `Option`/`Result` wrapper types, and `include … optional` syntax. Each would be a second way to do something the five concepts already do.

---

## 10. Recommended next implementation: `let`

**Status: implemented** (December 2026). This section is the specification it was built against.

### Why first

- It has no dependencies and breaks nothing.
- It removes real repetition in the corpus right away.
- It is the foundation for `switch` bodies, functions that build `changes`, and tests, which all need local names.
- Its names make explanations easier to read.

### Exact scope

- **Syntax:** `let <assignments> in <expression>`. The assignments use the same syntax as a table's fields, may be functions with parameters, and may go on one line or several. At least one binding is required.
- **Scope:** the bindings form a new scope, like a table. They are lazy, may refer to each other in any order, and hide outer names of the same name, including a function's parameters.
- **Refused at load time:** a binding that refers to itself (`a.x refers to its own name`), and a binding named after a built-in function.
- **Keywords:** `let` and `in` are keywords only where an expression starts or a `let`'s bindings end. Names such as `letter` and `index` are unaffected.
- **Everywhere an expression is allowed:** function bodies, field `value`, `default`, lambdas, roll lambdas, `if` branches, list items and wizard steps.
- **Every pass handles it:** evaluation, self-reference and built-in-name checks, field templates (a binding hides a template parameter of the same name), the optimizer's constant folding, the memoisation call graph, and explanations (bindings become labelled terms that can be followed into their own formulas).

### Acceptance criteria (all met)

- The brief's example evaluates correctly. So do bindings on their own lines, bindings used before they are written, nested `let`s, local functions, and `let` inside lambdas, `if` branches and tables (reading a sibling field), both with and without the optimizer.
- `let x = x + 1 in x` and `let max = 1 in max` are refused with a message naming the problem. `let in 1` and a `let` without `in` don't parse.
- A field template whose parameter is used in a binding gets it filled in, and one whose parameter is hidden by a binding doesn't.
- "Why is this number?" shows a `let` body's terms by binding name, and a binding can be followed into its own formula.
- All 293 corpus files parse and evaluate as before: the full suite of 7,146 tests passes, and elm-review finds nothing.

### Next after `let`

`//` comments, also independent and low-risk, have since been built too. Next are the list built-ins (`find`, `any`, `all`, `sortBy`, `groupBy`, `join`, `orElse`, `has`).
