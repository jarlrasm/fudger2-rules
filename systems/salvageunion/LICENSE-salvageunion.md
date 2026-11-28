# Salvage Union library: source and licence

Salvage Union is copyrighted by Leyline Press. Salvage Union and the “Powered by Salvage” logo are used with permission of Leyline Press, under the Salvage Union Open Game Licence 1.0b.

This is not an official Leyline Press product. No Leyline Press or Salvage Union logos, and no art from the books, are included.

## Licence

The Salvage Union Open Game Licence 1.0b (https://leyline.press/pages/salvage-union-open-game-licence-1-0b, checked 2026-11-28) is a worldwide, royalty-free, non-exclusive licence for the rules, mechanics, lore and other game content of the Salvage Union Core Book, the Salvage Union 1.5 Quickstart and the published adventure modules (it names We Were Here First, False Flag and Rainmaker). Licensees must adapt the material, and copying text directly is not allowed, except in reference material or in Virtual Tabletop Content (Foundry VTT, Roll20, Owlbear, Alchemy and other virtual tabletops), where text from the Core Book, the 1.5 Quickstart and all published adventure modules may be copied. Art from the published books may not be used. Licensees must not use the Leyline Press or Salvage Union logos, or present their work as official. The licence asks for the two legal lines at the top of this file.

Fudger is a virtual tabletop, so this library is Virtual Tabletop Content and keeps the book text.

## Source

The data comes from the SU-SRD dataset by the salvageunion.io project, https://github.com/SalvageUnion-io/SU-SRD, files `packages/salvageunion-reference/data/*.json` at commit 5c77e350c5799d923655670b9a835dfc1c6b3ea1. The repository publishes that data under the Salvage Union Open Game Licence 1.0b (its README, "Licence and credits").

`tools/salvageunion_import.py` turns it into `salvageunion.json`. It keeps only items whose source is the Salvage Union Workshop Manual (the core book, version 2.0a) or the adventure modules We Were Here First!, False Flag and Rainmaker. Items from the Salvage Union Starter Set and its modules (Reclamation of the Wastes, The Hive, Thatcher's Mech Base, Relics of a Time Gone By) are left out, because the licence does not name the Starter Set.

Changes: the text blocks are joined into Markdown, link markup such as `[[Vulnerable]]` is removed, the chassis placeholder is replaced with the chassis name, and the stats are mapped onto the Fudger sheets (a part's first damaging action gives its Range, Damage and Traits). Each item ends with the book and page it comes from.

The sheet's roll results, hints and the play guide are written in our own words.
