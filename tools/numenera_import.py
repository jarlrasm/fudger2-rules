"""Builds systems/numenera/numenera.json from the Cypher System libraries.

    python3 -I tools/numenera_import.py systems

The Cypher System Open License covers only text from the Cypher System
Reference Document, not Numenera's own books, so the library holds CSRD
content that fits the Ninth World: abilities, descriptors, the focus, subtle
and manifest cyphers, science fiction, post-apocalyptic and genre-free
artifacts, weapons, armor and gear, and creatures. It is read from the CSRD
libraries already converted for the Cypher System (systems/cypher/cypher.json
and systems/cypher/extensions/artifacts.json) and moved onto Numenera's
library types.
"""

import json, os, sys

root = sys.argv[1]
SYSTEM = 'Numenera'
NOTICE = ('Compatible with the Cypher System. This product is an independent production and is not affiliated with '
          'Monte Cook Games, LLC. It is published under the Cypher System Open License, found at '
          'http://csol.montecookgames.com. CYPHER SYSTEM and its logo are trademarks of Monte Cook Games, LLC in the '
          'U.S.A. and other countries.')

base = json.load(open(os.path.join(root, 'cypher', 'cypher.json')))
artifacts = json.load(open(os.path.join(root, 'cypher', 'extensions', 'artifacts.json')))

RULESETS = {
    'abilityStats': 'numeneraAbilityStats',
    'cypherStats': 'numeneraCypherStats',
    'equipmentStats': 'numeneraEquipmentStats',
    'typeStats': 'numeneraOptionStats',
    'creatureTable': 'numeneraCreature',
    'artifactStats': 'numeneraArtifactStats',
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


entities = []
for e in base['entities']:
    kind = e['type']
    if kind == 'Abilities':
        entities.append(moved(e, stats(e)))
    elif kind == 'Cyphers':
        s = stats(e)['Stats']
        if s.get('Kind') in ('Subtle', 'Manifest'):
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
    if s.get('Genre') in ('Any', 'Science fiction', 'Post-apocalyptic'):
        data = {'Stats': {k: v for k, v in s.items() if k != 'Genre'}}
        entities.append(moved(e, data))

library = {
    'name': 'Numenera: Cypher System Reference Document',
    'description': ('Abilities, descriptors, a focus, subtle and manifest cyphers, science fiction and post-apocalyptic '
                    'artifacts, weapons, armor, gear and creatures from the Cypher System Reference Document, for play '
                    'in the Ninth World. Numenera\'s own types, foci, cyphers and oddities are not open content and are '
                    'not included. ' + NOTICE + ' Converted from https://github.com/Obsidian-TTRPG-Community/Cypher-SRD-Markdown '
                    'and https://github.com/daegalus/csrd.'),
    'url': '/systems/numenera/numenera.json',
    'gamemaster': '',
    'entities': entities,
    'documents': base['documents'],
}

out = os.path.join(root, 'numenera', 'numenera.json')
with open(out, 'w') as f:
    json.dump(library, f, indent=1, ensure_ascii=False)
    f.write('\n')
print(len(entities), 'entries written to', out)
