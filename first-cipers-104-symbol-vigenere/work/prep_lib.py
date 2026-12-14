def items_from_toks(toks):
    out=[]; ws=1
    for t in toks:
        if t=='|': ws=1; continue
        if t=='||': ws=1; out.append(('#',0)); continue
        out.append((t,ws)); ws=0
    return out
def write(out_path, items, P, groups, restart='sent'):
    syms={}; rows=[]; pos=0
    for sym,ws in items:
        if sym=='#':
            if restart=='sent': pos=0
            continue
        g=int(groups[pos%P]); pos+=1
        if sym not in syms: syms[sym]=len(syms)
        rows.append((syms[sym],g,ws))
    G=max(int(c) for c in groups)+1
    with open(out_path,'w') as f:
        f.write(f"{len(rows)} {G}\n"); [f.write(f"{a} {b} {c}\n") for a,b,c in rows]
