"""Ricky McCormick notes: line-by-line transcription with variant readings.

Consensus syntax: [A|B] = uncertain glyph(s), first option preferred;
[#] = scribbled-out blot (no letter). Spaces follow visible gaps only
roughly; the analysis scripts mostly ignore them.

Sources compared:
  mine  = this report, read from the FBI 150 dpi scans (1225x1584)
  wiki  = community transcription used on Wikipedia / zodiackillerciphers notes (2011)
  mtc3  = Dennis Grunert, MysteryTwister C3 challenge PDF (Apr 2011, upd. Jan 2012)
  paste = pastebin Nec7RWvc "Transcription Ricky McCormick note A/B", 29 Mar 2011
"""
import json, re, os

LINES = [
 # page, line, mine (consensus), wiki, mtc3, paste
 (1, 1, "(MND MKNE ARSE-N-S[TA|M]-KNARE) (ALSM)",
        "(MNDMKNEARSE-N-STA-KNARE) (ALSM)", "(MNDMKNEARSE-N-S-M-KNARE) (A(SM))", "(MNDMUNEMRSE-N-STA-UNARE) (AESM)"),
 (1, 2, "[#]TFRNENP[I|T]NSENPBSERCBBNSENPRSEINC",
        "TFRNENPINSENPBSERCBBNSENPRSEINC", "TFRHENPINSENPBSERCBBNSE NPRSE INC", "TFRNENP?NSENPBSERCBBNSENPRSEINC"),
 (1, 3, "PRSE NMRSE [B|D|O]PREHLD WLD NCBE(TFXL[F|E] TCXL NCBE)",
        "PRSE NMRSE BPREHLDCNLDNCBE(TFXLF TCXLNCBE)", "PRSE N MRSE DPRE HLDWLDNCBE(TFXLF TCXL N CBE)", "PRSE NMRSE OPREHLDULDNCBE(TFXLC TCXL NCBE)"),
 (1, 4, "AL-PRPPIT XLYPPIY NCBE M[E|G]KSE W[L|C]D RCBRNSE PRSE",
        "AL-PRPPITXLYPPIYNCBEMEKSEINCDRCBRNSEPRSE", "AL-PRPPIT XLYPPIY N CBE MGKSEWCDRCBRNSEPRSE", "AL-PRPPIT XLYPPIY NCBE MEKSEINCDRCBRNSEPRSE"),
 (1, 5, "WLD RCBRNSE NT [SS|SB]NENTXSE-CRSLE-C[I|L]TRSE WLD NCBE",
        "WLDRCBRNSE NTSBNENTXSE-CRSLE-CITRSEWLDNCBE", "WLDRCBRNSE N T SSHENTXSE-CRSLE-CLTRSEWLDNCBE", "WLD RCCBRNSE NT SSNENTXSE-CRSLE-CLTRSE WLD NCBE"),
 (1, 6, "ALWLD NCBE TSME LRSE RLSE URGLSNE AS N WLD NCBE",
        "ALWLPNCBETSMELRSERLSEURGLSNEASNWLDNCBE", "ALWLDNCBETSME LRSE RLSE URGLSNE AS N WLD N CBE", "ALWCP NCBETSMELRSERLSEURGLSNEASNWLDNCBE"),
 (1, 7, "(NOPFSE NLSRE NCBE) NTE GDDMNSE NCURE RCBRNE",
        "(NOPFSENLSRENCBE)NTEGDDMNSENCURERCBRNE", "(NOPFSE NLSRE NCBE) NTEGDDMNSENCURERCBRNE", "(NOPFSE NLSRE NCBE) NTEGDDMNSENCURERCBRNE"),
 (1, 8, "(TENE TFRNE NCB[R|P]TSE NCBE INC)",
        "(TENETFRNENCBRTSENCBEINC)", "(TENE TFRNE NCBRTSE N CBE INC)", "(TENE TFRNE NCBRTSENCBE INC)"),
 (1, 9, "(FLRSE PRSE [O|D]NDE 71 NCBE)",
        "(FLRSEPRSEDNDE71NCBE)", "(FLRSE PQSE ONDE71 NCBE)", "(FLRSE PQSE ONDE 71 NCBE)"),
 (1, 10, "(CDNSE PRSE [O|D]NSDE 74 NCBE)",
        "(CDNSEPRSEDNSDE74NCBE)", "(CDNSE PRSE ONSDE74 NCBE)", "(CDNSE PQSE ONSDE 74 NCBE)"),
 (1, 11, "(PRTSE PRSE ONREDE 75 NCBE)",
        "(PRTSEPRSEONREDE75NCBE)", "(PRTSE PRSE ON REDE 75 N CBE)", "(PRTSE PRSE ONREDE 75 NCBE)"),
 (1, 12, "(TF N[B|A|Q]CMSP SOLE MRDE LUSE TOTE W[C|L]D N WLD NCBE)",
        "(TFNBCMSPSOLEMRDELUSETOTEWLDNINLDNCBE)", "(TF NQCMSP SOLE MRDE LUSE TOTE WLD N WLDNCBE)", "(TF NBCMSPSOLEMRDELUSE TOTE WLDN WLDNCBE)"),
 (1, 13, "(194 WLD'S NCBE) (TRFXL)",
        "(194WLD'SNCBE)(TRFXL)", "(194 WLD'S NCBE) (TRFXL)", "(194 WLD'S NCBE)(TRFXL)"),
 (2, 1, "AL PNTE GLSE-SE ERTE",
        "ALPNTE GLSE-SE ERTE", "AL PNTE GLSE-SE ERTE", "ALPNTE GLSE - SE RTE"),
 (2, 2, "VLSE MTSE-CTSE-WSE-FRTSE",
        "VLSE MTSE-CTSE-WSE-FRTSE", "VLSE MTSE-CTSE-WSE-FRTSE", "VLSE MTSE-CTSE-WSE-FRTSE"),
 (2, 3, "PNRTRSE ON[P|D]RSE WLD NCBE",
        "PNRTRSEONPRSEWLDNCBE", "PNRTRSE ONDRSEWLD NCBE", "PURTRSEONDRSEWLD NCBE"),
 (2, 4, "NWLD X[L|C]RCMSP NE WLD STS ME XL",
        "NWLDXLRCMSPNEWLDSTSMEXL", "NWLDZLRCMSPNEWLDSTSMEXL", "NWLDLRCMSP NEWLD STS MEXL"),
 (2, 5, "DULMT 6 TUNSE NCBEXL",
        "DULMT6TUNSENCBEXL", "DULMT6TUNSE NCBEXC", "DULMT 6 TUNSE NCBEXE"),
 (2, 6, "(MUNSA[I|R]STEN MUNARSE)",
        "(MUNSARSTENMLNARSE)", "(MUNSAISTENMUNARSE)", "(MUNSAISTEN MU NARSE)"),
 (2, 7, "KLSE-LRSTE-TRSE-TRSE-MKSEN-M[R|K]SE",
        "", "KLSE-LRSTE-TRSE-TRSE-MKSEN-MRSE", "KLSE-LRSTE-TRSE-TRSE-MKSEN-MRSE"),
 (2, 8, "(SAE6NSE SE N M[R|B]SE)",
        "(SAE6NSESENMBSE)", "(SAE6NSE SE NMBSE)", "(SAESNSE SE N MRSE)"),
 (2, 9, "NMNRCBRNSE PTE2PTEWSRCB[R|K]NSE",
        "NMNRCBRNSEPTE2PTEWSRCBRCSE", "NMNRCBRNSEPTE2PTEWSREBKNSE", "NMNRCBRNSEPTE2PTEWSRCBKNSE"),
 (2, 10, "[2|3]6 MLSE 74 SPRKSE 29KENO[B|S]OLE 17[5|3] R[T|7]RSE",
        "26MLSE74SPRKSE29KENOBOLE175RTRSE", "26MLSE74SPRKSE29KENOSOLE173RTRSE", "26 MLSE 74 SPRKSE 29KCNOB,OLE 175 RTRSE"),
 (2, 11, "35 [G|6]LE CLGSE OUNUTKE[D|B]KRSE PSESHLE",
        "35GLECLGSEOUNUTREDKRSEPSESHLE", "356LE CLGSEOUNUTKEDKRSE PSESHLE", "35 GLE CLGSE UUNUTKEBKRSE PSESHLE"),
 (2, 12, "651 MTCSE HTLSE NCUTC TRS NMRE",
        "651MTCSEHTLSENCUTCTRSNMRE", "651MTCSEHTLSENCUTCTRS NMRE", "651 MTCSE HTLSE NCUTC TRQ NMRE"),
 (2, 13, "99.84.5 [Z|2]UNE PLSE NCRSE A[O|D]LTSE NSKSE N[B|R]SE",
        "99.84.BZUNEPLSENCRSEAOLTSENSKSENRSE", "99.84.5 5UNEPLSENCRSEADLTSENSKSENBSE", "99.84.52 UNEPLSEUCRSEAOLTSENSKSENRSE"),
 (2, 14, "NSREONSE P[U|V]TSE W[C|L]D NCBE (3XORL)",
        "NSREONSEPUTSEWLDNCBE(3XARL)", "NSREONSE PVTSEWLDNCBE (3XORL)", "NSREONSE PUTSEWLD NCBE (3 XORL)"),
 (2, 15, "[#]NMSE NRSE IN2 NTRLERCB[R|A]NSE NTSRCR[S|B]NE",
        "ANMSENRSEIN2NTRLERCBRNSENTSRCRBNE", "NMSENRSEIN2NTRLERCBRNSENTSRCRBNE", "DNMSE NRSE 1N2 NTRLERC BANSENTSECRSNE"),
 (2, 16, "LSPNSE NGSPSE MKSE [R|K]BSE NCBE AVXL'R",
        "LSPNSENGSPSEMKSERBSENCBEAUXLR", "LSPNSENGSPSEMKSEKBSEPCBEAVXL'R", "LSPNSENGSPSEMKSERBSGNCBENUXLR"),
 (2, 17, "HMCRE NMRE [N|F]CBE 1/2 MUN[D|P]DLSE",
        "HMCRENMRENCBE 1/2 MUNDDLSE", "HMCRENMREFCBE 1/2MUNDPLSE", "MH CRE NMRE NCBE 1/2 MUNDDLSE"),
 (2, 18, "D-W-M-4 M[P|I]L XDRLX",
        "S-W-M.4MIL XDRLX", "D-W-M-4HIL XDRLX", "D-W-M-4 MPL XDRLX"),
]

NOTES = {
 (1, 1): "Letters after S are overwritten (TA struck into M?); '(ALSM)' at right has a heavily overwritten first glyph and doubled closing paren.",
 (1, 2): "Line opens with a scribbled-out blot. Glyph after NP looks like I with a cross-stroke (I or t).",
 (1, 3): "The glyph before PRE is inked solid (B/D/O). W is written as a lower-case w-like loop throughout.",
 (1, 4): "First P after AL- is written over another letter. M?KSE: second glyph is between E and G.",
 (1, 5): "NE?TXSE: a glyph between NE and TXSE is overwritten (N or R).",
 (1, 8): "Final 'INC)' – C runs into the paren and can look like G/Q.",
 (1, 12): "Glyph after N looks like a cursive a / Q / B.  First 'W?D' has a C-like middle; second is clearly WLD.",
 (1, 13): "TRFXL: T lacks its left arm (looks like J).",
 (2, 1): "L in 'AL' is overwritten.",
 (2, 3): "Glyph after ON is a heavy P/D.",
 (2, 7): "Absent from the Wikipedia/zodiackillerciphers list (that list skipped this line).",
 (2, 9): "End of line sits in a toner smudge.",
 (2, 10): "First digit 2/3; 'NO?OLE' middle glyph B/8/S; 175 vs 173.",
 (2, 11): "'OUNUT': the first glyph is a small o / j-like hook.",
 (2, 13): "'99.84.5' then Z/2: Kravcik read ZUNE PLSE = 'Zune Pulse', but the Zune came out in 2006, seven years after McCormick died.",
 (2, 15): "Line opens with a scribbled-out blot.",
 (2, 16): "Final 'XL'R' has an apostrophe.",
 (2, 18): "Last line, in its own bubble.",
}

ALT_RE = re.compile(r"\[([^\]]*)\]")

def resolve(s, pick=0):
    """Replace [A|B] with option `pick` (or first) and drop [#] blots."""
    def rep(m):
        opts = m.group(1).split("|")
        if opts == ["#"]:
            return ""
        return opts[pick] if pick < len(opts) else opts[0]
    return ALT_RE.sub(rep, s)

def lines(source="mine", pick=0):
    idx = {"mine": 2, "wiki": 3, "mtc3": 4, "paste": 5}[source]
    out = []
    for row in LINES:
        t = row[idx]
        if source == "mine":
            t = resolve(t, pick)
        out.append((row[0], row[1], t))
    return out

def letters(text):
    return re.sub(r"[^A-Z]", "", text.upper())

def all_text(source="mine", page=None, pick=0):
    return "\n".join(t for p, l, t in lines(source, pick) if page is None or p == page)

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = []
    for row in LINES:
        p, l, mine, wiki, mtc3, paste = row
        data.append({"page": p, "line": l, "mine": mine, "resolved": resolve(mine),
                     "wiki": wiki, "mtc3": mtc3, "pastebin": paste,
                     "note": NOTES.get((p, l), "")})
    os.makedirs(os.path.join(here, "..", "data"), exist_ok=True)
    with open(os.path.join(here, "..", "data", "transcription.json"), "w") as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(here, "..", "data", "transcription.txt"), "w") as f:
        for pg in (1, 2):
            f.write(f"# Page {pg} ({'P1 sheet' if pg == 1 else 'NOTES sheet'})\n")
            for d in data:
                if d["page"] == pg:
                    f.write(d["resolved"] + "\n")
            f.write("\n")
    t = all_text()
    print("letters:", len(letters(t)), "chars:", len(t))
