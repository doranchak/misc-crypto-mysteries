"""Region-by-region transcription of the Châtelard poster (poster_scan.jpg, 1932x2700 px).

Each region: id, group g, name, shape s, glyphs (as written), reading, en, conf, notes,
optional flip (mirror the crop by default) and zh (Chinese font).
Coordinates are image pixels of poster_scan.jpg.
"""

def R(x0, y0, x1, y1):
    return {"t": "rect", "x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}


def P(*pts):
    return {"t": "poly", "pts": [list(p) for p in pts]}


LX0, LX1 = 228, 1722
LAT = [(850, 945), (1050, 1115), (1210, 1300), (1400, 1478), (1580, 1665),
       (1765, 1848), (1945, 2042), (2150, 2240), (2342, 2410)]
RUN = [(945, 1040), (1115, 1205), (1300, 1398), (1478, 1580), (1665, 1765),
       (1848, 1940), (2042, 2142), (2240, 2338), (2410, 2486)]

REG = []


def add(**kw):
    kw.setdefault("notes", "")
    kw.setdefault("conf", "medium")
    REG.append(kw)


# ---------------------------------------------------------------- header
add(id="corner-tl", g="border", name="Top-left corner block", s=R(36, 40, 223, 225),
    glyphs="⋇  ᚹƎ  ᛉ\n♀≡  ᚺ  ♀≡\nᛉ  ᚹƎ  ᛉ", reading="(ornamental)",
    en="No words. A 3×3 block: ᚹƎ marks above and below, a Venus-like sign with three crossbars (♀≡) left and right, and a big H-rune (ᚺ, a ladder with a diagonal) in the centre.",
    conf="low", notes="The same frame of ♀≡ and ᚹƎ cells surrounds all four corners, exactly as on the 2026 sheet; only the centre symbol changes.")
add(id="top-date-L", g="border", name="Top row: date (left)", s=R(223, 40, 690, 83),
    glyphs="2025 ÆPRIΓ · 22", reading="2025 April 22", en="22 April 2025, a Tuesday", conf="high",
    notes="Æ = A, Γ = L. The same date is repeated at the top right.")
add(id="top-sym-L", g="border", name="Top row: symbol group (left)", s=R(223, 83, 690, 182),
    glyphs="B  R  ᚲ↗   ♂", reading="? · ♂",
    en="♂ is the Mars sign, the traditional planet of Tuesday (dies Martis, mardi, Tiw's day). It matches DIENSTAG in the cell below. B R ᚲ↗ is not read.",
    conf="low", notes="The 2026 sheet has the Venus sign ♀ in the same cell, for Friday, next to the group ᛉ Γ ᚢ. So this cell holds the day's planet sign.")
add(id="top-wd-L", g="border", name="Top row: weekday (left)", s=R(223, 182, 690, 225),
    glyphs="ɟI:ÆN̲S‡ÆG", reading="Dienstag", en="Tuesday", conf="high",
    notes="ɟ = D, I: = I, ‡ = T, G drawn like a 6. 22 April 2025 really was a Tuesday.")
add(id="top-orn-1", g="border", name="Top row: ornament cells (centre left)", s=R(690, 40, 730, 225),
    glyphs="ᛉ / ♀≡ / ᛉ", reading="(ornamental)", en="Divider cells.", conf="low")
add(id="top-c1", g="border", name="Top centre, first row", s=R(730, 40, 1200, 83),
    glyphs="N' VD 240300406", reading="N° VD 24 03 00406 (?)",
    en="A reference number. The N with a tick reads like 'N°'. VD is the official abbreviation of the canton of Vaud, which borders Valais, but that may be a coincidence.",
    conf="medium", notes="On the 2026 sheet this cell holds an unread word, GIBUÆUɟɟÆ. Here the writer put a file or case number instead.")
add(id="top-c2", g="border", name="Top centre: 1 + 800 €", s=R(730, 83, 1200, 182),
    glyphs="1 + 800€", reading="1 + 800 €", en="1 + 800 euros (an amount)", conf="high",
    notes="The 2026 sheet has ꞨKÆɟ⊗EN (Schaden, damage) in this cell, and 35000 € in its body text and corner.")
add(id="top-c3", g="border", name="Top centre, third row", s=R(730, 182, 1200, 225),
    glyphs="P 11 . 010 . 00002[9?][overwritten]5651", reading="P11.010.00002…5651",
    en="A long dotted number. Several digits near the end are written over, so it can't be read in full.",
    conf="low", notes="Not investigated further; it looks like an account or file number.")
add(id="top-orn-2", g="border", name="Top row: ornament cells (centre right)", s=R(1200, 40, 1240, 225),
    glyphs="ᛉ / ♀≡ / ⋇", reading="(ornamental)", en="Divider cells.", conf="low")
add(id="top-date-R", g="border", name="Top row: date (right)", s=R(1240, 40, 1720, 83),
    glyphs="2025 · ÆPRIΓ · 22", reading="2025 April 22", en="22 April 2025", conf="high")
add(id="top-sym-R", g="border", name="Top row: symbol group (right)", s=R(1240, 83, 1720, 182),
    glyphs="B  R  ᚲ↗   ⚦", reading="? · Mars sign", en="Repeat of the left group. This Mars sign has an extra stroke through the circle.", conf="low")
add(id="top-wd-R", g="border", name="Top row: weekday (right)", s=R(1240, 182, 1720, 225),
    glyphs="ɟI:ÆN̲S‡ÆG", reading="Dienstag", en="Tuesday", conf="high")
add(id="corner-tr", g="border", name="Top-right corner block", s=R(1720, 40, 1900, 225),
    glyphs="ᛉ  ᚹƎ  ᛉ\n♀≡  ᚺ  ♀≡\nᛉ  ᚹƎ  ⋇", reading="(ornamental)", en="Ornamental block like the top-left one.", conf="low")

# ---------------------------------------------------------------- title
add(id="title-1", g="title", name="Title, word 1", s=P((255, 545), (255, 470), (330, 395), (440, 345), (505, 330), (515, 420), (420, 470), (330, 545)),
    glyphs="ʒWÆI:Γ", reading="ZWEIL (?)",
    en="Unresolved. The letters are Z-W-E-I-L. It could be 'zwei'/'zweite' ('two'/'second') with a stray L, or a garbled 'Schweiz'.",
    conf="low", notes="The same word appears again in bottom row B: UNS⊗ER⊗ER · ʒWÆI:Γ · …")
add(id="title-2", g="title", name="Title: FRÆNꞨ⊗EꞨIN (Französin)", s=R(540, 245, 1025, 385),
    glyphs="FRÆN̲Ꞩ⊗EꞨIN̲", reading="Französin", en="Frenchwoman", conf="medium",
    notes="Ꞩ = Z/S, ⊗E = Ö/E/O. The writer's ⊗E is a general mid-vowel letter. The rune copies give it as ᛖ (e) or ᛟ (o).")
add(id="title-3", g="title", name="Title: ÆUᚠ‡", s=R(1050, 245, 1300, 345),
    glyphs="ÆUᚠ‡", reading="auft = auf", en="on / at", conf="medium",
    notes="The writer adds a T to 'auf' in body line 7 too (ÆÜᚠ‡).")
add(id="title-4", g="title", name="Title, word 4", s=P((1315, 285), (1420, 295), (1560, 365), (1705, 445), (1695, 525), (1560, 475), (1420, 405), (1315, 350)),
    glyphs="K⊗EX‡RÆ‡", reading="KOXTRAT (?) ≈ Kontrakt (?)",
    en="Possibly 'Kontrakt' / French 'contrat' (contract), if X stands for N here. In body line 9 the writer's X is the G/X rune (NÆX‡⊗E = nächste), so this reading is uncertain.",
    conf="low", notes="The whole title would then be roughly '[?] Französin auf Kontrakt' — '[?] Frenchwoman on contract'.")
add(id="script-1", g="script", name="Unknown cursive line 1", s=R(540, 430, 1290, 560),
    glyphs="ψ̆ Y ˀ  p r é n 4 n 4́ g Γ ∝", reading="? (unread)",
    en="Not read. It is a third script: small cursive letters with accents (é, á), a ψ-like sign and a tilde/breve. It ends in g-Γ-∝, which would be G-L-O in the writer's alphabet.",
    conf="low", notes="On the 2026 sheet this space under the title holds the Chinese '结论' paragraph. Here the writer used two lines of an unidentified cursive instead.")
add(id="script-2", g="script", name="Unknown cursive line 2", s=R(460, 590, 1470, 710),
    glyphs="ϙ ſ p u - Δ r s ſ   δ 4̄   n i ) f o < A r ˈ", reading="? (unread)",
    en="Not read. Same cursive. The middle pair δ-∂ might be 'de/da', and the end n-i-f-o-<-A-r is clearer than the rest.",
    conf="low", notes="I tested a plain mirror (it doesn't help) and compared it with Greek, Coptic, Gothic, cursive Hebrew, Georgian and Cyrillic handwriting, without a convincing match.")

# ---------------------------------------------------------------- date box
add(id="box", g="box", name="Date box inside line 3", s=R(402, 1208, 733, 1392),
    glyphs="2 │ SÆP‡ · 09 │ 2\n0 │ ᚹ ᚹ ᚹ ʃ │ 0\n2 │           │ 2\n3 │ SÆMS‡ÆG   │ 3",
    reading="2023 · Sept. 09 · Samstag", en="Saturday 9 September 2023",
    conf="high", notes="The year 2023 runs down both sides. 9 September 2023 was a Saturday: the first day of Zürich's Knabenschiessen weekend (Sat 9 – Mon 11 Sept 2023), the festival named right after the box. The middle row, three P/ᚹ shapes and a hooked J, is not read.")

# ---------------------------------------------------------------- German lines
LATIN = [
    ("WÆN̲N̲ · ʒÜ · ⱵÆB⊗E · ÆN̲RUᚠ⊗EN̲ ·", "Wenn zu habe anrufen", "When [I] have to call", "high",
     "Ⱶ (H) and b carry arrow-shaped ascenders; ʒ (Z) has an arrow-shaped descender. The writer draws every ascender and descender as a little arrow. Æ = E in WENN but A in HABE / ANRUFEN; the rune copy shows which (ᛖ vs ᚨ)."),
    ("ÆN̲ · Ⱶ⊗ERN̲ · ⱧÆN̲ÆRɟ · ΓUɟ⊗EVI·<", "an Herrn Ménard Ludovic", "to Mr Ménard Ludovic", "high",
     "French surname-first order (or 'Ludovic Ménard'). Ⱨ = M, ɟ (here a c with an arrow ascender) = D, Γ = L, < = C. The rune copy gives LUDOWIK."),
    ("Æb · [date box] · KN̲ÆB⊗EN̲SÞIÆß⊗EN̲ · ʒÜ", "ab [Samstag 9. Sept. 2023] Knabenschiessen zu", "from [Saturday 9 Sept 2023], Knabenschiessen, at …", "high",
     "S + Þ (the flag letter) = SCH. The second B is an Eszett: the rune copy has two S runes in its place. Knabenschiessen is Zürich's traditional youth shooting festival (second weekend of September)."),
    ("10Ⱶ28 · SÆG⊗EN̲ · \"J⊗E · N̲ÆÞ · KÆÜᚠ‡ ·", "10h28 sagen: „Jo, nach Kauf(t)", "10:28 — [they] say: \"Yes, after (the) purchase", "medium",
     "'10h28' is the French/Swiss way of writing 10:28. The quote marks open before J⊗E. With ⊗E = O this is 'jo', the Swiss/dialect 'yes'; it could also be 'je'. Þ = CH (nach)."),
    ("K⊗EⱧPR⊗EⱧI·S·S · ɟ⊗ES · FRI·S‡ · ɟRÆ·I ·", "Kompromiss des Frist drei", "compromise of the deadline: three", "high",
     "Here ⊗E = O (KOMPROMISS); the rune copy has ᛟ there. ‡ with an arrow = T, ɟ = D."),
    ("Ⱨ⊗EN̲Æ‡ · ɟIÆ · PÆR'‡ÆI Γ · VÆRɟÆN̲ <", "Monat, die Partei(l) werden(k)", "months; the parties will", "medium",
     "The rune copy also ends PARTEIL and WERDENK, so the trailing Γ (L) and < (K) are deliberate, if unexplained. The writer swaps V and W: VÆRɟÆN = werden."),
    ("ʒ⊗EⱵN̲\" · ÆÜᚠ‡ · FRÆÜ · ℓI · WÆRS‡ÆN̲ɟ ·", "sehn“ — auf(t) Frau Li Verstand (?)", "see.\" — on Mrs Li's understanding (?)", "medium",
     "The quote closes after ʒ⊗EⱵN. That word could be 'sehn' (sehen, see) or 'zehn' (ten); 'die Parteien werden sehen' is natural German. WÆRS‡ÆNɟ is VERSTAND with the W/V swap, perhaps meant as 'einverstanden' (agreed). ℓ (L with a loop) = L."),
    ("WI·Æɟ⊗ERUᚠ · BRIÆᚠ · ⱧÆN̲SÞⱧÆℓ ·", "Wiederruf(s)brief manchmal", "letter of revocation, sometimes", "high",
     "Widerrufsbrief, spelled phonetically. S + Þ in MANSÞMAL = CH (manchmal)."),
    ("ʒÜ · ⱧⱵÆR⊗ER · N̲ÆX‡⊗E · ɟRÆ·I · Ⱨ⊗EN̲Æ‡", "zu mehrere nächste drei Monat", "for several — the next three months", "high",
     "MHERER = mehrere with the H moved. X = the G/X rune (the rune copy has ᚾᛖᚷᛏᛖ), so NÆXTE is the writer's 'nächste'."),
]
RUNES = [
    ("ᚹᛖᚾᚾ · ᛊᚢ · ᚺᚨᛒᛖ · ᚨᚾᚱᚢᚠᛖᚾ", "WENN · ZU · HABE · ANRUFEN", "high", "Read right to left with mirrored runes. Z is written with the S rune ᛊ."),
    ("ᚨᚾ · ᚺᛖᚱᚾ · ᛗᚨᚾᚨᚱᛞ · ᛚᚢᛞᛟᚹᛁᚲ", "AN · HERN · MANARD · LUDOWIK", "medium", "u/ProblemsUnsolved's reading: 'an hern manard Ludowik'."),
    ("ᚨᛒ · ᚲᚾᛖᛒᛖᚾᛊ(ᚦ)ᛁᛖᛊᛊᛖᚾ · ᛊᚢ", "AB · KNEBENS(CH)IESSEN · ZU", "medium", "The rune copy skips the date box. The CH sign is a flagged stave like the Latin Þ. The ß of the Latin line becomes two ᛊ runes."),
    ("10ᚺ28 · ᛊᚨᚷᛖᚾ · ᛃᛖ · ᚾᚨ(ᚦ) · ᚲᚨᚢᚠᛏ", "10H28 · SAGEN · JE/JO · NA(CH) · KAUFT", "medium", "The time is mirrored too: at the right end of the line '10h28' appears as '8SH01'."),
    ("ᚲᛟᛗᛈᚱᛟᛗᛁᛊᛊ · ᛞᛖᛊ · ᚠᚱᛁᛊᛏ · ᛞᚱᚨᛁ", "KOMPROMISS · DES · FRIST · DRAI", "high", "ᛟ (o) where the Latin line has ⊗E."),
    ("ᛗᛟᚾᚨᛏ · ᛞᛁᛖ · ᛈᚨᚱ'ᛏᛖᛁᛚ · ᚹᛖᚱᛞᛖᚾᚲ", "MONAT · DIE · PAR'TEIL · WERDENK", "high", "Even the apostrophe in PAR'TEIL is copied."),
    ("ᛊᛖᚺᚾ · ᚨᚢᚠᛏ · ᚠᚱᚨᚢ · ᛚᛁ · ᚹᛖᚱᛊᛏᚨᚾᛞ", "SEHN · AUFT · FRAU · LI · WERSTAND", "medium", "The ᛚ of LI has the same loop as the Latin ℓ."),
    ("ᚹᛁᛖᛞᛖᚱᚢᚠᛒᚱᛁᛖᚠ · ᛗᚨᚾᛊᚺᛗᚨᛚ", "WIEDERUFBRIEF · MANSHMAL", "high", ""),
    ("ᛊᚢ · ᛗᚺᛖᚱᛖᚱ · ᚾᛖᚷᛏᛖ · ᛞᚱᚨᛁ · ᛗᛟᚾᚨᛏ", "ZU · MHERER · NEGTE · DRAI · MONAT", "high", "u/ProblemsUnsolved's reading: 'zu mherer negte drei monat'."),
]
for i, ((gl, rd, en, cf, nt), (rg, rr, rc, rn), la, ru) in enumerate(zip(LATIN, RUNES, LAT, RUN), 1):
    add(id=f"lat{i}", g="latin", name=f"German line {i}", s=R(LX0, la[0], LX1, la[1]),
        glyphs=gl, reading=rd, en=en, conf=cf, notes=nt)
    add(id=f"run{i}", g="runes", name=f"Rune line {i} (mirror copy of line {i})", s=R(LX0 + 4, ru[0], LX1 - 4, ru[1]), flip=True,
        glyphs="Mirror-image Elder Futhark, written right to left. Un-mirrored: " + rg, reading=rr,
        en=f"The same text as German line {i}.", conf=rc, notes=rn)

# ---------------------------------------------------------------- side columns
add(id="col-farL", g="cols", name="Far-left column", s=R(30, 230, 78, 2486),
    glyphs="Æ U ᚠ R Ɛ [H] ‡ Ɛ R Ⱶ Ɛ Γ ‡ U N̲ G · B Ɛ R U Ⱶ ‡ · Ɛ R Ⱶ/Ⱨ ⊗E G",
    reading="Aufrechterhaltung · beruht · ERHÖG / ERMÖG (?)", en="Maintenance (upholding) · rests (on) · ? (last word unclear)",
    conf="medium", notes="The same text as the far-left column of the 2026 sheet (read there as ƐRⱵ∝GΓ at the end). In this sharper copy the last word looks like Ɛ-R-[Ⱶ or Ⱨ]-⊗E-G, so 'erhöh-' or 'ermög-'.")
add(id="col-zhL", g="lyrics", name="Left Chinese column (song)", s=R(78, 230, 176, 2486), zh=True,
    glyphs="你挑着担 … 迎来日出 … 踏平坎坷 … 一路豪歌向天涯 向天涯", reading="Nǐ tiāozhe dàn …",
    en="Lines from 敢问路在何方 ('Where is the road?'), the theme song of the 1986 'Journey to the West' TV series: the first three lines of verse 1 ('you carry the load, I lead the horse…'), then the last line of verse 2 ('…singing all the way to the ends of the earth', repeated).",
    conf="high", notes="The same song as the left column of the 2026 sheet, but this sheet jumps from verse 1 to the end of verse 2. The first character looks like 仔 rather than 你. The lyrics are copyrighted, so only short fragments are quoted here.")
add(id="col-innL", g="cols", name="Inner-left column", s=R(176, 230, 224, 2486),
    glyphs="Ɛ S · ɟ I: Ɛ · Ⱨ Æ X I: Ⱨ I: S I: Ɛ R U N̲ G · ɟ Ɛ R · K ∝ N̲ ‡ I: N̲ U I:",
    reading="Es · die · Maximisierung · der · Kontinui-", en="It [is] the maximisation of the continui-", conf="high",
    notes="Word for word the same as the 2026 sheet; it continues in the inner-right column.")
add(id="col-innR", g="cols", name="Inner-right column", s=R(1722, 230, 1768, 2486),
    glyphs="‡ Æ ‡ · Ɛ S · ɟ I: Ɛ · Ⱨ Æ X I: Ⱨ I: S I: Ɛ R U N̲ G · ɟ Ɛ R",
    reading="-tät · es · die · Maximisierung · der", en="-ty. It [is] the maximisation of the …", conf="high", notes="Same as the 2026 sheet.")
add(id="col-zhR", g="lyrics", name="Right Chinese column (verse riff)", s=R(1768, 230, 1852, 2486), zh=True,
    glyphs="一番番春秋 一季季冬雨 春去冬来 送走以(一?)天 还是金元明天之(?)蜜甜 风风火火闯大国(?) 秋(?)",
    reading="Yì fānfān chūnqiū, yí jìjì dōng yǔ, chūn qù dōng lái, sòngzǒu yì tiān, háishì jīnyuán míngtiān zhī mìtián, fēngfēng-huǒhuǒ chuǎng dàguó, qiū",
    en="Season upon season, spring and autumn; season after season, winter rain; spring goes, winter comes, seeing off a(nother) day; still the golden … tomorrow is honey-sweet; charging boldly through the great land(?) … autumn(?)",
    conf="low", notes="The writer's own riff. 一番番春秋 echoes the song's 一番番春秋冬夏, and 风风火火闯 is the start of 风风火火闯九州 from 好汉歌, the 1998 'Water Margin' theme. Several characters are uncertain. The 2026 sheet had the rest of the song plus idioms here.")
add(id="col-farR", g="cols", name="Far-right column", s=R(1852, 230, 1900, 2486),
    glyphs="K ∝ N̲ ‡ I: N̲ U I: ‡ Æ ‡ · ɟ Ɛ R · S Ɛ [H] Ɛ · Ꞩ U · Ɛ R R Ɛ I [H] Ɛ",
    reading="Kontinuität · der · Sache · zu · erreiche(n)", en="… continuity of the matter, to achieve.", conf="high",
    notes="Together: 'Es [ist] die Maximisierung der Kontinuität, es [ist] die Maximisierung der Kontinuität der Sache zu erreichen' — 'It is the maximisation of continuity; it is to achieve the maximisation of the continuity of the matter.' Identical on both sheets.")

# ---------------------------------------------------------------- bottom rows
add(id="bot-A", g="bottom", name="Bottom row A (thin)", s=R(224, 2487, 1722, 2530),
    glyphs="Λ · ʒƐI: · ƐS · ÆUᚠ · PƐRS∝N̲ΓI:[H]ƐR · ∝ · ɟƐR · I:ɟƐÆΓ(?) · VI:‡(?) · ꞨU",
    reading="… sei es auf persönlicher o[der] der ideal(?) … zu", en="… be it on a personal or the ideal(?) [level] … to …",
    conf="low", notes="The same formula as row A of the 2026 sheet. 'sei es auf persönlicher oder …' is normal German. The end of the row is still unclear.")
add(id="bot-B", g="bottom", name="Bottom row B (large letters)", s=R(224, 2530, 1722, 2621),
    glyphs="UN̲S⊗ER⊗ER · ʒWÆI:Γ · PRÆS⊗EꞨ⊗ERIN̲ ·", reading="unserer · ZWEIL(?) · PRÄS…ERIN(?)",
    en="'of our …' + the title word ʒWÆIΓ + a feminine noun in -erin/-in. 'Präsidentin', 'Professorin' or a garbled 'Französin' are guesses; the letters say P-R-Ä-S-Ö-Z-Ö-R-I-N.",
    conf="low", notes="This is the only part of the frame that changes from sheet to sheet. On the 2026 sheet it reads ÆUK · ɟÆN · SPÆ<K‡ÆKU'ΓÆR · UNFÆΓ (auch den spektakulären Unfall).")
add(id="bot-C", g="bottom", name="Bottom row C (thin)", s=R(224, 2621, 1722, 2664),
    glyphs="ƐΓΓƐR · XI: · WƐÆU · ɟƐR · ⱵI:ΓI:Ꞩ · ʒ⊗EWI:Ɛ ·", reading="eller · xi · weau · der · hilis · sowie (?)",
    en="Unresolved, apart from '… der … sowie' ('… the … as well as').", conf="low",
    notes="The same formula as row C of the 2026 sheet, which was read there as ƐΓΓƐR · ‡I: · WƐÆU · ɟƐR · KI:ΓI:S · ʒ⊗EWI:Ɛ. This sharper copy shows X (not ‡) in word 2 and a barred-H (not K) at the start of word 5.")
add(id="corner-bl", g="bottom", name="Bottom-left corner block", s=R(36, 2487, 224, 2664),
    glyphs="ᛉ ᚹƎ ᛉ\n♀≡ ϟ ♀≡\nᛉ ᚹƎ ᛉ", reading="(ornamental)", en="Ornamental block with a zig-zag ϟ / Z in the centre, as on the 2026 sheet.", conf="low")
add(id="corner-br", g="bottom", name="Bottom-right corner block", s=R(1722, 2487, 1900, 2664),
    glyphs="ᛉ ᚹƎ ᛉ\n♀≡ ◇| ♀≡\nᛉ ᚹƎ ᛉ", reading="(ornamental)", en="Ornamental block with a diamond on a staff (like ᛜ on a stem) in the centre, as on the 2026 sheet.", conf="low")

ORDER = (["corner-tl", "top-date-L", "top-sym-L", "top-wd-L", "top-orn-1", "top-c1", "top-c2", "top-c3", "top-orn-2",
          "top-date-R", "top-sym-R", "top-wd-R", "corner-tr", "title-1", "title-2", "title-3", "title-4", "script-1", "script-2"]
         + [x for i in range(1, 10) for x in ([f"lat{i}", f"run{i}"] + (["box"] if i == 3 else []))]
         + ["col-farL", "col-innL", "col-innR", "col-farR", "col-zhL", "col-zhR", "bot-A", "bot-B", "bot-C", "corner-bl", "corner-br"])
assert sorted(ORDER) == sorted(r["id"] for r in REG), set(ORDER) ^ {r["id"] for r in REG}
REG.sort(key=lambda r: ORDER.index(r["id"]))
