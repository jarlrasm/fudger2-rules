# Eclipse Phase Second Edition library: licence

`eclipsephase.json` and `models.frules` hold game data from **Eclipse Phase Second Edition** by Posthuman Studios, LLC (https://eclipsephase.com).

## Licence

Eclipse Phase Second Edition is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International licence (CC BY-NC-SA 4.0): https://creativecommons.org/licenses/by-nc-sa/4.0/

Posthuman Studios' licence page (https://eclipsephase.com/cclicense, read 2026-11-27) says that, unless noted otherwise, its Eclipse Phase releases may be copied, shared and remixed on three conditions:

- you do so only for noncommercial purposes;
- you attribute Posthuman Studios (credit Posthuman Studios, LLC and link to https://eclipsephase.com);
- you license any derivatives under the same licence.

The Second Edition Quick-Start Rules (version 2.4, November 2023) carry the same licence statement in their credits.

**The data in this folder therefore carries CC BY-NC-SA 4.0.** It may be used only for noncommercial purposes, must keep this attribution, and anything made from it must be shared under the same licence. If Fudger is ever offered commercially, this library must be left out of that offering or cleared with Posthuman Studios first. The rest of Fudger's Eclipse Phase sheet (the .frules code, stylesheet, icons and guide) is our own work and ships no book text beyond this library.

## Source

The data was not typed from the book here. It comes from **EP2-Data** by Arokha and contributors, https://github.com/Arokha/EP2-Data, commit 232070fc0e078bd2486813c4860ec4ed6e3f9d94 (2022-09-21), a JSON transcription of the Eclipse Phase Second Edition core book released under CC BY-NC-SA 4.0 "as this is the license of the EP2E book".

## Changes

`tools/eclipsephase_import.py` converts it:

- HTML descriptions become plain text, and the book's page arrows (for example "▶230") are removed;
- morphs, traits, psi sleights, melee and ranged weapons, armor and armor mods, ware, gear (everyday tech, comms, mission gear, nanotech, security, software, swarms, services, drugs, ammunition and weapon mods) and creatures become Fudger library items, with the numbers in sheet fields;
- backgrounds, careers, interests, factions, aptitude templates and gear packs become Packages for the creation wizard, with their skill packages as rows and gear pack names matched to the library's items;
- creatures' skill lists are split into rows, and attacks are read from their notes ("Bite DV 1d6");
- morph, bot and vehicle stats are also written as the lists the sheets' Model dropdowns read (`models.frules`). A morph's frame armor is read from its notes ("Light Frame (Armor 6/4)").

No art, logos or layout from the books are included. Eclipse Phase is a trademark of Posthuman Studios, LLC; this is not an official Posthuman Studios product.

Rebuild with

    python3 -I tools/eclipsephase_import.py <EP2-Data folder> systems/eclipsephase

## Attribution

Eclipse Phase Second Edition © Posthuman Studios, LLC, https://eclipsephase.com, licensed CC BY-NC-SA 4.0. Data transcribed by Arokha and the EP2-Data contributors, https://github.com/Arokha/EP2-Data, CC BY-NC-SA 4.0. Converted for Fudger; shared under CC BY-NC-SA 4.0.
