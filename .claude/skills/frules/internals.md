# frules internals

What [reference.md](reference.md) leaves out because the rules REPL shows it to rule authors: where the code is, how to test, and the tools in this repo.

## Source of truth

In the fudger2 app repo at `/home/jarl/Development/fudger2`: `Web/GameSystemParser/src/GameSystemParser.elm` (syntax), `Expressions.elm` and `Interpreter/Eval.elm` (evaluation), `Interpreter/Builtins.elm` (built-in functions), `SystemMapper.elm` (merging), and `Web/src/Sheet/{Entity,View,Editor}.elm` (what each type renders as). If the reference disagrees with the code, the code wins.

## Built-in functions

The reference's built-in function table is not in the file. The `<!-- builtins -->` marker in it is filled by the rules REPL from `documented` in `Web/GameSystemParser/src/Interpreter/Builtins.elm`, where each built-in has its arguments, topic and description. Read that list there. A new built-in gets its entry in `documented`, and then shows in the REPL without changes to the reference.

## Testing rolls that ask

In the app's `Web/tests/NewSystemsTests.elm`:

- A pool lambda (`ask` with a lambda in place of dice): `dieCountsAre location expression (Just n) [counts]`, next to an `askedShows`.
- Two numbers in one prompt: `asksSecond location expression label`, `dieCountsAre` for the first number, and `twiceAskedShows location expression baseline (Just first) (Just second) throws expected`.
- Two numbers that both change the dice: `twiceDieCountsAre location expression (Just first) (Just second) [counts]`.

Keep a version of an asked roll that takes the number as a parameter, so tests can call it.

## Reading numbers with a unit

`toInt` gives 0 for text such as `"30 ft"`. Read ranges through `numberIn` (see the `toInt` gotcha in SKILL.md).

## Features that need a newer app

These need the app from branch `claude/engine-ergonomics` or later, so rules that use them wait for that deploy: the built-ins `numberIn`, `withSign`, `pluralOf`, `firstOr`, `valueAt` and `visibleIf`; a roll pair whose dice list is an expression; field types used as templates without parameters, and descriptions built from template parameters; defaults on library items and on rows read from outside a list; computed fields of those rows; bools that read as false; the Roll button next to a live number; self-references as parse errors; and `blocked` rules that fail closed. Test the builtins in `Web/tests/EvaluationTests.elm`, item defaults in `LibraryDefaultsTests.elm` and list rows in `ListRowsTests.elm`.

## PDF references

`tools/pdf_references.py --pdf <file> --key <key> --name <name> --url /systems/... [--pages "Type=first-last"] <library>.json` adds a PDF to any built-in library and gives each item the page where its name stands on a line of its own; `--prefix Type` also accepts a line that starts with the name, and `--document-only` adds just the document. Run it again after regenerating the library. `tools/srd_references.py` does the same for the DnD SRD, whose layout needs more rules.

## Sheet image

`sheetImage` in `rules.json` is set by the app's `Web/sheet-image.py` from `sheet-sample.json` (see the Sheet image section in SKILL.md).

## Tests over the rules

- The app's test suite generates names for every variant and script of every file in `systems/names/` and fails on empty names or leftover `{`.
- For main systems a test fails when `nameSettings` in the system block and in its `rules.json` entry differ.
- `Web/tests/ReplReferenceTests.elm` checks that `systems/frules-reference.md` renders and still has the `<!-- builtins -->` marker.

## Wizard rolls

`rolls` in a wizard step is read by `stepRolls` in the app's `Web/GameSystemParser/src/Wizard.elm`; the dice text is parsed by `WizardDice.elm`. The dialog keeps each step's roll in the wizard form (`rolled`, keyed by step index) with the draft from before the first roll. Test them like `Web/tests/WizardRollsTests.elm` (given faces, no randomness: `Wizard.applyRolls specs [[3, 4, 5], ...]`) and the dialog in `WizardPageTests.elm` (send `WizardRolled stepIndex faces`). Rolls are not posted to the dice log. They need the app from branch `claude/w2-engine` or later.

## Changes

`changes { }`, `combine` and buttons that take changes need the app from branch `claude/changes` or later, and that app no longer runs `updates { }`, so the app and the rules that use `changes` ship together. The engine side is `Interpreter/Eval.elm` (`evaluateChanges`, and `combine`, which is worked out there so a failing part fails the whole), and `GameSystemParser/src/Changes.elm`, which checks and applies them for the button in `Web/src/Sheet/Editor.elm`. Test changes as values in `Web/tests/ChangesTests.elm`, clicks in `RestButtonsTests.elm`, and every button of the corpus in `ButtonsCorpusTests.elm`.
