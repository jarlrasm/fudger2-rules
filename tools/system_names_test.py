import json
import tempfile
import unittest
from pathlib import Path

from system_names import all_names, identifier

SYSTEMS = Path(__file__).resolve().parent.parent / "systems"


def written(root, files):
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return root


class Names(unittest.TestCase):
    def test_the_system_block_in_an_included_file_names_the_system(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "game/game.frules": '#include "/systems/game/block.frules"\n',
                "game/block.frules": 'GameOne = system { characters = c }\n',
            })
            self.assertEqual(identifier(root, "/systems/game/game.frules"), "GameOne")

    def test_the_first_entry_with_an_identifier_gives_its_name(self):
        with tempfile.TemporaryDirectory() as folder:
            root = written(Path(folder), {
                "rules.json": {"rules": [
                    {"name": "Game", "location": "/systems/game/game.frules"},
                    {"name": "Game remixed", "location": "/systems/game/remix.frules"},
                    {"name": "Broken", "location": "/systems/game/missing.frules"},
                ]},
                "game/game.frules": 'GameOne = system { }\n',
                "game/remix.frules": '#include "/systems/game/game.frules"\n',
            })
            self.assertEqual(all_names(root), {
                "GameOne": "Game",
                "/systems/game/game.frules": "Game",
                "/systems/game/remix.frules": "Game remixed",
                "/systems/game/missing.frules": "Broken",
            })

    def test_the_real_systems_have_their_display_names(self):
        names = all_names(SYSTEMS)
        self.assertEqual(names["DND5e"], "DnD 5e")
        self.assertEqual(names["GURPSLite"], "GURPS Lite")
        self.assertEqual(names["MutantsAndMasterminds"], "Mutants & Masterminds")
        self.assertEqual(names["/systems/Fudge/fudge.frules"], "Fudge")


if __name__ == "__main__":
    unittest.main()
