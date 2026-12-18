from collections import Counter
CT=open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read()
CT=''.join(ch for ch in CT.lower() if ch.isalpha())
assert len(CT)==286
CC=Counter(CT)
WORDS="""zodiac zodiackiller goldenstate goldenstatekiller goldenstatecill dna dnaevidence genealogy genealogist geneticgenealogy genetic
familytree familytrees deangelo josephdeangelo jamesdeangelo josephjamesdeangelo sacramento citrusheights gedmatch ancestry
database discarded evidence forensic forensics investigators investigator detectives detective identified identify solved
solve coldcase coldcases justice envelope envelopes stamps stamp saliva relatives relative descendants victims steppingstone
thezodiac eastarearapist originalnightstalker visaliaransacker profile cousin cousins suspect suspects arrested arrest
caught sample samples collected secretly cartdoor doorhandle tissue familial thekiller identity perseverance intuition analysis
careful methods hitt parkerhitt zodiaccase thecase dnaprofile cold case killers cipher ciphers paulstine stine""".split()
def fits(w):
    c=Counter(w); return all(CC[ch]>=n for ch,n in c.items())
if __name__=='__main__':
    for w in WORDS:
        c=Counter(w); short={ch:n-CC[ch] for ch,n in c.items() if CC[ch]<n}
        print(f"{w:22s} {'fits' if not short else 'NO  short '+str(short)}")
