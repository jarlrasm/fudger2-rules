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
    'mist|deep|ember|flame|rock|iron|bronze|eldritch|blood|grave|plague|wind|sky'
)


def words(pattern):
    return re.compile(r'(?<![\w-])(?:' + pattern + r')(?![\w-])')


SPECIFIC = [
    ('lizard', words(r'dragon turtles?')),
    ('bat', words(r'vampire bats?|vampiric bats?')),
    ('angel', words(r'hound archons?|archon, hound')),
    ('knight', words(r'stag knights?')),
    ('treant', words(r'treant titans?')),
    ('big-cat', words(r'manticores?')),
]

UNDEAD = [
    ('skeleton', words(r'skeletons?|skeletal|lich|liches|demilich|dracolich|bone warriors?')),
    ('vampire', words(r'vampires?|vampiric|vampire spawn|nosferatu|moroi|strigoi')),
    ('zombie', words(r'zombies?|zombified|ghouls?|ghasts?|mumm(?:y|ies)|wights?|draugr|revenants?|juju zombie')),
    ('ghost', words(r'ghosts?|ghostly|spectres?|specters?|spectral|wraiths?|phantoms?|banshees?|poltergeists?|apparitions?|haunts?')),
]

BEASTS = [
    ('dragon', words(r'dragons?|wyrms?|wyrmlings?|drakes?|wyverns?|dragonets?|pseudodragons?|faerie dragon')),
    ('demon', words(r'demons?|devils?|fiends?|daemons?|imps?|quasits?|balors?|succub(?:us|i)|incub(?:us|i)|vrocks?|hezrous?|glabrez(?:u|us)|mariliths?|'
                    r'barbaz(?:u|us)|erinyes|lemures?|dretch(?:es)?|qlippoths?|rakshasas?|gargoyles?|cambions?')),
    ('slime', words(r'slimes?|oozes?|jell(?:y|ies)|puddings?|gelatinous(?: [\w-]+)?|blobs?')),
    ('giant-rat', words(r'rats?|wererats?|ratlings?|rat swarm|swarm of rats')),
    ('giant-spider', words(r'spiders?|tarantulas?|black widow|driders?|ettercaps?')),
    ('bat', words(r'bats?|stirges?|swarm of bats')),
    ('lizardfolk', words(r'lizardfolk|lizard ?m[ae]n|lizard ?folk|troglodytes?|sahuagin|kuo-toa|bullywugs?|boggards?|grippli|serpentfolk|yuan-ti|xulgaths?|iruxi|'
                         r'locathah|sea devils?|frog-?folk|frog-?m[ae]n|fish-?folk|fish-?m[ae]n|deep ones?|skum')),
    ('snake', words(r'snakes?|serpents?|vipers?|cobras?|pythons?|constrictors?|asps?|adders?|anacondas?|nagas?|rattlesnakes?|boas?')),
    ('scorpion', words(r'scorpions?')),
    ('crab', words(r'crabs?|lobsters?|crayfish|crawdads?|chuuls?')),
    ('insect', words(r'ants?|beetles?|centipedes?|millipedes?|wasps?|bees?|hornets?|mantis(?:es)?|insects?|insectoids?|termites?|ankhegs?|flies|fly|dragonfl(?:y|ies)|'
                     r'mosquito(?:es)?|locusts?|cockroach(?:es)?|roach(?:es)?|ticks?|formians?|thri-kreen|kruthiks?|carrion crawlers?|crawlers?|larva[es]?|grubs?|maggots?|'
                     r'moths?|crickets?|fleas?|cicadas?|scarabs?')),
    ('fish', words(r'sharks?|fish|fishes|piranhas?|barracudas?|eels?|whales?|orcas?|dolphins?|megalodons?|swordfish|catfish|carp|quippers?|manta rays?|stingrays?|seahorses?')),
    ('gnoll', words(r'gnolls?|kholo|flinds?|werehyenas?')),
    ('wolf', words(r'wolf|wolves|werewol(?:f|ves)|worgs?|wargs?|jackals?|coyotes?|dogs?|hounds?|hyenas?|mastiffs?|wolfhounds?|fox|foxes')),
    ('wolf', words(r'badgers?|wolverines?|weasels?|otters?|skunks?|minks?|ferrets?|raccoons?|martens?')),
    ('bear', words(r'bears?|werebears?|owlbears?')),
    ('horse', words(r'horses?|pon(?:y|ies)|warhorses?|mules?|donkeys?|unicorns?|pegasus|pegasi|stallions?|destriers?|palfreys?|zebras?|nightmares?(?! creatures?)')),
    ('elephant', words(r'elephants?|mammoths?|mastodons?|oliphaunts?|m[uû]makil|m[uû]mak|loxodons?')),
    ('minotaur', words(r'minotaurs?|bull-?m[ae]n')),
    ('ox', words(r'ox|oxen|bulls?|cows?|cattle|aurochs|bison|buffal(?:o|oes)|yaks?|elks?|deer|stags?|antelopes?|gazelles?|goats?|rams?|sheep|camels?|'
                 r'llamas?|giraffes?|moose|caribou|reindeer|gorgons?|catoblepas|ki-rin|qilin')),
    ('boar', words(r'boars?|pigs?|swine|wereboars?|hogs?|warthogs?|razorbacks?|rhinoceros(?:es)?|rhinos?|hippopotam(?:us|i|uses)|hippos?')),
    ('big-cat', words(r'cats?|lions?|lionesses?|tigers?|leopards?|panthers?|jaguars?|cheetahs?|lynx(?:es)?|smilodons?|sab(?:re|er)-?tooth(?:ed)?(?: tigers?| cats?)?|'
                      r'displacer beasts?|weretigers?|werecats?|cougars?|pumas?|sphinx(?:es)?|androsphinx(?:es)?|gynosphinx(?:es)?|manticores?|chimeras?|lamias?|'
                      r'wildcats?|bobcats?|ocelots?|tressyms?')),
    ('ape', words(r'apes?|gorillas?|baboons?|monkeys?|chimpanzees?|orangutans?|yetis?|sasquatch(?:es)?|bigfoot|girallons?')),
    ('bird', words(r'birds?|eagles?|hawks?|falcons?|owls?|rocs?|vultures?|ravens?|crows?|condors?|griffons?|gryphons?|griffins?|hippogriffs?|harp(?:y|ies)|'
                   r'cockatrices?|axe beaks?|perytons?|kenku|aarakocra|tengus?|phoenix(?:es)?|parrots?|geese|goose|chickens?|roosters?|ostrich(?:es)?|swans?|'
                   r'herons?|storks?|pteranodons?|pterosaurs?|thunderbirds?|magpies?|gulls?|seagulls?|penguins?|peacocks?')),
    ('lizard', words(r'lizards?|crocodiles?|alligators?|caimans?|dinosaurs?|tyrannosaur(?:us|i|s)?|t-rex|triceratops|raptors?|velociraptors?|deinonych(?:us|i)|'
                     r'allosaur(?:us|s)?|ankylosaur(?:us|s)?|stegosaur(?:us|s)?|brontosaur(?:us|s)?|plesiosaur(?:us|s)?|elasmosaur(?:us|s)?|hadrosaurs?|'
                     r'iguanas?|geckos?|basilisks?|behirs?|hydras?|linnorms?|crocodilians?|toads?|frogs?|turtles?|tortoises?|komodos?|gila monsters?|'
                     r'chameleons?|bulettes?|newts?|skinks?|ceratopsians?|sauropods?|tarrasques?|kaiju')),
    ('worm', words(r'worms?|remorhaz(?:es)?|leech(?:es)?|slugs?|sandworms?|lampreys?|bloodworms?|caterpillars?')),
    ('tentacled', words(r'krakens?|squids?|octop(?:us|i|uses)|aboleths?|beholders?|eye tyrants?|gazers?|mind flayers?|illithids?|grells?|ropers?|cloakers?|'
                        r'darkmantles?|otyughs?|neo-otyughs?|gricks?|tentacled(?: [\w-]+)?|tentacles?|shoggoths?|gibbering mouthers?|nothics?|spectators?|'
                        r'intellect devourers?|star spawn')),
]

HUMANOID_MONSTERS = [
    ('goblin', words(r'goblins?|hobgoblins?|bugbears?|kobolds?|goblinoids?')),
    ('orc', words(r'orcs?|half-orcs?|orogs?|uruks?')),
    ('ogre', words(r'ogres?|ogre mages?|ogrillons?|oni')),
    ('troll', words(r'trolls?')),
    ('giant', re.compile(r'^giants?, (?:' + GIANT_KINDS + r'|cyclops)\b')),
    ('giant', re.compile(r'(?<![\w-])(?:(?:' + GIANT_KINDS + r')[ -]giants?|ettins?|cyclops|cyclopes|fomorians?|titans?)(?![\w-])')),
    ('giant', re.compile(r'^giants? (?:brawler|recruit|beastmaster|chief|king|queen|warrior|thane|shaman|lord)s?$|^giants?$')),
    ('hag', words(r'hags?|annis|crones?')),
    ('angel', words(r'angels?|angelic|devas?|planetars?|solars?|celestials?|azatas?|lillends?|couatls?|agathions?|empyreals?|seraph(?:s|im)?|'
                    r'cherub(?:s|im)?|valkyries?')),
    ('elemental', words(r'elementals?|mephits?|salamanders?|will-o[\'’]?-wisps?|wisps?|azers?|xorns?|genies?|djinn[is]?|efreet[is]?|ifrits?|marids?|'
                        r'invisible stalkers?|magmins?|galeb duhr|thoqquas?')),
    ('golem', words(r'golems?|constructs?|animated (?:armou?r|statues?|objects?|swords?|weapons?|suits? of armou?r)|statues?|homunculi|homunculus|scarecrows?|'
                    r'shield guardians?|helmed horrors?|clockwork(?: [\w-]+)?|automatons?|robots?|androids?|warforged|caryatid columns?|iron cobras?')),
    ('fungus', words(r'fung(?:us|i|al)|myconids?|mycolids?|mushrooms?|shriekers?|molds?|moulds?|mildews?|spores?|toadstools?|puffballs?|lichens?')),
    ('treant', words(r'treants?|trees?|shambling mounds?|blights?|assassin vines?|vines?|briars?|tendriculos|plants?|leshys?|mandrakes?|flytraps?|'
                     r'vegepygm(?:y|ies)|woads?|algoids?|creepers?|bloodthorns?|treefolk|arboreals?|kelp')),
    ('sprite', words(r'sprites?|pix(?:ie|ies|y)|faer(?:y|ie|ies)|fae|brownies?|grigs?|nixies?|nymphs?|dryads?|sylphs?|atomies?|quicklings?|redcaps?|boggles?|'
                     r'leprechauns?|fairy|fairies|pookas?|spriggans?|gremlins?|mites?|jinkins?|nereids?|naiads?|oreads?|satyrs?|fauns?|korreds?')),
]

WEAK_GHOST = [('ghost', words(r'spirits?|shades?|nightshades?'))]

SHADOWS = [('ghost', words(r'shadows?'))]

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

RACES = [
    ('elf', words(r'elf|elves|elven|elvish|drow|eladrin|shadar-kai|half-elf|half-elves')),
    ('dwarf', words(r'dwarf|dwarves|dwarfs|dwarven|duergar|derro|dvergr')),
]

TYPES = [
    ('ghost', words(r'incorporeal|spirits?')),
    ('demon', words(r'fiends?|demons?|devils?|daemons?|rakshasas?|abyssal|infernal')),
    ('zombie', words(r'undead')),
    ('golem', words(r'constructs?|robots?')),
    ('elemental', words(r'elementals?')),
    ('fungus', words(r'fung(?:us|i)')),
    ('treant', words(r'plants?')),
    ('slime', words(r'oozes?')),
    ('angel', words(r'celestials?|angels?|archons?|azatas?')),
    ('sprite', words(r'fey')),
    ('tentacled', words(r'aberrations?')),
    ('dragon', words(r'dragons?')),
    ('giant', words(r'giants?')),
    ('insect', words(r'vermin|insectoids?')),
    ('goblin', words(r'goblinoids?')),
    ('orc', words(r'orcs?')),
    ('gnoll', words(r'gnolls?')),
    ('lizardfolk', words(r'reptilian|lizardfolk')),
    ('elf', words(r'elf|elves|elven')),
    ('dwarf', words(r'dwarf|dwarves')),
]

TYPE_FIELDS = ('Type', 'Traits', 'Keywords')

FANTASY_ROLES_SKIPPED = {
    'sf1e.json', 'sf2e.json', 'salvageunion.json', 'starforged.json', 'eclipsephase.json', 'mothership.json', 'sw.json',
    'torg.json', 'numenera.json', 'thestrange.json', 'liminal.json', 'edge.json', 'basics.json',
    'ashenstars-gumshoe-srd.json',
}

NOT_MATCHED = words(
    r'dragonborn|dragonne|'
    r'mouse|mice|spider eater|slime devil|ghost hunters?|troll hunter|bear mystic|fox sage|'
    r'hounds? of tindalos|war dog \w+'
)

NOT_HUMAN = words(
    r'ettercaps?|lammasus?|pixies?|formians?|thriae|merfolk|sahuagin|boggards?|xulgaths?|kholo|gnolls?|centaurs?|'
    r'harpy|harpies|manticores?|salamanders?|lizardfolk|aboleths?|automatons?|mycolids?|sedacthy|snails?|vines?|chargers?|'
    r'clockwork|mechanical|ethereal|azers?|elementals?|golems?|demons?|devils?|angels?|constructs?|animals?|beasts?'
)


def kind_of(entity):
    fields = [value for ruleset in entity.get('rulesets') or [] if isinstance(ruleset, dict)
              for table in (ruleset.get('implementation') or {}).values() if isinstance(table, dict)
              for section in table.values() if isinstance(section, dict)
              for key, value in section.items() if key in TYPE_FIELDS and isinstance(value, str) and len(value) <= 60]
    first = (entity.get('description') or '').split('\n', 1)[0]
    lead = [first] if first.startswith('*') and not first.startswith('**') else []
    return ' '.join(fields + lead).lower()


def art_for(name, library, kind=''):
    lowered = name.lower()
    if NOT_MATCHED.search(lowered):
        return None
    rules = SPECIFIC + UNDEAD + BEASTS + HUMANOID_MONSTERS + WEAK_GHOST
    found = next((art for art, rule in rules if rule.search(lowered)), None)
    if found:
        return found
    if library not in FANTASY_ROLES_SKIPPED and not NOT_HUMAN.search(lowered):
        person = next((art for art, rule in ROLES + RACES if rule.search(lowered)), None)
        if person:
            return person
    shadow = next((art for art, rule in SHADOWS if rule.search(lowered)), None)
    if shadow:
        return shadow
    return next((art for art, rule in TYPES if rule.search(kind)), None)


PRESET_ALIASES = {
    'elemental': {'mud': 'earth', 'stone': 'earth', 'dust': 'air', 'smoke': 'air', 'steam': 'water', 'frost': 'ice', 'cold': 'ice', 'lava': 'magma',
                  'storm': 'lightning'},
    'golem': {'robot': 'iron', 'robots': 'iron', 'android': 'iron', 'mechanical': 'iron', 'armor': 'iron', 'armour': 'iron', 'clockwork': 'bronze',
              'wooden': 'wood', 'scarecrow': 'wood'},
}


def token_key(entry):
    art = os.path.basename(entry['token']['default']['url'])[:-len('.svg')]
    if not entry['token'].get('colors'):
        return art
    return art + ':' + entry.get('name', '').split(' ')[0].lower()


def tokens_by_art(assets_path):
    assets = json.load(open(assets_path, encoding='utf-8'))
    entries = assets['assets'] if isinstance(assets, dict) else assets
    return {token_key(entry): entry['token'] for entry in entries if entry.get('kind') == 'token' and default_token(entry.get('token'))}


def preset_for(art, text, tokens):
    presets = {key.split(':', 1)[1] for key in tokens if key.startswith(art + ':')}
    aliases = PRESET_ALIASES.get(art, {})
    found = (word for word in re.findall(r'[a-z]+', text.lower()) if word in presets or word in aliases)
    word = next(found, None)
    return aliases.get(word, word) if word else None


def token_for(art, name, tokens, kind=''):
    if art is None:
        return None
    preset = preset_for(art, name, tokens) or preset_for(art, kind, tokens)
    return tokens.get(art + ':' + preset, tokens.get(art)) if preset else tokens.get(art)


def default_token(token):
    return isinstance(token, dict) and isinstance(token.get('default'), dict) and str(token['default'].get('url', '')).startswith(TOKEN_DIR)


def with_token(entity, library, tokens):
    if entity.get('type') != 'Creature':
        return entity
    current = entity.get('token')
    if current is not None and not default_token(current):
        return entity
    kind = kind_of(entity)
    art = art_for(entity.get('name', ''), library, kind)
    token = token_for(art, entity.get('name', ''), tokens, kind)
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
