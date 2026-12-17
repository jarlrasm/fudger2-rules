import unittest

from creature_tokens import art_for, with_token


def token(art):
    return {'kind': 'top-down', 'faces': 'up', 'default': {'url': '/assets/default/tokens/' + art + '.svg', 'mime-type': 'image/svg+xml', 'animated': False}, 'states': []}


TOKENS = {art: token(art) for art in ['goblin', 'wolf', 'skeleton', 'dragon', 'giant', 'giant-spider', 'orc', 'guard', 'slime']}


class Art(unittest.TestCase):
    def test_creatures_get_the_closest_art(self):
        cases = {
            'Goblin': 'goblin', 'Dire Wolf': 'wolf', 'Wolf, Dire': 'wolf', 'Skeleton Warrior': 'skeleton',
            'Young Red Dragon': 'dragon', 'Hill Giant': 'giant', 'Giant, Frost': 'giant', 'Giant Spider': 'giant-spider',
            'Orc Warrior': 'orc', 'Bugbear': 'goblin', 'Gelatinous Cube': 'slime', 'Guard': 'guard',
        }
        self.assertEqual({name: art_for(name, 'dndsrd2024.json') for name in cases}, cases)

    def test_creatures_with_no_fitting_art_get_none(self):
        names = ['Giant Ant', 'Ant, Giant (Warrior)', 'Giant Eagle', 'Lizard, Giant, Fire', 'Dragonfly', 'Bugbear Hag',
                 'War Dog Commando', 'Gnoll Warrior', 'Sahuagin Guard', 'Assassin Vine', 'Owlbear Hag', 'Orca']
        self.assertEqual([name for name in names if art_for(name, 'pf2e.json')], [])

    def test_people_get_no_fantasy_art_in_other_genres(self):
        self.assertIsNone(art_for('Guard', 'sf2e.json'))
        self.assertEqual(art_for('Zombie', 'sf2e.json'), 'zombie')


class Tokens(unittest.TestCase):
    def test_a_creature_gets_the_token(self):
        self.assertEqual(with_token({'type': 'Creature', 'name': 'Goblin'}, 'x.json', TOKENS)['token'], TOKENS['goblin'])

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
