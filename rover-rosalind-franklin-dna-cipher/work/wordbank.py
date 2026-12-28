"""Word bank for the in-page encoder/decoder: the 60 puzzle words plus extra
B/E/F/J words.  Checks that no two words share the same letters (so every
anagram has exactly one reading in the bank)."""
import collections, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
puzzle = json.load(open(os.path.join(ROOT, 'results', 'solution.json')))['words']
extra = """BALANCE BEACON BLESSING BOUNTIFUL BRAVERY BREAKTHROUGH BRIGHTNESS BUTTERFLY BLUEPRINT BEAUTY
BOULEVARD BUOYANT BLISSFUL BOTANICAL BRILLIANCE BOLDNESS BROADCAST BENCHMARK BEDROCK BIOGRAPHY
ELEGANCE EMPATHY ENCHANTED ENDEAVOR ENLIGHTEN ENORMOUS EQUILIBRIUM ETERNAL EUPHORIA EXCELLENT
EXPEDITION EXPLORER EXTRAORDINARY EARNEST ECLIPSE EMERALD ENCOURAGE ENSEMBLE ESTEEMED EVERGREEN
FABULOUS FAITHFUL FEARLESS FESTIVAL FIREWORKS FLOURISH FORTUNATE FREEDOM FRIENDSHIP FRONTIER
FLAMINGO FOUNDATION FRAGRANCE FREQUENCY FURNITURE FLAWLESS FOREVER FASHIONABLE FEATHER FILAMENT
JAMBOREE JASMINE JAVELIN JIGSAW JOVIAL JOYFUL JUBILEE JUGGLER JUNIPER JURISDICTION
JUSTIFY JUVENILE JOURNALIST JOKINGLY JUBILATION JUNCTURE JOYOUSLY JACKFRUIT JELLYFISH JUMPSTART""".split()
bank = list(dict.fromkeys(puzzle + extra))
assert all(w[0] in 'BEFJ' for w in bank)
byk = collections.defaultdict(list)
for w in bank:
    byk[''.join(sorted(w))].append(w)
clash = {k: v for k, v in byk.items() if len(v) > 1}
assert not clash, clash
print(len(bank), 'words;', collections.Counter(w[0] for w in bank))
json.dump(bank, open(os.path.join(ROOT, 'results', 'wordbank.json'), 'w'))
