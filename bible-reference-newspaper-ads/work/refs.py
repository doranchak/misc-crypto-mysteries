# Structured transcription of the five Morning Post ads (1887-88) as printed in
# Klaus Schmeh's blog images (themselves retyped from Tony Gaffney / "Jean Palmer",
# The Agony Column Codes & Ciphers).  Each reference: (raw text as printed,
# book, chapter, verse spec, note).  verse spec: None = whole chapter,
# list of ints / (a,b) tuples = verses / verse ranges.  Chapter ranges are
# written as separate whole-chapter refs with the same raw text.
#
# Emendations are marked with note starting "EMEND:"; the printed value is kept in raw.
import json, os

ADS = {
 1: dict(date="a Saturday in April 1887 (day not given; probably 9 April = Holy Saturday, or 16 April)",
         paper="The Morning Post (London)",
         text=('GROWING – 1854-5. Easter Week arrived, saw "The Aze full." – Staggered hence – '
               'My request your duty, years ago. Winter evenings. "The Hitchors," lI. Cor., chap. xii., v. 7, 8, 9; '
               'Lam., chap. I, v. 12; chap. iii., v. 1-17 to 28; Psal. Lxix., v. 19, 20; Psal. Lxxi., v. 5; '
               'Rom, chap. ix., v. 13-31; Acts, chap. x., v. 11, v. 29; Rev., chap. ii; Ezek, xix., v. 12, 13, 14; '
               'chap. xLii.; chap. xivii.; Heb., chap. ii., v. 9.'),
         sender="? (\"The Hitchors\"?)", addressee="GROWING"),
 2: dict(date="Saturday, 11 June 1887", paper="The Morning Post (London)",
         text=('I trust you to do all that is goog and honourable. For the rest. Psa. xxxii., 7, 8; Mal. iii., 6. '
               '"Let the Lord do what seemeth Him good." HE makes no mistakes.'),
         sender="(unsigned)", addressee="(none)"),
 3: dict(date="Saturday, 24 December 1887 (Christmas Eve)", paper="The Morning Post (London)",
         text=('STAR. — Isa. ii., 1-5; iv.-vii., 14-16; ix., 1-7; xvi., 5; xi., xxii., xxv., 6-12; xxvii., xxviii., '
               'xxx, to 1xvi. Jer. xxiii., 5-8. Hos. iv., 17. Matt. xxvi., 26-28. Gen. lix., 10. John xviii., 31; '
               'xix., 15. Matt. xxvii., 24-25; xxiii, 37-39. Luke xix., 41- 44; xxiii., 27-31 . Mark xiv., 53-64. '
               'Heb. iv., 15. Isa. liii. Gen. xiv., 18. Psa. cx. Heb. v., i. to xiii. Psa. ii., xxii., lxix., xvi, '
               'xxiv., xiv., lxviii., lxxxix. Cant. Acts i. to iv. Rom. i. to xi. Rev. Exo. xix., 1. Cor. x. Num. '
               'xxiv. Deut. xviii- xxxii. 2 Sam. vii. Job. xii., xix., xxiii. Prov. iii., 30; xiv., 10; xx., 24. '
               '— 1. The Book.'),
         sender="\"1. The Book\" (?)", addressee="STAR"),
 4: dict(date="Saturday, 7 April 1888 (Saturday after Easter)", paper="The Morning Post (London)",
         text=('S. – 10 SNTNCES. — Ps. cxix., 33-48, 89-96. Exod. xix., xx., 1-19. Hos. vi., 4. Isa. i., 18. '
               'Ezek. xxiv., 25-27. II. Peter, iii., 8.9. Rev. ii., 25. Matt. vi., 10: x., 29-42; xi., 16-19; '
               'xvii., 24-27: vii., 6-10; ix., 14-17. Luke x., 38-41, xii., 25-48; vii., 5. Prov. xxv., xv., 32, 33; '
               'xxv., 11-13, 19. Mark iv., 26-33. I. Cor., xv., 33-58. Luke ix., 46-53, 48. Isa. xxviii., 20. '
               'Ezek. xxiv., 3. Matt. xviii., 1-14. Rev. xii. Prov., xxxi., xxv., 11. Isa. xxviii., 9-12, 24, 25, 20, '
               '27, 28, 9-11, 17, 26, 29, 1-29; ix., 22. I. Cor., xv., 27-29. Ps. iv., 4. Isa. vi., xxii., 20-25. '
               'Rev. iii., 6-12. Cantt. viii., 8, 9, ox.o. Rev. xii., 17. Ps. cxx 5-7; cxvi. Isa. lvii., 1-6, 15-21; '
               'lviii., 3-14; xxix., 15-24; xvii., 7, 8; 1xvi., 1, 2, 5-13, 8-12, 1xv., 18-25; xlix., xii.; lx., 8, 13, 18. '
               'Gen. xlix., 10. John xix., 21, 22. Matt. viii., 19, 20; ix., 13. Luke xxii., 31-38. Matt. vii., 6, 9, 10; '
               'xxvi., 28. Mark v., 6-9. Acts xi., 1-10; xvii., 24-31. Gen. iii., 12. Exod. xx., 5, 14. Isa. lvii., 3. '
               'Gsl. iv., 30. Dan., ii., 31-45; viii., 3-20; v., 28; viii., 20-25; vii., 7, 8; ii., 39-45; vii., 7, 8, 11, '
               '9-14, 8; ii., 41-45; vii., 17-28, 24. Rev. xvii., 16-18, 5, Thess., ii., 8. Gen. x., 10 Rev. xvii., xix.; '
               'xiii., 18. Dan. xii. 4, 13. Ps. xiv.; xxii., 1. Job xxxvi., 15-37; xi., 11. Luke ix., 26-27. Rev. i., 9-11. '
               'John i., 1, 2; Rev. xxii., 18, 19, 6-10, 13-17; v., 11-14. James iii. Rom. xii., 18; vii., viii. '
               'Gal iii. to vi. Isa. xlviii., 9-11; ii., 21-23; xi.,6-8, 28-31. Luke xix., 8, 10. — A. STONE ALONE.'),
         sender="A. STONE ALONE", addressee="S."),
 5: dict(date="Saturday, 14 April 1888", paper="The Morning Post (London)",
         text='S. — 1st Cor., 27-29; Cantt. viii., 8, 9; Oxo; Job. xxxiv., 15- 37; xlii.',
         sender="(unsigned; same as ad 4)", addressee="S."),
}

R = []  # (ad, raw, book, ch, verses, note)
def r(ad, raw, book, ch, vs=None, note="", ch2=None):
    R.append(dict(ad=ad, raw=raw, book=book, ch=ch, ch2=ch2, vs=vs, note=note))

# ---- Ad 1 ----
r(1, "lI. Cor., chap. xii., v. 7, 8, 9", "2Co", 12, [7, 8, 9], "'lI.' = II.")
r(1, "Lam., chap. I, v. 12", "Lam", 1, [12])
r(1, "chap. iii., v. 1-17 to 28", "Lam", 3, [(1, 28)], "'1-17 to 28' read as 1-17 and on to 28, i.e. 3:1-28")
r(1, "Psal. Lxix., v. 19, 20", "Psa", 69, [19, 20])
r(1, "Psal. Lxxi., v. 5", "Psa", 71, [5])
r(1, "Rom, chap. ix., v. 13-31", "Rom", 9, [(13, 31)], "possibly '13, 31' (two verses)")
r(1, "Acts, chap. x., v. 11, v. 29", "Act", 10, [11, 29])
r(1, "Rev., chap. ii", "Rev", 2, None)
r(1, "Ezek, xix., v. 12, 13, 14", "Eze", 19, [12, 13, 14])
r(1, "chap. xLii.", "Eze", 42, None)
r(1, "chap. xivii.", "Eze", 47, None, "EMEND: 'xivii' = xlvii (47); l/i confusion (Epikouros)")
r(1, "Heb., chap. ii., v. 9", "Heb", 2, [9])
# ---- Ad 2 ----
r(2, "Psa. xxxii., 7, 8", "Psa", 32, [7, 8])
r(2, "Mal. iii., 6", "Mal", 3, [6])
r(2, "\"Let the Lord do what seemeth Him good.\"", "1Sa", 3, [18], "quotation, not a reference: 1 Sam 3:18 (cf. 2 Sam 10:12, 1 Chr 19:13)")
# ---- Ad 3 ----
r(3, "Isa. ii., 1-5", "Isa", 2, [(1, 5)])
r(3, "iv.-vii., 14-16", "Isa", 4, None, "read as Isa 4 and Isa 7:14-16")
r(3, "iv.-vii., 14-16", "Isa", 7, [(14, 16)])
r(3, "ix., 1-7", "Isa", 9, [(1, 7)])
r(3, "xvi., 5", "Isa", 16, [5])
r(3, "xi.,", "Isa", 11, None)
r(3, "xxii.,", "Isa", 22, None)
r(3, "xxv., 6-12", "Isa", 25, [(6, 12)])
r(3, "xxvii.,", "Isa", 27, None)
r(3, "xxviii.,", "Isa", 28, None)
r(3, "xxx, to 1xvi.", "Isa", 30, None, "Isa 30 to 66 ('1xvi' = lxvi, the last chapter of Isaiah)", ch2=66)
r(3, "Jer. xxiii., 5-8", "Jer", 23, [(5, 8)])
r(3, "Hos. iv., 17", "Hos", 4, [17])
r(3, "Matt. xxvi., 26-28", "Mat", 26, [(26, 28)])
r(3, "Gen. lix., 10", "Gen", 49, [10], "EMEND: 'lix' (59; Genesis has 50 ch.) = xlix (49); ad 4 prints 'Gen. xlix., 10'")
r(3, "John xviii., 31", "Joh", 18, [31])
r(3, "xix., 15", "Joh", 19, [15])
r(3, "Matt. xxvii., 24-25", "Mat", 27, [(24, 25)])
r(3, "xxiii, 37-39", "Mat", 23, [(37, 39)])
r(3, "Luke xix., 41- 44", "Luk", 19, [(41, 44)])
r(3, "xxiii., 27-31", "Luk", 23, [(27, 31)])
r(3, "Mark xiv., 53-64", "Mar", 14, [(53, 64)])
r(3, "Heb. iv., 15", "Heb", 4, [15])
r(3, "Isa. liii.", "Isa", 53, None)
r(3, "Gen. xiv., 18", "Gen", 14, [18])
r(3, "Psa. cx.", "Psa", 110, None)
r(3, "Heb. v.,", "Heb", 5, None, "'Heb. v., i. to xiii.' read as Heb 5 + chapters 1-13 (the whole epistle); alt. Heb 5:1-13")
r(3, "i. to xiii.", "Heb", 1, None, "Hebrews has exactly 13 chapters", ch2=13)
for c in [2, 22, 69, 16, 24, 14, 68, 89]:
    r(3, "Psa. ii., xxii., lxix., xvi, xxiv., xiv., lxviii., lxxxix.", "Psa", c, None,
      "Ps 14 might be a misprint for xlv (45), the classic royal-messianic psalm" if c == 14 else "")
r(3, "Cant.", "Sng", 1, None, "Canticles = Song of Solomon, whole book", ch2=8)
r(3, "Acts i. to iv.", "Act", 1, None, ch2=4)
r(3, "Rom. i. to xi.", "Rom", 1, None, "Romans 1-11 = the doctrinal part, ending with Israel's restoration", ch2=11)
r(3, "Rev.", "Rev", 1, None, "whole book", ch2=22)
r(3, "Exo. xix.,", "Exo", 19, None)
r(3, "1. Cor. x.", "1Co", 10, None, "read as 1 Cor 10 (Israel in the wilderness, 'that Rock was Christ'); alt. Exod 19:1 + Cor. 10")
r(3, "Num. xxiv.", "Num", 24, None)
r(3, "Deut. xviii- xxxii.", "Deu", 18, None, "Deut 18 to 32 (or 18 and 32)", ch2=32)
r(3, "2 Sam. vii.", "2Sa", 7, None)
for c in [12, 19, 23]:
    r(3, "Job. xii., xix., xxiii.", "Job", c, None)
r(3, "Prov. iii., 30", "Pro", 3, [30])
r(3, "xiv., 10", "Pro", 14, [10])
r(3, "xx., 24", "Pro", 20, [24])
# ---- Ad 4 ----
r(4, "Ps. cxix., 33-48, 89-96", "Psa", 119, [(33, 48), (89, 96)], "exactly the stanzas He+Vau and Lamed of Ps 119")
r(4, "Exod. xix.,", "Exo", 19, None)
r(4, "xx., 1-19", "Exo", 20, [(1, 19)], "the Ten Commandments (20:1-17) + 18-19")
r(4, "Hos. vi., 4", "Hos", 6, [4])
r(4, "Isa. i., 18", "Isa", 1, [18])
r(4, "Ezek. xxiv., 25-27", "Eze", 24, [(25, 27)])
r(4, "II. Peter, iii., 8.9", "2Pe", 3, [8, 9])
r(4, "Rev. ii., 25", "Rev", 2, [25])
r(4, "Matt. vi., 10", "Mat", 6, [10])
r(4, "x., 29-42", "Mat", 10, [(29, 42)])
r(4, "xi., 16-19", "Mat", 11, [(16, 19)])
r(4, "xvii., 24-27", "Mat", 17, [(24, 27)])
r(4, "vii., 6-10", "Mat", 7, [(6, 10)])
r(4, "ix., 14-17", "Mat", 9, [(14, 17)])
r(4, "Luke x., 38-41", "Luk", 10, [(38, 41)])
r(4, "xii., 25-48", "Luk", 12, [(25, 48)])
r(4, "vii., 5", "Luk", 7, [5])
r(4, "Prov. xxv.,", "Pro", 25, None)
r(4, "xv., 32, 33", "Pro", 15, [32, 33])
r(4, "xxv., 11-13, 19", "Pro", 25, [(11, 13), 19])
r(4, "Mark iv., 26-33", "Mar", 4, [(26, 33)])
r(4, "I. Cor., xv., 33-58", "1Co", 15, [(33, 58)])
r(4, "Luke ix., 46-53, 48", "Luk", 9, [(46, 53), 48])
r(4, "Isa. xxviii., 20", "Isa", 28, [20])
r(4, "Ezek. xxiv., 3", "Eze", 24, [3])
r(4, "Matt. xviii., 1-14", "Mat", 18, [(1, 14)])
r(4, "Rev. xii.", "Rev", 12, None)
r(4, "Prov., xxxi.,", "Pro", 31, None)
r(4, "xxv., 11", "Pro", 25, [11])
r(4, "Isa. xxviii., 9-12, 24, 25, 20, 27, 28, 9-11, 17, 26, 29, 1-29", "Isa", 28,
  [(9, 12), 24, 25, 20, 27, 28, (9, 11), 17, 26, 29, (1, 29)], "Isa 28 has exactly 29 verses")
r(4, "ix., 22", "Isa", 60, [22], "EMEND: Isa 9 has only 21 verses (KJV); 'ix' probably = lx (60), whose last verse is 22")
r(4, "I. Cor., xv., 27-29", "1Co", 15, [(27, 29)])
r(4, "Ps. iv., 4", "Psa", 4, [4])
r(4, "Isa. vi.,", "Isa", 6, None)
r(4, "xxii., 20-25", "Isa", 22, [(20, 25)])
r(4, "Rev. iii., 6-12", "Rev", 3, [(6, 12)])
r(4, "Cantt. viii., 8, 9, ox.o.", "Sng", 8, [8, 9], "'ox.o.' unexplained (see text)")
r(4, "Rev. xii., 17", "Rev", 12, [17])
r(4, "Ps. cxx 5-7", "Psa", 120, [(5, 7)])
r(4, "cxvi.", "Psa", 116, None)
r(4, "Isa. lvii., 1-6, 15-21", "Isa", 57, [(1, 6), (15, 21)])
r(4, "lviii., 3-14", "Isa", 58, [(3, 14)])
r(4, "xxix., 15-24", "Isa", 29, [(15, 24)])
r(4, "xvii., 7, 8", "Isa", 17, [7, 8])
r(4, "1xvi., 1, 2, 5-13, 8-12", "Isa", 66, [1, 2, (5, 13), (8, 12)], "'1xvi' = lxvi")
r(4, "1xv., 18-25", "Isa", 65, [(18, 25)], "'1xv' = lxv")
r(4, "xlix.,", "Isa", 49, None)
r(4, "xii.;", "Isa", 12, None)
r(4, "lx., 8, 13, 18", "Isa", 60, [8, 13, 18])
r(4, "Gen. xlix., 10", "Gen", 49, [10])
r(4, "John xix., 21, 22", "Joh", 19, [21, 22])
r(4, "Matt. viii., 19, 20", "Mat", 8, [19, 20])
r(4, "ix., 13", "Mat", 9, [13])
r(4, "Luke xxii., 31-38", "Luk", 22, [(31, 38)])
r(4, "Matt. vii., 6, 9, 10", "Mat", 7, [6, 9, 10])
r(4, "xxvi., 28", "Mat", 26, [28])
r(4, "Mark v., 6-9", "Mar", 5, [(6, 9)])
r(4, "Acts xi., 1-10", "Act", 11, [(1, 10)])
r(4, "xvii., 24-31", "Act", 17, [(24, 31)])
r(4, "Gen. iii., 12", "Gen", 3, [12])
r(4, "Exod. xx., 5, 14", "Exo", 20, [5, 14])
r(4, "Isa. lvii., 3", "Isa", 57, [3])
r(4, "Gsl. iv., 30", "Gal", 4, [30], "EMEND: 'Gsl.' = Gal. (Epikouros)")
r(4, "Dan., ii., 31-45", "Dan", 2, [(31, 45)])
r(4, "viii., 3-20", "Dan", 8, [(3, 20)])
r(4, "v., 28", "Dan", 5, [28])
r(4, "viii., 20-25", "Dan", 8, [(20, 25)])
r(4, "vii., 7, 8", "Dan", 7, [7, 8])
r(4, "ii., 39-45", "Dan", 2, [(39, 45)])
r(4, "vii., 7, 8, 11, 9-14, 8", "Dan", 7, [7, 8, 11, (9, 14), 8])
r(4, "ii., 41-45", "Dan", 2, [(41, 45)])
r(4, "vii., 17-28, 24", "Dan", 7, [(17, 28), 24])
r(4, "Rev. xvii., 16-18, 5", "Rev", 17, [(16, 18), 5])
r(4, "Thess., ii., 8", "2Th", 2, [8], "1 Thess 2:8 is also possible; 2 Thess 2:8 ('that Wicked ... whom the Lord shall consume') fits the Daniel/Revelation context")
r(4, "Gen. x., 10", "Gen", 10, [10])
r(4, "Rev. xvii.,", "Rev", 17, None)
r(4, "xix.;", "Rev", 19, None)
r(4, "xiii., 18", "Rev", 13, [18])
r(4, "Dan. xii. 4, 13", "Dan", 12, [4, 13])
r(4, "Ps. xiv.;", "Psa", 14, None)
r(4, "xxii., 1", "Psa", 22, [1])
r(4, "Job xxxvi., 15-37", "Job", 34, [(15, 37)], "EMEND: Job 36 has 33 verses; ad 5 prints 'Job. xxxiv., 15- 37' (Job 34 has exactly 37). Alt.: Job 36:15 to the end of ch. 37")
r(4, "xi., 11", "Job", 11, [11])
r(4, "Luke ix., 26-27", "Luk", 9, [(26, 27)])
r(4, "Rev. i., 9-11", "Rev", 1, [(9, 11)])
r(4, "John i., 1, 2", "Joh", 1, [1, 2])
r(4, "Rev. xxii., 18, 19, 6-10, 13-17", "Rev", 22, [18, 19, (6, 10), (13, 17)])
r(4, "v., 11-14", "Rev", 5, [(11, 14)])
r(4, "James iii.", "Jas", 3, None)
r(4, "Rom. xii., 18", "Rom", 12, [18])
r(4, "vii., viii.", "Rom", 7, None)
r(4, "vii., viii.", "Rom", 8, None)
r(4, "Gal iii. to vi.", "Gal", 3, None, "Galatians has exactly 6 chapters", ch2=6)
r(4, "Isa. xlviii., 9-11", "Isa", 48, [(9, 11)])
r(4, "ii., 21-23", "Isa", 51, [(21, 23)], "EMEND: Isa 2 has 22 verses; 'ii' probably = li (51), whose last verse is 23")
r(4, "xi., 6-8, 28-31", "Isa", 40, [(6, 8), (28, 31)], "EMEND: Isa 11 has 16 verses; 'xi' probably = xl (40): 40:6-8 'All flesh is grass', 40:28-31 'they that wait upon the LORD'")
r(4, "Luke xix., 8, 10", "Luk", 19, [8, 10])
# ---- Ad 5 ----
r(5, "1st Cor., 27-29", "1Co", 15, [(27, 29)], "EMEND: chapter missing; ad 4 has 'I. Cor., xv., 27-29'")
r(5, "Cantt. viii., 8, 9", "Sng", 8, [8, 9])
r(5, "Oxo", None, None, None, "unexplained; also in ad 4 after the same Song 8:8-9 ('ox.o.')")
r(5, "Job. xxxiv., 15- 37", "Job", 34, [(15, 37)])
r(5, "xlii.", "Job", 42, None)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "data", "refs.json")
    json.dump(dict(ads=ADS, refs=R), open(out, "w"), indent=1, ensure_ascii=False)
    print(len(R), "refs written")
