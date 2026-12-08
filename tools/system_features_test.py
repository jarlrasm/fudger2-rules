import json
import tempfile
import unittest
from pathlib import Path

from system_features import all_features, features, without_comments

SYSTEMS = Path(__file__).resolve().parent.parent / "systems"


def written(root, files):
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return root


class Features(unittest.TestCase):
    def test_comments_are_dropped_outside_strings(self):
        self.assertEqual(without_comments('url = "https://x" // takeDamage = 1'), 'url = "https://x" ')

    def test_declarations_in_included_files_count(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "game/game.frules": '#include "/systems/game/combat.frules"\nGame = system { characters = c }\n',
                "game/combat.frules": 'c = ruleset { rulesetConfiguration = { takeDamage = changes { } } }\nmake = wizard { creation = true }\n',
            })
            self.assertEqual(features(root, "/systems/game/game.frules"), ["automaticAttacks", "characterWizard"])

    def test_commented_and_empty_declarations_do_not_count(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "game/game.frules": '// takeDamage = changes { }\nBlast = integer { area = ""  action = "" }\n',
            })
            self.assertEqual(features(root, "/systems/game/game.frules"), [])

    def test_libraries_give_decks_names_items_and_pdfs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "game/game.frules": 'Game = system { libraries = ["/systems/game/items.json", "/systems/cards/deck.json", "/systems/names/names.json"] }\n',
                "game/items.json": {"entities": [{"type": "Weapons"}], "documents": [{"url": "/systems/game/Rules.PDF"}]},
                "cards/deck.json": {"entities": [{"type": "Decks"}]},
                "names/names.json": {"entities": [{"type": "Names"}]},
            })
            self.assertEqual(features(root, "/systems/game/game.frules"), ["builtInLibrary", "cardDecks", "nameGenerators", "pdfs"])

    def test_removed_libraries_do_not_count(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "game/game.frules": 'Game = system { libraries = ["/systems/cards/deck.json"]  removedLibraries = ["/systems/cards/deck.json"] }\n',
                "cards/deck.json": {"entities": [{"type": "Decks"}]},
            })
            self.assertEqual(features(root, "/systems/game/game.frules"), [])

    def test_a_movement_declaration_gives_a_movement_range(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "game/game.frules": 'c = ruleset { rulesetConfiguration = { movement = Combat.Speed } }\n',
                "other/other.frules": "c = ruleset { Movement = integer { default = 12 }  'movement' = integer { } }\n",
            })
            self.assertEqual(
                (features(root, "/systems/game/game.frules"), features(root, "/systems/other/other.frules")),
                (["movementRange"], []),
            )

    def test_initiative_deck_is_a_card_deck(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {"game/game.frules": 'Game = system { initiativeDeck = "Action deck" }\n'})
            self.assertEqual(features(root, "/systems/game/game.frules"), ["cardDecks"])


class Corpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = all_features(SYSTEMS)

    def test_every_system_and_extension_is_listed(self):
        catalogue = json.loads((SYSTEMS / "rules.json").read_text(encoding="utf-8"))
        self.assertTrue(all(entry["location"] in self.found for entry in catalogue["rules"]))

    def test_dnd(self):
        self.assertTrue({"characterWizard", "advancementWizard", "automaticAttacks", "saves", "areas", "movementRange", "pdfs", "builtInLibrary"} <= set(self.found["/systems/DND/DND.frules"]))

    def test_savage_worlds_deals_cards(self):
        self.assertIn("cardDecks", self.found["/systems/savage/savage.frules"])


if __name__ == "__main__":
    unittest.main()
