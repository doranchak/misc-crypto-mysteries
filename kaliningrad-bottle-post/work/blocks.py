import ct, re, collections
def sections():
    secs=[[]]
    for lab,w in ct.words():
        secs[-1].append((lab,w))
        if re.search(r'[_=]\.?$',w) or w=="rf'üaf'np.":
            secs.append([])
    return [s for s in secs if s]
def section_letters():
    return [''.join(ct.letters_of(w) for l,w in s) for s in sections()]
