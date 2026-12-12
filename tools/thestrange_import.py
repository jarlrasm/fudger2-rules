"""Builds systems/thestrange/thestrange.json from the Cypher System libraries.

    python3 -I tools/thestrange_import.py systems

The Cypher System Open License covers only text from the Cypher System
Reference Document, not The Strange's own books, so the library holds CSRD
content that fits Earth and its recursions: abilities, descriptors, the focus,
subtle, manifest and fantastic cyphers, genre-free, science fiction and
fantasy artifacts (given the law they need: Mad Science or Magic), weapons,
armor and gear, and creatures. It is read from the CSRD
libraries already converted for the Cypher System (systems/cypher/cypher.json
and systems/cypher/extensions/artifacts.json) and moved onto The Strange's
library types.
"""

import json, os, sys

root = sys.argv[1]
SYSTEM = 'TheStrange'
NOTICE = ('Compatible with the Cypher System. This product is an independent production and is not affiliated with '
          'Monte Cook Games, LLC. It is published under the Cypher System Open License, found at '
          'http://csol.montecookgames.com. CYPHER SYSTEM and its logo are trademarks of Monte Cook Games, LLC in the '
          'U.S.A. and other countries.')

base = json.load(open(os.path.join(root, 'cypher', 'cypher.json')))
artifacts = json.load(open(os.path.join(root, 'cypher', 'extensions', 'artifacts.json')))

RULESETS = {
    'abilityStats': 'strangeAbilityStats',
    'cypherStats': 'strangeCypherStats',
    'equipmentStats': 'strangeEquipmentStats',
    'typeStats': 'strangeOptionStats',
    'creatureTable': 'strangeCreature',
    'artifactStats': 'strangeArtifactStats',
}


def stats(entity):
    impl = entity['rulesets'][0]['implementation']
    return next(iter(impl.values()))


def moved(entity, data):
    old = next(iter(entity['rulesets'][0]['implementation']))
    out = {k: v for k, v in entity.items() if k != 'rulesets'}
    out['rulesets'] = [{'system': SYSTEM, 'implementation': {RULESETS[old]: data}}]
    return out


def creature(entity):
    data = json.loads(json.dumps(stats(entity)))
    notes = data.get('Notes', {})
    desc = entity.get('description', '')
    for label in ('Motive', 'Environment'):
        marker = '**' + label + ':**'
        if marker in desc:
            notes[label] = desc.split(marker, 1)[1].split('\n', 1)[0].strip()
    data['Notes'] = notes
    return data


LAWS = {'Any': '', 'Science fiction': 'Mad Science', 'Fantasy': 'Magic'}

entities = []
for e in base['entities']:
    kind = e['type']
    if kind == 'Abilities':
        entities.append(moved(e, stats(e)))
    elif kind == 'Cyphers':
        s = stats(e)['Stats']
        entities.append(moved(e, stats(e)))
    elif kind == 'Equipment':
        if stats(e)['Stats'].get('Kind') != 'Artifact':
            entities.append(moved(e, stats(e)))
    elif kind == 'Character Options':
        entities.append(moved(e, stats(e)))
    elif kind == 'Creature':
        entities.append(moved(e, creature(e)))
    else:
        raise SystemExit('unknown type ' + kind)

for e in artifacts['entities']:
    s = stats(e)['Stats']
    if s.get('Genre') in LAWS:
        data = {'Stats': {k: v for k, v in s.items() if k != 'Genre'}}
        if LAWS[s['Genre']]:
            data['Stats']['Law'] = LAWS[s['Genre']]
        entities.append(moved(e, data))

library = {
    'name': 'The Strange: Cypher System Reference Document',
    'description': ('Abilities, descriptors, a focus, cyphers, science fiction (Mad Science) and fantasy (Magic) '
                    'artifacts, weapons, armor, gear and creatures from the Cypher System Reference Document, for play '
                    'on Earth and in its recursions. The Strange\'s own types, foci, cyphers, creatures and recursions '
                    'are not open content and are not included. ' + NOTICE + ' Converted from https://github.com/Obsidian-TTRPG-Community/Cypher-SRD-Markdown '
                    'and https://github.com/daegalus/csrd.'),
    'url': '/systems/thestrange/thestrange.json',
    'gamemaster': '',
    'entities': entities,
    'documents': base['documents'],
}

out = os.path.join(root, 'thestrange', 'thestrange.json')
with open(out, 'w') as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write('\n')
print(len(entities), 'entries written to', out)
