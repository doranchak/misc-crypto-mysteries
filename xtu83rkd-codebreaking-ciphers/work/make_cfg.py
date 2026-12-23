import json, random
P1 = [["E'","B","Y"],["CX","CB","Q'"],["E'","C'","Q"],["SQ","B","DEL","B","R"],
      ["O","B","TRI","SQ","Z","S","TRI","B","DEL","E'","S","B","TRI","Q","P","SQ","Z"],
      ["V","Z","Q'","CB","Y"],["Y","O","O","O","Y","O","O"],["B","E'","O","TRI"],
      ["F'"],["C'","L","Th"],["E'","S","V"],["II","R","A","V","O"],
      ["TRI","TRI","CX","TRI","Y","Q","TRI","A"],["V","L","SQD"]]
COGI = [["Y","L","B"],["V","L"],["R","CB","Q","Th"],["I","L"],["DEL","L","O"],["I","O","R","F'"],
        ["I","O"],["R'","Th","Z"],["PI","Y","Q","A"],
        ["CX","R'","UT","Th","PI","CX","CB","Y","SQ","CX","PI","TRI","CX","R'","PI","CX","Y"],
        ["SQ","F'","V"],["F'","R'"],["Th","O","Y"],["C'","UT","Y"],["Q'","F'"],["Y"],
        ["PI","CX","CB","Y","Q","CB","A","CB","CB"],["R'","L","V"]]
def rev(ws): return [w[::-1] for w in ws[::-1]]
def nohandle(ws): return [w for w in ws if len(w) < 15]
def plant(ws, seed):
    # control: English text with the same word-length profile, enciphered with a random key
    rnd = random.Random(seed)
    txt = "THE KEY TO THE NEXT PART IS HIDDEN IN THE OLD BOOK ON MY DESK SO LOOK AT THE PAGE WITH THE BLUE MARK AND YOU WILL FIND THE WAY HOME AGAIN WHEN THE SUN GOES DOWN".split()
    lens = [len(w) for w in ws]
    out = []; i = 0
    syms = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"); perm = syms[:]; rnd.shuffle(perm); k = dict(zip(syms, perm))
    letters = ''.join(txt)
    for L in lens:
        out.append([k[c] for c in letters[i:i+L]]); i += L
    return out
cfg = {
 'P1_forward': {'words': P1, 'fixed': {'DEL': 'J', 'SQD': 'Q'}},
 'P1_reversed': {'words': rev(P1), 'fixed': {'DEL': 'J', 'SQD': 'Q'}},
 'P1_forward_nohandle': {'words': nohandle(P1), 'fixed': {'DEL': 'J', 'SQD': 'Q'}},
 'P1_reversed_nohandle': {'words': rev(nohandle(P1)), 'fixed': {'DEL': 'J', 'SQD': 'Q'}},
 'COGI_forward': {'words': COGI, 'fixed': {'DEL': 'J', "R'": 'Q', 'UT': 'Z'}},
 'COGI_reversed': {'words': rev(COGI), 'fixed': {'DEL': 'J', "R'": 'Q', 'UT': 'Z'}},
 'COGI_forward_nohandle': {'words': nohandle(COGI), 'fixed': {'DEL': 'J', "R'": 'Q', 'UT': 'Z'}},
 'CONTROL_plant_P1shape': {'words': plant(nohandle(P1), 3)},
 'CONTROL_plant_COGIshape': {'words': plant(nohandle(COGI), 4)},
}
json.dump(cfg, open('results/monosub_cfg.json', 'w'), ensure_ascii=False, indent=0)
