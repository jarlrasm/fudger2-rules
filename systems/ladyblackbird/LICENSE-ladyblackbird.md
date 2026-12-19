# Lady Blackbird library and PDF: licence

`ladyblackbird.json` and `lady_blackbird.pdf` hold game material from **Lady Blackbird: Adventures in the Wild Blue Yonder** by John Harper (One Seven Design, http://www.onesevendesign.com/ladyblackbird/), version 03.14.10.

## Licence

The PDF's credits say: "This document is licensed under a Creative Commons Attribution Non-Commercial Share Alike 3.0 license. http://creativecommons.org/licenses/by-nc-sa/3.0/us/". The download page (read 2026-12-19) links the same licence.

The licence lets anyone copy, share and adapt the work on three conditions:

- **Attribution**: credit John Harper and link the licence;
- **NonCommercial**: only for noncommercial purposes;
- **ShareAlike**: anything made from it is shared under the same or a compatible licence.

**The library and the PDF in this folder therefore carry CC BY-NC-SA 3.0 US.** They may be used only for noncommercial purposes, must keep this attribution, and anything made from them must be shared under the same licence. If Fudger is ever offered commercially, this library and PDF must be left out of that offering or cleared with John Harper first. The sheet's rules (`ladyblackbird.frules`), stylesheet, icon and guide are our own work in our own words, built on the game's rules.

## Source

`lady_blackbird.pdf` is the free PDF from http://www.onesevendesign.com/ladyblackbird/lady_blackbird.pdf, unchanged (its art is John Harper's and covered by the document's licence).

## Changes

`tools/ladyblackbird_import.py` builds the library from the PDF's text:

- the traits of the five characters, split into the tags they have and the tags in brackets they can buy;
- the new traits, as traits with every tag still to buy (the book: a new trait starts with no tags);
- the keys of the five characters and the new keys, with their buyoffs in a field of their own; the two "Key of the Mission" entries are named after their characters;
- the secrets of the five characters and the new secrets, with "Once per session" and what they require in fields of their own;
- the six situations of "obstacles & difficulties" as creatures: each obstacle with its difficulty in a list (automatic is 0, "4-5" is 5), and the escalations as text, lightly reworded.

Text is otherwise quoted from the book.
