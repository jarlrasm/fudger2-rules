import unittest

from creature_tokens import art_for, kind_of, with_token


def token(art):
    return {'kind': 'top-down', 'faces': 'up', 'default': {'url': '/assets/default/tokens/' + art + '.svg', 'mime-type': 'image/svg+xml', 'animated': False}, 'states': []}


TOKENS = {art: token(art) for art in ['goblin', 'wolf', 'skeleton', 'dragon', 'giant', 'giant-spider', 'orc', 'guard', 'slime', 'elemental', 'golem', 'zombie']}
BLUE = {**token('dragon'), 'colors': {'scales': '#2c4a7a'}}
GOLD = {**token('dragon'), 'colors': {'scales': '#c9a23a'}}
WATER = {**token('elemental'), 'colors': {'body': '#2e6ea8'}}
EARTH = {**token('elemental'), 'colors': {'body': '#7a5a3a'}}
IRON = {**token('golem'), 'colors': {'skin': '#5e5c5a'}}
COLOURED = {**TOKENS, 'dragon:blue': BLUE, 'dragon:gold': GOLD, 'elemental:water': WATER, 'elemental:earth': EARTH, 'golem:iron': IRON}


class Art(unittest.TestCase):
    def test_creatures_get_the_closest_art(self):
        cases = {
            'Goblin': 'goblin', 'Dire Wolf': 'wolf', 'Wolf, Dire': 'wolf', 'Skeleton Warrior': 'skeleton',
            'Young Red Dragon': 'dragon', 'Hill Giant': 'giant', 'Giant, Frost': 'giant', 'Giant Spider': 'giant-spider',
            'Orc Warrior': 'orc', 'Bugbear': 'goblin', 'Gelatinous Cube': 'slime', 'Guard': 'guard',
        }
        self.assertEqual({name: art_for(name, 'dndsrd2024.json') for name in cases}, cases)

    def test_monsters_beasts_and_peoples_get_the_new_art(self):
        cases = {
            'Giant Ant': 'insect', 'Ant, Giant (Warrior)': 'insect', 'Giant Fire Beetle': 'insect', 'Giant Stag Beetle': 'insect',
            'Giant Eagle': 'bird', 'Griffon': 'bird', 'Lizard, Giant, Fire': 'lizard', 'Tyrannosaurus Rex': 'lizard', 'Hydra': 'lizard',
            'Dragon Turtle': 'lizard', 'Giant Scorpion': 'scorpion', 'Giant Crab': 'crab', 'Shark, Bull': 'fish', 'Orca': 'fish',
            'Giant Octopus': 'tentacled', 'Aboleth': 'tentacled', 'Purple Worm': 'worm', 'Lion': 'big-cat', 'Manticore': 'big-cat',
            'Manticore (Scorpion Tail)': 'big-cat', 'Boar': 'boar', 'Elk': 'ox', 'Mammoth': 'elephant', 'Gorilla': 'ape',
            'Badger': 'wolf', 'Nightmare': 'horse', 'Gnoll Warrior': 'gnoll', 'Minotaur': 'minotaur', 'Sahuagin Guard': 'lizardfolk',
            'Lizardfolk': 'lizardfolk', 'Green Hag': 'hag', 'Vampire Spawn': 'vampire', 'Vampire Bat': 'bat', 'Balor': 'demon',
            'Hezrou (toad demon)': 'demon', 'Gargoyle': 'demon', 'Imp': 'demon', 'Planetar': 'angel', 'Hound Archon': 'angel',
            'Pixie': 'sprite', 'Dryad': 'sprite', 'Fire Elemental': 'elemental', 'Mud Mephit': 'elemental', 'Iron Golem': 'golem',
            'Animated Armor': 'golem', 'Assassin Vine': 'treant', 'Treant': 'treant', 'Violet Fungus': 'fungus', 'Drider': 'giant-spider',
            'Shadow': 'ghost',
        }
        self.assertEqual({name: art_for(name, 'pf2e.json') for name in cases}, cases)

    def test_roles_come_before_races_and_shadows(self):
        cases = {'Drow Priestess': 'cleric', 'Drow': 'elf', 'Duergar': 'dwarf', 'Shadow Thief': 'rogue', 'Shadow Elf Assassin': 'rogue',
                 'Stag Knight': 'knight'}
        self.assertEqual({name: art_for(name, 'dndsrd2024.json') for name in cases}, cases)

    def test_creatures_with_no_fitting_art_get_none(self):
        names = ['War Dog Commando', 'Bear Mystic', 'Giant Mouse', 'Spider Eater', 'Dragonborn Champion', 'Centaur', 'Mimic']
        self.assertEqual([name for name in names if art_for(name, 'pf2e.json')], [])

    def test_the_creature_type_is_used_when_the_name_says_nothing(self):
        cases = {'undead': 'zombie', 'outsider (evil, extraplanar, devil)': 'demon', 'construct': 'golem', 'elemental, fire': 'elemental',
                 'ooze': 'slime', 'fey': 'sprite', 'aberration': 'tentacled', 'incorporeal, undead': 'ghost', 'humanoid (elf)': 'elf',
                 '*large aberration, lawful evil*': 'tentacled', 'beast': None, 'humanoid': None, 'animal': None}
        self.assertEqual({kind: art_for('Mohrg', 'pf1e.json', kind) for kind in cases}, cases)

    def test_people_get_no_fantasy_art_in_other_genres(self):
        self.assertIsNone(art_for('Guard', 'sf2e.json'))
        self.assertEqual(art_for('Zombie', 'sf2e.json'), 'zombie')


class Kinds(unittest.TestCase):
    def test_the_kind_comes_from_type_traits_and_keywords_and_the_stat_line(self):
        def creature(table, description=''):
            return {'type': 'Creature', 'name': 'X', 'description': description, 'rulesets': [{'system': 'S', 'implementation': {'t': table}}]}
        self.assertEqual(kind_of(creature({'Stats': {'Type': 'Undead', 'CR': '8'}})), 'undead')
        self.assertEqual(kind_of(creature({'Stats': {'Traits': 'elemental, fire'}})), 'elemental, fire')
        self.assertEqual(kind_of(creature({'Monster': {'Keywords': 'Abyssal, Demon'}})), 'abyssal, demon')
        self.assertEqual(kind_of(creature({}, '*Large Aberration, Lawful Evil*\nAC 17')), '*large aberration, lawful evil*')

    def test_long_notes_and_bold_headings_are_not_kinds(self):
        creature = {'type': 'Creature', 'name': 'X', 'description': '**Giant ferrets**: nasty',
                    'rulesets': [{'system': 'S', 'implementation': {'t': {'Notes': {'Traits': '- giant armored snails with heavy, club-like tentacles and colourful shells.'}}}}]}
        self.assertEqual(kind_of(creature), '')


class Tokens(unittest.TestCase):
    def test_a_creature_gets_the_token(self):
        self.assertEqual(with_token({'type': 'Creature', 'name': 'Goblin'}, 'x.json', TOKENS)['token'], TOKENS['goblin'])

    def test_a_dragon_gets_the_colours_of_its_kind(self):
        given = {name: with_token({'type': 'Creature', 'name': name}, 'x.json', COLOURED)['token']
                 for name in ['Adult Blue Dragon', 'Gold Dragon Wyrmling', 'Ancient Purple Dragon', 'Dragon, Gold (Young)']}
        self.assertEqual(given, {'Adult Blue Dragon': BLUE, 'Gold Dragon Wyrmling': GOLD, 'Ancient Purple Dragon': TOKENS['dragon'], 'Dragon, Gold (Young)': GOLD})

    def test_elementals_and_golems_get_the_colours_of_their_kind(self):
        given = {name: with_token({'type': 'Creature', 'name': name}, 'x.json', COLOURED)['token']
                 for name in ['Water Elemental', 'Elemental, Earth, Large', 'Mud Mephit', 'Fire Elemental', 'Iron Golem', 'Hostile Robot', 'Stone Golem']}
        self.assertEqual(given, {'Water Elemental': WATER, 'Elemental, Earth, Large': EARTH, 'Mud Mephit': EARTH, 'Fire Elemental': TOKENS['elemental'],
                                 'Iron Golem': IRON, 'Hostile Robot': IRON, 'Stone Golem': TOKENS['golem']})

    def test_the_colour_can_come_from_the_kind(self):
        creature = {'type': 'Creature', 'name': 'Living Waterfall', 'rulesets': [{'system': 'S', 'implementation': {'t': {'Stats': {'Traits': 'elemental, water'}}}}]}
        self.assertEqual(with_token(creature, 'pf2e.json', COLOURED)['token'], WATER)

    def test_a_coloured_dragon_token_is_replaced_by_the_right_colour(self):
        creature = {'type': 'Creature', 'name': 'Young Blue Dragon', 'token': GOLD}
        self.assertEqual(with_token(creature, 'x.json', COLOURED)['token'], BLUE)

    def test_the_red_dragon_has_no_colours_and_is_the_plain_dragon(self):
        from creature_tokens import token_key
        self.assertEqual([token_key({'name': 'Red dragon', 'token': token('dragon')}), token_key({'name': 'Blue dragon', 'token': BLUE})], ['dragon', 'dragon:blue'])

    def test_other_items_are_left_alone(self):
        item = {'type': 'Weapons', 'name': 'Goblin Spear'}
        self.assertEqual(with_token(item, 'x.json', TOKENS), item)

    def test_a_hand_made_token_is_kept(self):
        own = {'kind': 'portrait', 'faces': 'up', 'default': {'url': '/images/goblin.png', 'mime-type': 'image/png', 'animated': False}}
        creature = {'type': 'Creature', 'name': 'Goblin', 'token': own}
        self.assertEqual(with_token(creature, 'x.json', TOKENS), creature)

    def test_a_default_token_that_no_longer_fits_is_removed(self):
        creature = {'type': 'Creature', 'name': 'Giant Eagle', 'token': TOKENS['giant']}
        self.assertNotIn('token', with_token(creature, 'x.json', TOKENS))

    def test_the_creature_given_is_not_changed(self):
        creature = {'type': 'Creature', 'name': 'Goblin'}
        with_token(creature, 'x.json', TOKENS)
        self.assertEqual(creature, {'type': 'Creature', 'name': 'Goblin'})


if __name__ == '__main__':
    unittest.main()
