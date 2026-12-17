# frules internals

What the language reference (`systems/frules-reference.md`, `reference.md` in the frules skill) leaves out because the rules REPL shows it to rule authors: where the code is, how to test, and the tools in this repo.

## Source of truth

In the fudger2 app repo at `/home/jarl/Development/fudger2`: `Web/GameSystemParser/src/GameSystemParser.elm` (syntax), `Expressions.elm` and `Interpreter/Eval.elm` (evaluation), `Interpreter/Builtins.elm` (built-in functions), `SystemMapper.elm` (merging, and the passes run after parsing), and `Web/src/Sheet/{Entity,View,Editor}.elm` (what each type renders as). The newer language features have their own modules, listed under [Language features](#language-features). If the reference disagrees with the code, the code wins.

## Built-in functions

The reference's built-in function table is not in the file. The `<!-- builtins -->` marker in it is filled by the rules REPL from `documented` in `Web/GameSystemParser/src/Interpreter/Builtins.elm`, where each built-in has its arguments, topic and description. Read that list there. A new built-in gets its entry in `documented`, and then shows in the REPL without changes to the reference.

## Testing rolls that ask

In the app's `Web/tests/NewSystemsTests.elm`:

- A pool lambda (`ask` with a lambda in place of dice): `dieCountsAre location expression (Just n) [counts]`, next to an `askedShows`.
- Two numbers in one prompt: `asksSecond location expression label`, `dieCountsAre` for the first number, and `twiceAskedShows location expression baseline (Just first) (Just second) throws expected`.
- Two numbers that both change the dice: `twiceDieCountsAre location expression (Just first) (Just second) [counts]`.

Keep a version of an asked roll that takes the number as a parameter, so tests can call it.

## Reading numbers with a unit

`toInt` gives 0 for text such as `"30 ft"`. Read ranges and weights from text with `measureIn`, which gives a measure (`"90 feet"` is `90 ft`), or `numberIn` for the bare number. Units need the app from branch `claude/relaxed-montalcini-69d064` or later: measure literals, `measure` fields, system `units`, and the built-ins `measureIn`, `inUnit`, `amountIn`, `unitOf` and `measures`. The engine is `Web/GameSystemParser/src/Units.elm` and `Interpreter/Measures.elm`; test units in `Web/tests/UnitsTests.elm`.

## Features that need a newer app

These need the app from branch `claude/engine-ergonomics` or later, so rules that use them wait for that deploy: the built-ins `numberIn`, `withSign`, `pluralOf`, `firstOr`, `valueAt` and `visibleIf`; a roll pair whose dice list is an expression; field types used as templates without parameters, and descriptions built from template parameters; defaults on library items and on rows read from outside a list; computed fields of those rows; bools that read as false; the Roll button next to a live number; self-references as parse errors; and `blocked` rules that fail closed. Test the builtins in `Web/tests/EvaluationTests.elm`, item defaults in `LibraryDefaultsTests.elm` and list rows in `ListRowsTests.elm`.

## PDF references

`tools/pdf_references.py --pdf <file> --key <key> --name <name> --url /systems/... [--pages "Type=first-last"] <library>.json` adds a PDF to any built-in library and gives each item the page where its name stands on a line of its own; `--prefix Type` also accepts a line that starts with the name, and `--document-only` adds just the document. Run it again after regenerating the library. `tools/srd_references.py` does the same for the DnD SRD, whose layout needs more rules.

`tools/creature_tokens.py` gives the creatures in every built-in library a battle appearance (`token`) from the app's default token art, which it reads from `../fudger2/Web/Content/assets/default.json`, by matching names (goblin, dire wolf, hill giant, bandit captain, fire beetle ...), then roles and peoples (drow priestess, duergar), and when the name says nothing, by the creature's kind: a `Type`, `Traits` or `Keywords` stat of at most 60 characters, or the italic stat line that starts the description (*Large Aberration*). Only kinds that clearly fit get art; beasts, animals and humanoids do not. Art with colour variants (dragons, elementals, golems, gargoyles and imps, shadows) takes its colour from a word in the name or kind, with aliases such as mud for earth and robot for iron. It keeps tokens set by hand and drops its own when a name no longer matches; `--list` prints each creature's art without writing. Run it again after regenerating a library, and test it with `cd tools && python3 -m unittest creature_tokens_test`.

## What each system supports

The Systems page in the app shows badges for what each system supports (wizards, attack resolution, saves, areas, card decks, rest buttons, libraries, PDFs ...) and filters by them. They come from `systems/features.json`, which the `Dockerfile` writes with `tools/system_features.py` from each system's declarations, its includes and its libraries. It is never kept by hand or committed. When a new kind of declaration deserves a badge, add it to the script and to `known` in the app's `Web/src/Data/SystemFeatures.elm`, and test it with `cd tools && python3 -m unittest system_features_test`.

## Sheet image

`sheetImage` in `rules.json` is set by the app's `Web/sheet-image.py` from `sheet-sample.json` (see the Sheet image section in the frules skill).

## Tests over the rules

- The app's test suite generates names for every variant and script of every file in `systems/names/` and fails on empty names or leftover `{`.
- For main systems a test fails when `nameSettings` in the system block and in its `rules.json` entry differ.
- `Web/unused-rules/unused-rules.sh` in the app repo runs `:unused` over every system and extension and lists, by file, what is unused in every system that loads the file. It is a report, not a test: nothing fails on what it finds.
- `Web/tests/ReplReferenceTests.elm` checks that `systems/frules-reference.md` renders and still has the `<!-- builtins -->` marker.

## Wizard rolls

`rolls` in a wizard step is read by `stepRolls` in the app's `Web/GameSystemParser/src/Wizard.elm`; the dice text is parsed by `WizardDice.elm`. The dialog keeps each step's roll in the wizard form (`rolled`, keyed by step index) with the draft from before the first roll. Test them like `Web/tests/WizardRollsTests.elm` (given faces, no randomness: `Wizard.applyRolls specs [[3, 4, 5], ...]`) and the dialog in `WizardPageTests.elm` (send `WizardRolled stepIndex faces`). Rolls are not posted to the dice log. They need the app from branch `claude/w2-engine` or later.

## Changes

`changes { }`, `combine` and buttons that take changes need the app from branch `claude/changes` or later, and that app no longer runs `updates { }`, so the app and the rules that use `changes` ship together. The engine side is `Interpreter/Eval.elm` (`evaluateChanges`, and `combine`, which is worked out there so a failing part fails the whole), and `GameSystemParser/src/Changes.elm`, which checks and applies them for the button in `Web/src/Sheet/Editor.elm`. Test changes as values in `Web/tests/ChangesTests.elm`, clicks in `RestButtonsTests.elm`, and every button of the corpus in `ButtonsCorpusTests.elm`.

A button with `wizard = <top-level wizard>` instead of `onClick` opens that wizard. `Wizard.forButton` in `Web/GameSystemParser/src/Wizard.elm` finds the wizard the button names and checks its `available` in the button's own context; `Web/src/Sheet/Editor.elm` sends `OpenWizard name` (a `GameSystemMsg`), which `GameSystem.gamesystemContext` turns into `StartWizardOn` for the entity. Wizards with `fromButton = true` are left out of the bar above the sheet by `Wizard.barWizards`. Rules that use it need the app from branch `claude/dark-conspiracy-heal-button-810fae` or later. Test the button in `Web/tests/WizardButtonTests.elm`, the click on a corpus system with `opens` in `RestButtonsTests.elm`, and the wizard's steps like `Web/tests/SystemWizards/DarkConspiracy.elm`.

## Language features

The newer language features, where they live in the app repo's `Web/GameSystemParser/src`, and the test file for each in `Web/tests`. All of them need the app from master as of 5 December 2026 (`ca28180f`) or later.

| Feature | Code | Tests |
|---|---|---|
| `let … in` | `LetExpression` in `CharacterState.elm`, parsed by `letParserIn`, evaluated by `enterLet` in `Interpreter/Eval.elm` | `LetTests.elm` |
| `//` comments | `blank` (comment-aware whitespace, used everywhere in place of `spaces`) and `restOfLineComment` in `GameSystemParser.elm`; `#include` is found only at the start of a line by `includeLine` in `Precompiler.elm` | `CommentTests.elm`, `PrecompilerTests.elm` |
| `find`, `any`, `all`, `sortBy`, `groupBy`, `join`, `orElse`, `has`, `nothing` | `Interpreter/Builtins.elm`; `nothing` is a built-in reference in `Interpreter/Eval.elm` | `ListBuiltinsTests.elm` |
| Text with `{braces}` | `interpolatedString` in `GameSystemParser.elm`, which turns it into `+` and `toString` at parse time, so nothing later sees it | `InterpolationTests.elm` |
| Default and named arguments | `NamedArguments.elm`: a call's named arguments are encoded as `#named`, and a left-out argument as `#absent`; `resolve` binds them | `NamedArgumentsTests.elm` |
| Positions and file and line in errors | `position` on every `Assignment` (`nowhere` for assignments built in code), `SourceMap.elm` (maps a line of the spliced text back to its included file), `ParseError.elm` | `ParserTests.elm`, `PrecompilerTests.elm` |
| Load-time warnings | `Checker.elm` (`check`, `describe`), shown by the REPL (`Web/src/Repl.elm`) and the system editor (`Web/src/Page/Systems/Update.elm`); MCP's `set_campaign_rules` does not show them | `CheckerTests.elm`, and `RulesCorpusTests.elm`, which expects no warnings anywhere in the corpus |
| Multi-value `switch`, `case nothing` | `switchParserIn` and `switchToIf` in `GameSystemParser.elm` | `EvaluationTests.elm`, `ParserTests.elm` |
| Record `with` | parsed as a call to `recordUpdateName` (`#with`) in `CharacterState.elm`, evaluated in `Interpreter/Eval.elm` | `RecordUpdateTests.elm` |
| Calls through a record | parsed as a call to `fieldCallName` (`#call`), evaluated in `Interpreter/Eval.elm` | `ModuleCallTests.elm` |
| `refused`, wizard `result` and `PushSets` taking changes | `refused` in `Interpreter/Builtins.elm`; `Changes.elm` (`refusal`, `rooted`); `Wizard.elm`; `Web/src/Data/RollEvaluation.elm` | `ChangesTests.elm`, `PushChangesTests.elm`, `WizardTests.elm` |
| `clamp`, `fits` | `Interpreter/Builtins.elm` and `Interpreter/Eval.elm` (reading a type's `minvalue`, `maxvalue` and `keys`) | `ClampTests.elm` |
| `checks` | `Checks.elm` (`broken` for changes, used by `Changes.elm`; `failingFor` for the sheet), shown to the gamemaster by `Web/src/Elements/Components/SheetChecks.elm` | `ChecksTests.elm` |
| Warnings for texts that aren't a field's keys | `Checker.elm` | `CheckerTests.elm` |
| `replace` | `GameSystemParser.elm` and the merge in `SystemMapper.elm` | `ReplaceTests.elm` |
| `:reads`, `:dependents`, `:cycles`, `:unused` | `Dependencies.elm` (`analyse` and the queries), `Unused.elm` (what `:unused` lists), REPL commands in `Web/src/Repl/Commands.elm` | `DependenciesTests.elm`, `UnusedTests.elm` |
| Tests written in frules | `RuleTests.elm` (`run`, `summary`), the REPL's `:tests` in `Web/src/Repl/Commands.elm`, and every system's tests run by `RulesCorpusTests.elm` | `RuleTestsTests.elm` |

### Changing the language

- **A new kind of expression** needs a case in every pass that walks expressions: `SelfReferences`, `ReservedNames`, `FieldTemplates` (`substitute`, and it must not fill in names the new construct binds), `Optimizer` (`foldableCalls`, `isPure`, `foldCalls`), `Interpreter/Memo` (`callSites`), `Interpreter/Explain`, `Checker`, `Dependencies`, `NamedArguments` and `RuleTests`. Most of them have a catch-all, so the compiler won't point them out. Grep for `LetExpression` to see every place. Where possible, parse the new syntax into an existing form instead, as `{braces}`, `with` and calls through records do, and none of these passes needs to change.
- **A name the app binds at run time**, such as `amount`, `outcome` or `degree` in combat declarations, or `asked` in rolls, must be added to `builtinReferences` in `Checker.elm`. Otherwise every system that uses it gets an unknown-name warning, and `RulesCorpusTests` fails.
- **An `Assignment` built in code** needs `position = nowhere`.
- **The checker must stay quiet on the corpus.** `RulesCorpusTests` fails on any warning in any system, so check a new warning against the whole corpus before committing it.
- **Docs:** the frules reference (`systems/frules-reference.md`) and the MCP server's copy for campaign rules (`Mcp/skills/campaign-rules/reference.md` in the app repo) both describe the language. Update both, leaving out of the MCP copy what campaign rules can't use: `#include`, the REPL commands and tests.

