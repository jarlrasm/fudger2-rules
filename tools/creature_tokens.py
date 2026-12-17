#!/usr/bin/env python3
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_ASSETS = os.path.join(ROOT, '..', 'fudger2', 'Web', 'Content', 'assets', 'default.json')
TOKEN_DIR = '/assets/default/tokens/'

GIANT_KINDS = (
    'hill|stone|frost|fire|cloud|storm|ash|cave|cliff|desert|jungle|marsh|mountain|ocean|river|rune|slag|taiga|wood|'
    'basalt|granite|biotech|sea|sun|moon|fog|ice|forest|two-headed|death|shadow|sand|swamp|bog|earth|smoke|thunder|'
    'mist|deep|ember|flame|rock|iron|bronze|eldritch|blood|grave|plague|wind'
)


def words(pattern):
    return re.compile(r'(?<![\w-])(?:' + pattern + r')(?![\w-])')


UNDEAD = [
    ('skeleton', words(r'skeletons?|skeletal|lich|liches|demilich|dracolich|bone warriors?')),
    ('zombie', words(r'zombies?|zombified|ghouls?|ghasts?|mumm(?:y|ies)|wights?|draugr|revenants?|juju zombie')),
    ('ghost', words(r'ghosts?|ghostly|spectres?|specters?|spectral|wraiths?|phantoms?|banshees?|poltergeists?|apparitions?|haunts?')),
]

BEASTS = [
    ('dragon', words(r'dragons?|wyrms?|wyrmlings?|drakes?|wyverns?|dragonets?|pseudodragons?|faerie dragon')),
    ('slime', words(r'slimes?|oozes?|jell(?:y|ies)|puddings?|gelatinous(?: [\w-]+)?|blobs?')),
    ('giant-rat', words(r'rats?|wererats?|ratlings?|rat swarm|swarm of rats')),
    ('giant-spider', words(r'spiders?|tarantulas?|black widow')),
    ('bat', words(r'bats?|stirges?|swarm of bats')),
    ('snake', words(r'snakes?|serpents?|vipers?|cobras?|pythons?|constrictors?|asps?|adders?|anacondas?|nagas?|rattlesnakes?|boas?')),
    ('wolf', words(r'wolf|wolves|werewol(?:f|ves)|worgs?|wargs?|jackals?|coyotes?|dogs?|hounds?|hyenas?|mastiffs?|wolfhounds?|fox|foxes')),
    ('bear', words(r'bears?|werebears?|owlbears?')),
    ('horse', words(r'horses?|pon(?:y|ies)|warhorses?|mules?|donkeys?|unicorns?|pegasus|pegasi|stallions?|destriers?|palfreys?')),
]

HUMANOID_MONSTERS = [
    ('goblin', words(r'goblins?|hobgoblins?|bugbears?|kobolds?|goblinoids?')),
    ('orc', words(r'orcs?|half-orcs?|orogs?|uruks?')),
    ('ogre', words(r'ogres?|ogre mages?|ogrillons?|oni')),
    ('troll', words(r'trolls?')),
    ('giant', re.compile(r'^giants?, (?:' + GIANT_KINDS + r'|cyclops)\b')),
    ('giant', re.compile(r'(?<![\w-])(?:(?:' + GIANT_KINDS + r')[ -]giants?|ettins?|cyclops|cyclopes|fomorians?)(?![\w-])')),
    ('giant', re.compile(r'^giants? (?:brawler|recruit|beastmaster|chief|king|queen|warrior|thane|shaman|lord)s?$|^giants?$')),
]

WEAK_GHOST = [('ghost', words(r'spirits?|shades?'))]

ROLES = [
    ('cultist', words(r'cultists?|cult fanatics?|cult leaders?|fanatics?|zealots?|heretics?|cult adepts?')),
    ('bandit', words(r'bandits?|brigands?|thugs?|highwaym[ae]n|outlaws?|raiders?|ruffians?|pirates?|marauders?|cutthroats?|muggers?|footpads?')),
    ('guard', words(r'guards?|guardsm[ae]n|watchm[ae]n|sentr(?:y|ies)|jailers?|town watch|city watch')),
    ('knight', words(r'knights?|paladins?|cavaliers?|templars?|blackguards?')),
    ('noble', words(r'nobles?|noblem[ae]n|noblewom[ae]n|aristocrats?|courtiers?|dukes?|duchess(?:es)?|barons?|baroness(?:es)?')),
    ('merchant', words(r'merchants?|traders?|shopkeepers?|peddlers?|innkeepers?|tavern keepers?|caravan masters?')),
    ('villager', words(r'villagers?|commoners?|peasants?|farmers?|townsfolk|serfs?|labou?rers?|beggars?|urchins?|townspeople|townsperson|rabble|peaceful humans?')),
    ('bard', words(r'bards?|minstrels?|skalds?|troubadours?|jesters?')),
    ('cleric', words(r'clerics?|priests?|priestess(?:es)?|acolytes?|high priests?|bishops?|abbots?|shamans?')),
    ('wizard', words(r'wizards?|mages?|magi|archmages?|arch-mages?|sorcer(?:er|ers|ess|esses)|warlocks?|magicians?|conjurers?|enchant(?:er|ers|ress)|illusionists?|necromancers?|witch(?:es)?')),
    ('rogue', words(r'rogues?|thie(?:f|ves)|assassins?|spies|spy|burglars?|cutpurses?|pickpockets?|smugglers?|knaves?|scoundrels?')),
    ('archer', words(r'archers?|scouts?|rangers?|bowm[ae]n|crossbowm[ae]n|longbowm[ae]n|trickshots?')),
    ('barbarian', words(r'barbarians?|berserkers?|berserks?|beserkers?|tribesm[ae]n|tribal warriors?')),
    ('fighter', words(r'fighters?|warriors?|soldiers?|veterans?|gladiators?|mercenar(?:y|ies)|m[ae]n-at-arms|militia|footm[ae]n|swordsm[ae]n|spearm[ae]n|pikem[ae]n|sergeants?|sergeants?-at-arms|legionnaires?|duelists?|brawlers?|captains?')),
]

FANTASY_ROLES_SKIPPED = {
    'sf1e.json', 'sf2e.json', 'salvageunion.json', 'starforged.json', 'eclipsephase.json', 'mothership.json', 'sw.json',
    'torg.json', 'numenera.json', 'thestrange.json', 'liminal.json', 'edge.json', 'basics.json',
    'ashenstars-gumshoe-srd.json',
}

NOT_MATCHED = words(
    r'dragonborn|dragonne|'
    r'ant|ants|beetles?|wasps?|bees?|centipedes?|scorpions?|mantis|insects?|termites?|'
    r'flytrap|mold|mould|fungus|myconid|shrieker|vines?|'
    r'kraken|squid|octopus|crab|shark|'
    r'sea hag|night hag|hag|'
    r'mouse|mice|spider eater|slime devil|ghost hunters?|troll hunter|bear mystic|fox sage|'
    r'hound archon|archon, hound|hounds? of tindalos|war dog \w+'
)

NOT_HUMAN = words(
    r'ettercaps?|lammasus?|pixies?|formians?|thriae|merfolk|sahuagin|boggards?|xulgaths?|kholo|gnolls?|centaurs?|'
    r'harpy|harpies|manticores?|salamanders?|lizardfolk|aboleths?|automatons?|mycolids?|sedacthy|snails?|vines?|chargers?|'
    r'clockwork|mechanical|ethereal|azers?|elementals?|golems?|demons?|devils?|angels?|constructs?|animals?|beasts?'
)


def art_for(name, library):
    lowered = name.lower()
    if NOT_MATCHED.search(lowered):
        return None
    rules = UNDEAD + BEASTS + HUMANOID_MONSTERS + WEAK_GHOST
    found = next((art for art, rule in rules if rule.search(lowered)), None)
    if found or library in FANTASY_ROLES_SKIPPED or NOT_HUMAN.search(lowered):
        return found
    return next((art for art, rule in ROLES if rule.search(lowered)), None)


DRAGON_COLOURS = words(r'red|blue|green|black|white|brass|bronze|copper|gold|silver')


def token_key(entry):
    art = os.path.basename(entry['token']['default']['url'])[:-len('.svg')]
    if not entry['token'].get('colors'):
        return art
    return art + ':' + entry.get('name', '').split(' ')[0].lower()


def tokens_by_art(assets_path):
    assets = json.load(open(assets_path, encoding='utf-8'))
    entries = assets['assets'] if isinstance(assets, dict) else assets
    return {token_key(entry): entry['token'] for entry in entries if entry.get('kind') == 'token' and default_token(entry.get('token'))}


def token_for(art, name, tokens):
    if art is None:
        return None
    colour = DRAGON_COLOURS.search(name.lower()) if art == 'dragon' else None
    return tokens.get(art + ':' + colour.group(0)) or tokens.get(art) if colour else tokens.get(art)


def default_token(token):
    return isinstance(token, dict) and isinstance(token.get('default'), dict) and str(token['default'].get('url', '')).startswith(TOKEN_DIR)


def with_token(entity, library, tokens):
    if entity.get('type') != 'Creature':
        return entity
    current = entity.get('token')
    if current is not None and not default_token(current):
        return entity
    art = art_for(entity.get('name', ''), library)
    token = token_for(art, entity.get('name', ''), tokens)
    if token is None:
        return {key: value for key, value in entity.items() if key != 'token'}
    return {**entity, 'token': token}


STYLES = [
    dict(indent=1, ensure_ascii=False),
    dict(indent=2, ensure_ascii=False),
    dict(indent=2),
    dict(indent=4, ensure_ascii=False),
    dict(ensure_ascii=False),
    dict(),
    dict(ensure_ascii=False, separators=(',', ':')),
]


def style_of(raw, data):
    return next(((style, ending) for style in STYLES for ending in ('', '\n') if json.dumps(data, **style) + ending == raw), (STYLES[0], '\n'))


def library_files():
    for path in sorted(glob.glob(os.path.join(ROOT, 'systems', '**', '*.json'), recursive=True)):
        raw = open(path, encoding='utf-8').read()
        try:
            data = json.loads(raw)
        except ValueError:
            continue
        if isinstance(data, dict) and any(isinstance(e, dict) and e.get('type') == 'Creature' for e in data.get('entities', [])):
            yield path, raw, data


def main():
    parser = argparse.ArgumentParser(description='Give built-in library creatures battle appearances from the default token art.')
    parser.add_argument('--assets', default=DEFAULT_ASSETS, help='the web app\'s default asset library (default.json)')
    parser.add_argument('--list', action='store_true', help='print each creature\'s art instead of writing the libraries')
    args = parser.parse_args()
    tokens = tokens_by_art(args.assets)
    if not tokens:
        sys.exit('No token entries in ' + args.assets)
    for path, raw, data in library_files():
        library = os.path.basename(path)
        entities = [with_token(e, library, tokens) for e in data['entities']]
        if args.list:
            for entity in entities:
                if entity.get('type') == 'Creature':
                    url = (entity.get('token') or {}).get('default', {}).get('url', '')
                    print(library, '|', entity.get('name'), '|', os.path.basename(url)[:-4] if url else '-')
            continue
        updated = {**data, 'entities': entities}
        style, ending = style_of(raw, data)
        text = json.dumps(updated, **style) + ending
        if text != raw:
            open(path, 'w', encoding='utf-8').write(text)
            print('updated', os.path.relpath(path, ROOT))


if __name__ == '__main__':
    main()
