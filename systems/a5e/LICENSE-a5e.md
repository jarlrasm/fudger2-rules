# A5e library: sources and licence

`a5e.json` is made by `tools/a5e_import.py` from the A5E System Reference Document (A5ESRD) by EN Publishing.

## Sources

- **Combat maneuvers** (165, all eleven traditions): chapter 10, Combat Maneuvers, of the Adventurer's Guide SRD, https://a5esrd.com/s/a5e_srd_10.pdf, read with `pdftotext -layout` (downloaded 2026-11-29).
- **Spells** (371), **feats** (59) and **backgrounds** (21): the Open5e conversion of the A5ESRD Adventurer's Guide, https://github.com/open5e/open5e-api at commit 7d21c969d9290259a04ab678addc6c758f4ffa03, `data/v2/en-publishing/a5e-ag`. Open5e lists the document's licence as Creative Commons Attribution 4.0 (and OGL 1.0a).
- **Weapons** (40) and **armor and shields** (22): typed from the weapon, armor and shield tables of chapter 5, Equipment, https://a5esrd.com/s/a5e_srd_5.pdf.
- **Heritages** (8) with their gifts and paragon gifts, **cultures** (35) and **destinies** (10): chapter 3, Origins, https://a5esrd.com/s/a5e_srd_3.pdf, read with `pdftotext -layout` (downloaded 2026-11-29).
- **Classes** (13): hit dice, saves, skills, proficiencies, spells and maneuvers by level and equipment sets typed from chapter 4, Adventuring Classes, https://a5esrd.com/s/a5e_srd_4_adventuring_classes.pdf (downloaded 2026-11-29). The class spell lists in that chapter set each spell's Classes field.

## Changes

Text was reformatted (quotes and dashes made plain, PDF columns and line breaks joined), each entry was given a short header line, maneuver and spell statistics were split into fields, weapon and armor entries were summarised from the SRD tables, and class entries were summarised from the class descriptions and tables. Connections and mementos tables were left out of the backgrounds.

## Licence

The A5ESRD page at https://a5esrd.com/a5esrd (read 2026-11-29) says the A5ESRD is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode, and asks for this attribution:

> This work includes material taken from the A5E System Reference Document (A5ESRD) by EN Publishing and available at A5ESRD.com, based on Level Up: Advanced 5th Edition, available at www.levelup5e.com. The A5ESRD is licensed under the Creative Commons Attribution 4.0 International License available at https://creativecommons.org/licenses/by/4.0/legalcode.

This library is not an official EN Publishing product. Level Up is a trademark of EN Publishing.
