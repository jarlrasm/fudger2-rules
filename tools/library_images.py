#!/usr/bin/env python3
import glob
import json
import re
import sys
from collections import Counter, defaultdict

KINDS = "/systems/icons/kinds/"
ICONS = "/systems/icons/"
SVG = "image/svg+xml"


def kind(name):
    return KINDS + name + ".svg"


def icon(name):
    return ICONS + name + ".svg"


CREATURE_NAMES = [
    (r"dragon|wyrmling|wyrm|wyvern|drake|dracolich", kind("dragon")),
    (r"devil|demon|fiend|imp|daemon|mephit|succubus|incubus|balor|rakshasa|hellhound|hell hound|quasit|dretch|vrock|hezrou|glabrezu|nalfeshnee|marilith", kind("demon")),
    (r"mummy|mummies", kind("mummy")),
    (r"skeleton|skeletal|lich|bone|deathknight|death knight|dracolich|boneless", kind("skeleton")),
    (r"zombie|ghoul|ghast|wight|revenant|undead|corpse|draugr|husk|thrall|dead", kind("zombie")),
    (r"vampire|vampiric|nosferatu", "/images/character.svg"),
    (r"bat|stirge", kind("bat")),
    (r"ghost|spectre|specter|wraith|phantom|banshee|poltergeist|spirit|haunt|apparition", kind("ghost")),
    (r"angel|archon|deva|planetar|solar|celestial|couatl|seraph|cherub", kind("angel")),
    (r"golem|robot|drone|automaton|android|construct|animated|mech|cyborg|clockwork|sentinel|homunculus|modron", kind("construct")),
    (r"(?:fire|magma|flame|lava|ember|smoke|ash)[- ]elementals?|elemental,? (?:fire|magma|flame|lava)|efreeti|efreet|salamander|magmin|azer|fire spirit", kind("fire-elemental")),
    (r"(?:water|ice|sea|ocean|tide|frost)[- ]elementals?|elemental,? (?:water|ice|frost)|marid|tojanida", kind("water-elemental")),
    (r"(?:earth|stone|mud|sand|rock|crystal|metal|mountain|iron)[- ]elementals?|elemental,? (?:earth|stone|mud|sand|metal)|dao|xorn|galeb duhr", kind("earth-elemental")),
    (r"elemental|genie|djinni|djinn|invisible stalker|whirlwind|air spirit", kind("elemental")),
    (r"orc|goblin|hobgoblin|bugbear|ogre|troll|kobold|gnoll|oni|orog|goblinoid|grimlock|troglodyte", kind("brute")),
    (r"hag|witch|crone|annis", kind("witch")),
    (r"spider|ettercap|phase spider|drider", kind("spider")),
    (r"ant|ants|beetle|centipede|scorpion|wasp|bee|bees|hornet|fly|flies|mosquito|locust|mantis|tick|swarm|formian|ankheg|crab|lobster|insect|vermin|roach|cockroach|larva|maggot|grub|chuul|umber hulk", kind("insect")),
    (r"snake|serpent|naga|viper|cobra|python|adder|asp|worm|hydra|yuan-ti|anaconda|constrictor|sandworm|remorhaz|wurm", kind("snake")),
    (r"wolf|wolves|dog|hound|jackal|hyena|coyote|fox|werewolf|warg|worg|barghest|cerberus|dingo|mastiff", kind("wolf")),
    (r"cat|lion|tiger|panther|leopard|jaguar|cheetah|lynx|sabre|saber|smilodon|weretiger|displacer|cougar|puma|wildcat|sphinx", kind("cat")),
    (r"bear|owlbear|werebear|grizzly", kind("bear")),
    (r"rat|rats|mouse|mice|wererat|rodent|squirrel|beaver|ratling|vole", kind("rat")),
    (r"eagle|hawk|owl|raven|crow|vulture|falcon|bird|roc|phoenix|harpy|griffon|griffin|gryphon|hippogriff|cockatrice|peryton|chicken|rooster|parrot|condor|kenku|aarakocra|pterodactyl|pteranodon", kind("bird")),
    (r"fish|shark|eel|piranha|barracuda|whale|dolphin|orca|sahuagin|merrow|ray|manta", kind("fish")),
    (r"octopus|squid|kraken|aboleth|jellyfish|mind flayer|illithid|tentacle", kind("octopus")),
    (r"lizard|crocodile|alligator|dinosaur|basilisk|tyrannosaurus|raptor|velociraptor|triceratops|gecko|iguana|turtle|tortoise|lizardfolk|komodo|monitor|allosaurus|stegosaurus|brontosaurus|plesiosaurus|ankylosaurus|kaiju|saurian", kind("lizard")),
    (r"deer|elk|stag|moose|antelope|gazelle|reindeer|caribou|hart|doe", kind("deer")),
    (r"boar|pig|swine|wereboar|warthog|hog|sow", kind("boar")),
    (r"ape|gorilla|monkey|baboon|chimpanzee|orangutan|yeti|sasquatch|bigfoot", kind("ape")),
    (r"elephant|mammoth|mastodon|oliphant|loxodon", kind("elephant")),
    (r"goat|ram|sheep|ibex", kind("goat")),
    (r"badger|wolverine|weasel|otter|raccoon|skunk|hare|rabbit|ferret|mink|stoat|marten", kind("badger")),
    (r"horse|pony|mule|donkey|centaur|unicorn|pegasus|nightmare|camel|zebra|warhorse|steed|stallion|mare", kind("horse")),
    (r"bull|minotaur|ox|oxen|cow|cattle|bison|buffalo|aurochs|gorgon|yak|rhinoceros|rhino|hippopotamus|hippo", kind("bull")),
    (r"ooze|slime|jelly|pudding|cube|blob|gelatinous", kind("ooze")),
    (r"dryad|nymph|satyr|naiad|nereid|sprite|pixie|faerie|fairy|elf|elves|dwarf|halfling|gnome", "/images/character.svg"),
    (r"treant|tree|blight|shambling|ent|awakened shrub|shrub|briar|thorn|vine|twig|needle blight|wood woad|woodwose", kind("treant")),
    (r"fungus|fungi|mushroom|myconid|shrieker|violet fungus|mandrake|mold|mould|plant|flower|sprout|vegepygmy|spore", kind("plant")),
    (r"titan|ettin|cyclops|fomorian|jotun|^giant(?=,|$)|(?<!, )(?:hill|stone|frost|fire|cloud|storm|rune|ash|mountain|sea|death|fog|moon|sun|desert|forest|jungle|marsh|swamp|elysian|eldritch|ice|wood|cave|two-headed|shadow|bog|cliff|ocean|river|sky|earth|true|lesser|greater|elder|ancient|half|young|tomb|ettin|firbolg|verbeeg|fomorian|mountain) giant", kind("giant")),
    (r"beholder|gazer|spectator|eye|observer", icon("psychic")),
]

CREATURE_TYPES = [
    (r"undead", kind("zombie")),
    (r"fiend|demon|devil", kind("demon")),
    (r"celestial", kind("angel")),
    (r"construct|robot|machine|synthetic", kind("construct")),
    (r"elemental", kind("elemental")),
    (r"dragon", kind("dragon")),
    (r"ooze", kind("ooze")),
    (r"plant|fungus", kind("plant")),
    (r"vermin|insect", kind("insect")),
    (r"humanoid|human|person", "/images/character.svg"),
]

SPELL_NAMES = [
    (r"heal|healing|cure|restor|regenerat|revive|resurrect|raise dead|reincarnat|mend|vigou?r|recover|lay on hands|revivify|life", kind("heal")),
    (r"fire|flame|flaming|burn|blaze|inferno|fireball|heat|scorch|pyro|lava|magma|incinerat|ember|combust|immolat|smoulder|smolder", kind("flame")),
    (r"ice|icy|frost|cold|freez|snow|chill|winter|glacier|glacial|sleet|hail|rime", kind("snowflake")),
    (r"lightning|shock|thunder|storm|electric|spark|tempest|thunderwave", icon("power")),
    (r"acid|poison|venom|toxic|disease|plague|sicken|contagion|stinking|blight|rot|corrosi|miasma", kind("drop")),
    (r"death|dead|undead|necro|kill|slay|inflict|harm|wither|decay|corpse|bone|skelet|soul|drain|vampiric|finger of death|power word kill|doom", kind("skull")),
    (r"water|wave|tide|rain|flood|drown|ocean|sea|river|tsunami", kind("wave")),
    (r"earth|stone|rock|quake|earthquake|mud|sand|metal|iron|stoneskin|meld", kind("rock")),
    (r"wind|air|gust|cyclone|tornado|whirlwind|breeze|fog|cloud|mist|vapou?r|gas", kind("wind")),
    (r"light|sun|sunlight|sunbeam|sunburst|daylight|radian|dawn|bright|glow|illuminat|flare|dancing lights|faerie fire", kind("sun")),
    (r"dark|darkness|shadow|night|shade|gloom|eclipse|black tentacles", kind("moon")),
    (r"illusion|illusory|invisib|image|disguise|mirror|phantasm|glamou?r|veil|blur|displace|mislead|hallucinat|seeming|mask", kind("mask")),
    (r"charm|dominat|suggest|confus|sleep|fear|terror|command|telepath|memory|madness|insanity|emotion|calm|hypno|compel|enthrall|feeblemind|thought|mind|psych|befuddle|daze|beguile|frighten|scare", kind("brain")),
    (r"protect|shield|ward|warding|armou?r|barrier|sanctuary|resist|aegis|guard|deflect|globe|sanctum|forbiddance", kind("shield")),
    (r"summon|conjur|call|planar|ally|familiar|servant|steed|gate|binding", kind("summon")),
    (r"teleport|dimension|portal|blink|plane shift|transport|travel|misty step|word of recall|etherealness|banishment", kind("portal")),
    (r"detect|scry|scrying|locate|find|sight|seeing|vision|clairvoy|divin|augury|commune|identify|know|sense|reveal|read|arcane eye|foresight|legend lore|contact", icon("psychic")),
    (r"tongues|language|message|sending|comprehend|whisper|speak|communicate|telepathic bond", kind("speech")),
    (r"bless|blessing|holy|divine|prayer|sacred|consecrat|hallow|smite|righteous|spirit guardians|sanctify|faith|zeal", kind("chalice")),
    (r"plant|animal|beast|nature|grow|growth|tree|wood|thorn|vine|entangle|bark|leaf|druid|goodberry|thornwhip", kind("leaf")),
    (r"polymorph|shape|transform|alter|change|enlarge|reduce|shrink|morph|shapechange|wild shape|flesh to", kind("swap")),
    (r"fly|flight|levitat|feather|jump|climb|haste|speed|longstrider|expeditious|water walk|wind walk|freedom of movement", kind("feather")),
    (r"time|slow|stop|delay|aging|ageing|temporal", kind("hourglass")),
    (r"sound|silence|shout|song|sing|music|sonic|voice|cacophony|ventriloq", kind("note")),
    (r"hold|bind|web|chain|paralyz|paralys|immobil|imprison|trap|cage|maze|grasp|seal|lock|arcane lock|snare|tether|manacle", kind("chain")),
    (r"wall|fortress|tower|mansion|shelter|hut|castle|forcecage", kind("wall")),
    (r"weapon|blade|sword|arrow|spear|axe|hammer|spiritual weapon|magic weapon", icon("sword")),
    (r"dispel|counter|remove|negat|abjur|nullif|antimagic|anti-magic|break enchantment", kind("dispel")),
    (r"force|missile|bolt|blast|ray|beam|orb|eldritch|energy|spray|burst|bolt|sphere|arcane", kind("sparkle")),
]

SPELL_TEXT = [
    (r"\bfire damage|\bburns?\b|\bflames?\b", kind("flame")),
    (r"\bcold damage|\bfreez", kind("snowflake")),
    (r"\blightning damage|\bthunder damage|\belectric", icon("power")),
    (r"\bacid damage|\bpoison damage|\bpoisoned\b", kind("drop")),
    (r"\bnecrotic damage", kind("skull")),
    (r"\bradiant damage", kind("sun")),
    (r"\bpsychic damage|\bcharmed\b|\bfrightened\b", kind("brain")),
    (r"\bregains? (\w+ )?hit points|\bheals?\b", kind("heal")),
    (r"\bforce damage", kind("sparkle")),
]

ITEM_NAMES = [
    (r"cyber\w*|implant|augment\w*|bionic|prosthe\w*|neural|wetware|cyberware|headware|bodyware", icon("chip")),
    (r"grenade|bomb|explosive|mine|dynamite|detonator|c4|missile|rocket|satchel charge|demolition", kind("grenade")),
    (r"rifle|shotgun|carbine|musket|smg|submachine|machine gun|machinegun|launcher|cannon|assault|sniper|minigun|railgun|blunderbuss|arquebus|laser|plasma|flamer|flamethrower|autogun|lasgun|bolter|gatling|repeater", kind("rifle")),
    (r"pistol|revolver|handgun|blaster|derringer|gun|firearm|holdout|sidearm|autopistol|laspistol|stunner", icon("gun")),
    (r"shield|buckler|targe|pavise", kind("shield")),
    (r"ammunition|ammo|bullets?|cartridges?|rounds|shells?|magazine|clip|power cell|power pack|energy cell", kind("ammo")),
    (r"bows?|crossbows?|longbow|shortbow|arrows?|bolts?|quiver|sling|blowgun|darts?", icon("bow")),
    (r"dagger|knife|knives|dirk|stiletto|kris|kukri|shiv|sai|tanto|main-gauche|switchblade|shortblade", kind("dagger")),
    (r"spear|lance|pike|trident|halberd|glaive|polearm|javelin|naginata|partisan|ranseur|guisarme|harpoon|pitchfork|bill|voulge|bardiche|fauchard|spetum", kind("spear")),
    (r"axe|hatchet|tomahawk|battleaxe|greataxe", kind("axe")),
    (r"sword|blade|sabre|saber|rapier|katana|scimitar|cutlass|falchion|claymore|longsword|shortsword|greatsword|broadsword|machete|wakizashi|estoc|gladius|chainsword|power sword", icon("sword")),
    (r"mace|club|hammer|maul|flail|morningstar|morning star|cudgel|baton|warhammer|mallet|bludgeon|sap|truncheon|nunchaku|knuckles|brass knuckles|whip", kind("mace")),
    (r"helm|helmet|cap|hat|crown|circlet|headband|hood|mask|goggles|visor|diadem|tiara|coif", kind("helmet")),
    (r"boots?|shoes?|sandals?|slippers?|greaves|footwear|sabatons", kind("boot")),
    (r"gloves?|gauntlets?|bracers?|vambraces?|bracelets?|wrist\w*|mittens?", kind("glove")),
    (r"armou?r|mail|plate|breastplate|cuirass|leather|hauberk|brigandine|vest|harness|scale|jerkin|gambeson|carapace|flak|kevlar|ballistic|hide", "/images/armour.svg"),
    (r"cloak|robe|cape|mantle|clothing|clothes|outfit|garb|tunic|shirt|dress|uniform|jacket|vestment|tabard|coat|suit|gown|trousers|pants|apparel|costume|attire|belt|sash", icon("clothing")),
    (r"ring|rings", kind("ring")),
    (r"amulet|necklace|pendant|talisman|medallion|periapt|scarab|brooch|locket|torc|phylactery|holy symbol|symbol|rosary|charm|token|idol|figurine|statuette", kind("amulet")),
    (r"staff|stave|quarterstaff|walking stick|cane|crook", kind("staff")),
    (r"wand|rod|sceptre|scepter", kind("wand")),
    (r"potion|elixir|oil|flask|vial|serum|tonic|philter|philtre|draught|brew|bottle|mutagen|antidote|tincture|salve|ointment|perfume|unguent|poison|venom|acid|alchemist|alchemical|dust|powder|incense", icon("potion")),
    (r"scroll|map|letter|deed|document|parchment|papers|chart|contract|writ", icon("scroll")),
    (r"book|tome|manual|grimoire|journal|codex|libram|almanac|spellbook|diary|bible|treatise", icon("book")),
    (r"rope|cord|chain|grappl\w*|line|wire|cable|net|twine|string|manacles|shackles|lasso", kind("rope")),
    (r"torch|lantern|lamp|candle|lightstick|light stick|flashlight|glowstick|glow globe|glowglobe|tinderbox|lumen|lightrod", kind("lantern")),
    (r"key|keys|lock|padlock|lockpick|lockpicks|thieves'? tools", kind("key")),
    (r"medkit|medikit|medical|medicine|bandage|bandages|first aid|stim\w*|medpac|medpack|healer'?s|surgery|surgical|drug|drugs|pill|pills|syringe|injector|hypo\w*|healing kit|trauma", kind("medkit")),
    (r"computer|terminal|scanner|comm|comms|radio|phone|device|sensor|tablet|datapad|data pad|commlink|cyberdeck|deck|console|hologram|holo\w*|camera|recorder|auspex|vox|transmitter|receiver|gps|detector|goggles", kind("device")),
    (r"car|truck|bike|motorcycle|wagon|cart|carriage|boat|ship|vehicle|jeep|van|bus|buggy|skimmer|speeder|hovercraft|canoe|raft|sled|sledge|chariot", kind("vehicle")),
    (r"tent|bedroll|blanket|sleeping bag|camp\w*|hammock|pavilion", kind("tent")),
    (r"tools?|toolkit|kit|pick|pickaxe|shovel|crowbar|saw|tongs|spade|pliers|wrench|hammer and|repair|chisel|drill|anvil|file|awl|needle|grindstone|whetstone|instruments? of", kind("tools")),
    (r"instrument|horn|lute|harp|drum|flute|pipes?|bagpipes?|lyre|fiddle|violin|bell|whistle|trumpet|bugle|ocarina|mandolin|guitar|viol|dulcimer|lyre", kind("note")),
    (r"rations?|food|bread|meat|wine|ale|beer|feast|meal|cheese|fruit|apple|waterskin|canteen|provisions|jerky|biscuit|cake|mead|spirits|liquor|whisk(e)?y|rum|tea|coffee", kind("food")),
    (r"herb|herbs|leaf|leaves|root|flower|moss|weed|seed|seeds|mushroom|berry|berries|blossom|petal|bark", icon("herb")),
    (r"coin|coins|money|credits?|cash|purse|ingot|bullion", kind("coin")),
    (r"gem|gems|jewel|jewels|diamond|ruby|emerald|sapphire|crystal|pearl|stone|orb|ioun|opal|amethyst|topaz|garnet|jade", icon("artifact")),
    (r"bag|bags|sack|backpack|pack|pouch|satchel|haversack|chest|box|case|crate|barrel|basket|bandolier|holster|scabbard|sheath|container", icon("pack")),
]

CREATURE_TYPE = re.compile(r"^(creatures?|monsters?|npcs?|opponents?|enemies|bestiary|adversaries|foes|animals|beasts)$")
SPELL_TYPE = re.compile(r"spell|magia|zauber|sorcery|miracle|prayer|ritual|rite|invocation|cantrip|psi|psionic|psychic|force power|arcan|wizardry|incantation|hex|cast|power word|charms|magic$|^magic$|discipline|rote|chant")
ITEM_TYPE = re.compile(r"equip|gear|item|weapon|armo|shield|possession|loot|treasure|artifact|artefact|relic|cyber|vehicle|ausr|waffen|armas|armadura|herb|potion|trapping|tool|drug|ammo|implant|ware|outfit|apparel|clothing|goods|kit|supplies|equipamento|ruestung|rüstung")


def compile_rules(rules, ending=r"(?:s|es)?\b"):
    return [(re.compile(r"\b(?:" + pattern + r")" + ending), image) for pattern, image in rules]


CREATURE_NAMES_RE = compile_rules(CREATURE_NAMES)
CREATURE_TYPES_RE = compile_rules(CREATURE_TYPES)
SPELL_NAMES_RE = compile_rules(SPELL_NAMES, r"\w*")
ITEM_NAMES_RE = compile_rules(ITEM_NAMES)
SPELL_TEXT_RE = [(re.compile(pattern), image) for pattern, image in SPELL_TEXT]


def group_of(entity):
    entity_type = (entity.get("type") or "").strip().lower()
    if CREATURE_TYPE.match(entity_type):
        return "creature"
    if ITEM_TYPE.search(entity_type) and "magic item" not in entity_type:
        return "item"
    if "magic item" in entity_type:
        return "item"
    if SPELL_TYPE.search(entity_type):
        return "spell"
    return None


def first_match(rules, text):
    return next((image for pattern, image in rules if pattern.search(text)), None)


def short_values(value):
    if isinstance(value, dict):
        return [s for v in value.values() for s in short_values(v)]
    if isinstance(value, list):
        return [s for v in value for s in short_values(v)]
    return [value] if isinstance(value, str) and len(value) <= 40 else []


def name_key(entity):
    return re.sub(r"\s+", " ", (entity.get("name") or "").strip().lower())


def guess(entity, group):
    name = name_key(entity)
    if group == "creature":
        by_name = first_match(CREATURE_NAMES_RE, name)
        if by_name:
            return by_name
        return first_match(CREATURE_TYPES_RE, " | ".join(short_values(entity.get("rulesets", []))).lower())
    if group == "spell":
        return first_match(SPELL_NAMES_RE, name) or first_match(SPELL_TEXT_RE, (entity.get("description") or "").lower()[:600])
    if group == "item":
        return first_match(ITEM_NAMES_RE, name)
    return None


def ours(images):
    return bool(images) and all(url.startswith(KINDS) or url.startswith(ICONS) or url.startswith("/images/") for url in images)


def eligible(entity):
    images = entity.get("images")
    return group_of(entity) and (not images or ours(images)) and not entity.get("mainImage")


def formats():
    for indent in (None, 1, 2, 3, 4):
        for separators in (None, (",", ":")):
            for ascii_only in (False, True):
                for newline in ("\n", ""):
                    yield indent, separators, ascii_only, newline


def dump(data, fmt):
    indent, separators, ascii_only, newline = fmt
    return json.dumps(data, indent=indent, separators=separators, ensure_ascii=ascii_only) + newline


def detect(raw, data):
    return next((fmt for fmt in formats() if dump(data, fmt) == raw), None)


def libraries(root):
    for path in sorted(glob.glob(root + "/**/*.json", recursive=True)):
        raw = open(path, encoding="utf-8").read()
        try:
            data = json.loads(raw)
        except ValueError:
            continue
        if isinstance(data, dict) and isinstance(data.get("entities"), list):
            yield path, raw, data


def choose(libs):
    votes = defaultdict(Counter)
    for _, _, data in libs:
        for entity in data["entities"]:
            if eligible(entity):
                group = group_of(entity)
                image = guess(entity, group)
                if image:
                    votes[(group, name_key(entity))][image] += 1
    return {key: counter.most_common(1)[0][0] for key, counter in votes.items()}


def with_image(entity, chosen):
    if not eligible(entity):
        return entity
    image = chosen.get((group_of(entity), name_key(entity)))
    rest = {k: v for k, v in entity.items() if k != "images"}
    return {**rest, "images": {image: SVG}} if image else rest


def main(root):
    libs = list(libraries(root))
    chosen = choose(libs)
    totals = Counter()
    skipped = []
    for path, raw, data in libs:
        fmt = detect(raw, data)
        updated = {**data, "entities": [with_image(e, chosen) for e in data["entities"]]}
        if updated == data:
            continue
        if fmt is None:
            skipped.append(path)
            continue
        open(path, "w", encoding="utf-8").write(dump(updated, fmt))
        totals["files"] += 1
    for _, _, data in libraries(root):
        for entity in data["entities"]:
            group = group_of(entity)
            if group:
                totals[group + (" with picture" if entity.get("images") else " without")] += 1
    print(dict(totals))
    if skipped:
        print("Could not keep the formatting of:", *skipped, sep="\n  ")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "systems")
