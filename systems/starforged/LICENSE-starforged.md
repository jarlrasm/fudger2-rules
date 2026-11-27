# Ironsworn: Starforged content

`starforged.json` contains the moves, assets, sample foes and every oracle table (as random tables), and `oracles.frules` the oracle tables the sheet rolls, from the *Ironsworn: Starforged Rulebook* and *Ironsworn: Starforged Assets* by Shawn Tomkin, licensed under the Creative Commons Attribution 4.0 International licence (https://creativecommons.org/licenses/by/4.0/).

The data comes from the Datasworn project (https://github.com/rsek/datasworn, `datasworn/starforged/starforged.json` at commit 0e995ed485d7f6bf56e30342a4b91b8348282b4c, Datasworn data version 0.0.10). Its top-level `license` and every `_source.license` in that file name CC BY 4.0. It was converted with `tools/starforged_import.py`, changing format and structure only: links between moves and oracles became plain text, tables embedded in moves became lists, oracle tables that point at other tables became linked random tables, and the sheet's oracles became lists of 100 entries, one per roll.

Not an official Ironsworn product. Ironsworn and Starforged are by Shawn Tomkin (https://www.ironswornrpg.com).
