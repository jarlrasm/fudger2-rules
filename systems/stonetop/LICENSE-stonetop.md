# Stonetop content

`stonetop.json` contains basic, special, follower, expedition and homefront moves, gear, beasts, steading improvements and the playbooks' max HP and damage dice from *Stonetop* by Jeremy Strandberg, published by Lampblack & Brimstone (https://spoutinglore.blogspot.com/p/stonetop.html). The source is the free Stonetop preview playkit linked from that page: "Play Reference - Moves & Gear" and "Playbook - Steading" (checked 2026-12-19).

The publisher's free preview "Running Stonetop" (also linked from that page) says on its credits page that the text "is released under a Creative Commons Attribution-ShareAlike 4.0 license". The playkit sheets themselves carry no licence line; the CC BY-SA 4.0 licence for Stonetop's text is also stated by the fan projects that reuse it (Stonetop for Foundry VTT by PrinceWitherdick, Splatbook, narrative.sh). The art by Lucie Arnoux is not covered and none is included. Some moves come from *Dungeon World* by Sage LaTorra and Adam Koebel, licensed under Creative Commons Attribution 3.0 (https://creativecommons.org/licenses/by/3.0/).

The library was written with `tools/stonetop_import.py`: the texts were shortened and reworded, split into the sheet's fields (kind, stat, tags, armor, Value, uses; HP, damage and instinct for beasts; requirements and effects for improvements), and the playbooks got their own one-line summaries. Two common weapons (spear, dagger) and the shield were added with our own tags.

This library is an adaptation and is shared under the same licence, Creative Commons Attribution-ShareAlike 4.0 International (https://creativecommons.org/licenses/by-sa/4.0/).
