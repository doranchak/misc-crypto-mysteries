"""Front-of-card names for Allen & Ginter 2006-2015 base cards 1-350.

2006-2008 fronts print the full name; 2009-2015 fronts print the surname only
(checked on COMC scans: "MICKEY MANTLE." 2006-08 vs "MANTLE.", "STRASBURG",
"SALE.", "CHEN", "RENDON.", "RODRIGUEZ.", "BALBOA." 2009-15).  Things, places
and one-name / stage-name subjects print their whole title.

Pipeline: checklist name (baseballcardpedia, typos fixed from the other two
checklists) -> printed front text -> letters A-Z used by the methods.
"""
import json, re, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RAW = json.loads((HERE / "results" / "checklists_raw.json").read_text())

# Checklist spelling fixes: baseballcardpedia typo -> name confirmed by
# cardboardconnection (cc) and/or sportscardchecklist (scc).
FIXES = {
    (2006, 270): "Nap Lajoie",          # bcp "Napolean Lajoie"; cc "Nap Lajoie"
    (2006, 274): "Bill Skowron",        # bcp "Moose Skowron"; cc "Bill Skowron"
    (2008, 44): "Adam Wainwright",
    (2008, 95): "Garrett Atkins",
    (2008, 237): "Zack Greinke",
    (2010, 159): "Denard Span",         # bcp "Denardan"
    (2010, 216): "Jordin Sparks",       # bcp "Jordinarks"
    (2010, 276): "Dan Runzler",
    (2011, 11): "Marc Forgione",        # bcp "Ma Fargione"
    (2011, 15): "Diana Taurasi",
    (2011, 17): "Jonathan Papelbon",
    (2011, 77): "Rafael Furcal",        # bcp "Rafael Fual"
    (2011, 92): "Michael Pineda",
    (2011, 101): "Peter Bourjos",
    (2011, 107): "L.L. Zamenhof",
    (2011, 112): "Timothy Shieff",
    (2011, 115): "Shin-Soo Choo",
    (2011, 194): "Rick Porcello",
    (2011, 205): "Kendrys Morales",
    (2011, 208): "Marco Scutaro",
    (2011, 217): "Shaun Marcum",
    (2012, 51): "Don Denkinger",
    (2012, 66): "Yadier Molina",
    (2013, 6): "Chanel Iman",
    (2013, 130): "Pele",
    (2013, 206): "Tony Perez",          # bcp "Tony P?rez"
    (2009, 108): "Alamo",               # bcp "The Alamo"; scc "Alamo" (front: ALAMO)
}

# 2009-2015 cards whose front prints the whole title, not a surname.
TITLES = {
    2009: {79, 96, 100, 209, 220, 289, 310},   # Electron, Geronimo, Ichiro, St. Patrick's Cathedral, Suez Canal, Milky Way, Old Faithful
    2010: {20, 22, 68, 130, 149, 152, 185, 271, 286},  # Sacagawea, Lucy, Betelgeuse, Area 51, Ichiro, The Parthenon, X-Rays, King Tut, Revolving Door
    2011: {250, 272},                              # Ichiro, Wee Man
    2012: {229, 278},                              # Ichiro, Fatal1ty
    2013: {21, 130, 136, 234, 267},                # Byamba, Pele, Panama Canal, Death Valley, Grand Central Terminal
    2014: {23, 153, 302, 341},                     # Snoop Lion, The Iron Sheik, Polar Vortex, Barbed Wire
    2015: {24, 112, 223, 225, 293, 297, 302},      # Appomattox Court House, Buck 65, Incredibeard, Thunderlips, Philae Probe, Magna Carta, Fall of the Berlin Wall
}

# Cards whose printed wording I could not confirm: alternatives (first = default).
# work/sensitivity.py checks that none of the choices changes the message.
UNCERTAIN = {
    (2006, 45): ["Danny Haren", "Dan Haren"],
    (2006, 316): ["Adrian C. Anson", "Adrian Anson", "Cap Anson"],
    (2006, 317): ["John M. Ward", "John Ward", "Monte Ward"],
    (2006, 319): ["Capt. Jack Glasscock", "Captain Jack Glasscock", "Jack Glasscock"],
    (2006, 326): ["Chester A. Arthur", "Chester Arthur"],
    (2006, 330): ["Benjamin Harrison", "Ben Harrison"],
    (2006, 333): ["Chancellor Otto Von Bismarck", "Otto Von Bismarck"],
    (2006, 334): ["Kaiser Wilhelm", "Kaiser Wilhelm II"],
    (2006, 336): ["Pope Leo", "Pope Leo XIII"],
    (2007, 48): ["Gary Matthews, Jr.", "Gary Matthews"],
    (2007, 68): ["Joe B. Scott", "Joe Scott"],
    (2008, 189): ["Rampage Jackson", "Quinton Rampage Jackson"],
    (2008, 250): ["Ichiro", "Ichiro Suzuki"],
    (2008, 283): ["Andrew William Ocean Litz", "Andrew Litz"],
    (2009, 83): ["van Beethoven", "Beethoven"],
    (2009, 228): ["Simpson", "Bunker", "Will Simpson", "Archie Bunker"],
    (2009, 238): ["Van Gogh", "Gogh"],
    (2009, 259): ["Bonaparte", "Napoleon", "Napoleon Bonaparte"],
    (2010, 78): ["da Vinci", "Vinci", "Leonardo", "Leonardo da Vinci"],
    (2010, 110): ["Holmes", "Sherlock Holmes"],
    (2010, 116): ["Galilei", "Galileo", "Galileo Galilei"],
    (2010, 193): ["Hoard", "Rory/Tony Hoard"],
    (2010, 264): ["Nemo", "Captain Nemo"],
    (2011, 147): ["Bush", "George W. Bush"],
    (2011, 293): ["Prince William/Kate Middleton", "Middleton", "William/Middleton"],
    (2013, 217): ["Pope Francis", "Francis", "Pope Francis I"],
    (2014, 70): ["Andrews", "Dr. James Andrews"],
    (2014, 88): ["Cody", "Buffalo Bill Cody", "Buffalo Bill"],
    (2014, 100): ["Queen Victoria", "Victoria"],
    (2015, 56): ["Creed", "Apollo Creed"],
    (2015, 102): ["Lang", "Clubber Lang"],
    (2015, 229): ["Drago", "Ivan Drago"],
}
CHOICE = {}   # (year, num) -> index into UNCERTAIN list; default 0

SUFFIX = {"JR", "SR", "II", "III", "IV"}
PARTICLES = {"VAN", "VON", "DE", "DEL", "LA", "LE", "DA", "DI"}
KEEP_SUFFIX = [True]   # 2009+ fronts: keep "Jr."/"Sr." after the surname?

def clean(name):
    name = name.replace('"', ' ')
    for _ in range(2):
        name = re.sub(r'\s+(SP|RC|\(RC\)|MGR|CO)(?=\s|$)', '', name)
    name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', name).strip()

def letters(s):
    return re.sub(r'[^A-Za-z]', '', s).upper()

def surname(full):
    toks = full.replace(",", " ").split()
    if len(toks) == 1:
        return toks[0]
    suf = []
    while len(toks) > 1 and letters(toks[-1]) in SUFFIX:
        suf.insert(0, toks.pop())
    sn = [toks.pop()]
    while len(toks) > 1 and letters(toks[-1]) in PARTICLES:
        sn.insert(0, toks.pop())
    if not KEEP_SUFFIX[0]:
        suf = []
    return " ".join(sn + suf)

def checklist_name(year, num):
    if (year, num) in FIXES:
        return FIXES[(year, num)]
    rec = RAW[str(year)][str(num)]
    return clean(rec["bcp"] or rec["cc"])

def front(year, num):
    key = (year, num)
    if key in UNCERTAIN:
        return UNCERTAIN[key][CHOICE.get(key, 0)]
    full = checklist_name(year, num)
    if year <= 2008 or num in TITLES.get(year, ()):
        return full
    return surname(full)

def table():
    return {y: {n: front(y, n) for n in range(1, 351)} for y in range(2006, 2016)}

if __name__ == "__main__":
    for y in range(2006, 2016):
        print(y, [front(y, n) for n in (1, 2, 3, 27, 350)])
