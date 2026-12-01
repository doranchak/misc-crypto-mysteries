"""Letter blocks from the October 2021 "Elon Musk ... .htm" spam campaign.

Each entry: id, source (who posted it, where), date (UTC, from the archive),
attachment name as reported, and the body text with its line breaks.
`pool` marks samples used in the pooled statistics.
"""

SAMPLES = [
    dict(id="q39xko", who="u/FlagelloFolle", where="r/codes", date="2021-10-07",
         url="https://www.reddit.com/r/codes/comments/q39xko/random_email_i_received/",
         attachment="Elon Musk Open II3070 .htm", pool=True, ours=True,
         text="CIFNVGZ NESRP RHANN UTQFXO VJUNJPL\n"
              "OCTSNHF HCATV ZOKWI UVVHLLW UPROE FDLID\n"
              "QAEBV PKPZL AYZZL LUPTD VNAVOVU KHTRX"),
    dict(id="q23zzm", who="u/magikind", where="r/codes", date="2021-10-05",
         url="https://www.reddit.com/r/codes/comments/q23zzm/strange_cypher_in_email/",
         attachment="(an .html file; name not given)", pool=True,
         text="WJNDQ EBWPJJR LOWPPTD OQAYI ZVXBODB\n"
              "KZJRJP VUNOCBP\n"
              "REFLSS IJGVXU RZBSK UWCOBWV GIDQRCS GPNAYE LNKYTTP JBLRUSI"),
    dict(id="q23zzm-c", who="u/unknown_pigeon (comment)", where="r/codes", date="2021-10-06",
         url="https://www.reddit.com/r/codes/comments/q23zzm/strange_cypher_in_email/",
         attachment="(not named; 118 bytes, per the same user in r/ARG)", pool=True,
         text="THBZGIO PIIBRPK LVTOYPU\n"
              "GBSCKVA EGQCQRN GUTBYY TYHTE FJRCTO KRDCUJ TCUZK GFWOCEP\n"
              "JLTCT ISJOPSS WYQSA LVBSF PVPCKU"),
    dict(id="q258m7", who="u/TheSp0nge05 (screenshot)", where="r/Cipher", date="2021-10-05",
         url="https://www.reddit.com/r/Cipher/comments/q258m7/just_received_a_strange_mass_email_that_holds/",
         attachment="Elon Musk Open BI636", pool=True,
         text="DSXWLXK HSQHBSP AIJWWT KWKDX RJTVUT QUAGS SORFID\n"
              "EOFTQLO YYQWTNZ\n"
              "XTADWSL WECQJ QYDSFX"),
    dict(id="q258m7-c", who="u/HidanLT (comment)", where="r/Cipher", date="2021-10",
         url="https://www.reddit.com/r/Cipher/comments/q258m7/just_received_a_strange_mass_email_that_holds/",
         attachment="Elon Musk Page GT3563.htm / Elon Musk Club OU215.htm (two emails, one text quoted)", pool=True,
         text="QFUJD LXHFR YBPUHO SBEKRF IEARIBN\n"
              "AYTEIEA CUXQAER SGGVNPR UCVDNQ\n"
              "SWQLNU JFJDF ZNNRSF ZXDHUB AGIVD PIGQU GLFQGI QYEUSE"),
    dict(id="q292jb", who="u/micahed", where="r/ciphers", date="2021-10-06",
         url="https://www.reddit.com/r/ciphers/comments/q292jb/can_someone_help_me_decode_this/",
         attachment="Elon Musk Info XN3151 .htm", pool=True,
         text="GWEAJS PUPLTL YPVEWQW\n"
              "TCRATHK OUDER TYFGEYC NUFPZYH ECNXN\n"
              "OXPUDE GKPTIBS"),
    dict(id="q2elvp", who="u/heyitzlex", where="r/Decoders", date="2021-10-06",
         url="https://www.reddit.com/r/Decoders/comments/q2elvp/i_got_an_email_with_this_some_htm_file_no_clue/",
         attachment="(an .htm file; name not given)", pool=True,
         text="TJSQZA CCEIAIT VDUAJO AXNBKE OAVCF CGOTBN PSHIR\n"
              "ANBWU VFCDLW GXKQHP IZEJJ\n"
              "VBKUUK GTCKGPY JXDBD"),
    dict(id="q2m7nf", who="u/Starr12", where="r/codes", date="2021-10-06",
         url="https://www.reddit.com/r/codes/comments/q2m7nf/i_received_a_mysterious_email_that_may_contain_a/",
         attachment="Elon Musk Sign Up WS4153.HTM (100 bytes, opened in a VM)", pool=True,
         text="LAHAOP WWUNBGG OWZUO\n"
              "YPXPPWU JLCJGG JPYVYPF DKJESRZ\n"
              "EBAOGA SFETS NFZCF QYZDR TINSZ IUQHRL EWDCWA"),
    dict(id="q2mbpj", who="u/Raizelmaxx", where="r/codes", date="2021-10-06",
         url="https://www.reddit.com/r/codes/comments/q2mbpj/i_have_received_this_through_my_email_along_with/",
         attachment="Elon Musk Register QD252 .htm", pool=True,
         text="CHAWW LXSXGL XJSSPAL TRPVK QSNVBV\n"
              "ULJEPA PELGQFA YFGDIO UOXDG LYGTHN APRODQS\n"
              "NDPOHTJ DVUXQX OJNQQA VWJJYX ZWRWCPG TDDZIQZ ACVYEWV WWCTZY"),
    dict(id="q6ei8l", who="u/AtmosphereSlight7811 (screenshot)", where="r/codes", date="2021-10-12",
         url="https://www.reddit.com/r/codes/comments/q6ei8l/",
         attachment="Elon Musk Project CU46073 .htm", pool=True,
         text="KDDYI LOUTK JHGSS CZAIORJ NZNLA"),
    # Quoted in a joke reply in r/ARG with no source given; fits the template but kept out of the pool.
    dict(id="q29jcv-c", who="u/witchlaunc (joke reply)", where="r/ARG", date="2021-10-06",
         url="https://www.reddit.com/r/ARG/comments/q29jcv/so_i_was_randomly_sent_this_is_it_an_arg_or_is_it/",
         attachment="(none stated)", pool=False,
         text="ZUUEZJO RUAUJY TRDWOQ DZVIK OYWDQZ PXKES JBFUI NYUYQA IIJVL QAWOSOO TIQVGY FGNVPH "
              "LDNBVPV RWFQGNI AJFYYYJ NAKPK"),
]

# Attachments that were opened and decoded by readers (both decode to the same scam host).
ATTACHMENT_DECODES = [
    dict(who="u/Starr12 / u/YefimShifrin", thread="q2m7nf",
         html="<frameset onpageshow=\"document.location.href=window.atob('aHR0cHM6Ly9tdXNrLmJ0Y2RvbmF0dmVyLnNpdGUvPzcxODYxMjgg');\">",
         b64="aHR0cHM6Ly9tdXNrLmJ0Y2RvbmF0dmVyLnNpdGUvPzcxODYxMjgg"),
    dict(who="u/jaymera", thread="q258m7", html=None, b64=None,
         decoded="musk.btcdonatver.site/?1411"),
]

OURS = SAMPLES[0]["text"]

# Other bodies from the same weeks that use different layouts (digits mixed in, short words,
# Russian lures). Used only for the "no M, no 9" fingerprint, not for template statistics.
OTHER_VARIANTS = [
    dict(who="u/SweetPotatoo00, email 1 (screenshot: attachment 'Notarized Power of…')", thread="qbzbcb", date="2021-10-08",
         url="https://www.reddit.com/r/codes/comments/qbzbcb/spam_emails_with_weird_text_in_it_htmlxhtml/",
         text="4Q 70023 RWUT6D 87102 TCYZ2D 56453 WJBL0A 843 YNOJ5A 1610 TPBR3A 3367 WFUX5V 82083 NHHC0W 833 BGGD6R 514 HUOK3O 43507 ZWUA"),
    dict(who="u/SweetPotatoo00, email 2", thread="qbzbcb", date="2021-10",
         url="https://www.reddit.com/r/codes/comments/qbzbcb/spam_emails_with_weird_text_in_it_htmlxhtml/",
         text="7W 4587 KZKH7N 706 SGBL6O 23628 FXFA5P 636 JPUN2J 77007 TZEX7L 37452 HXBD4B 4774 GFQN"),
    dict(who="u/SweetPotatoo00, email 3", thread="qbzbcb", date="2021-10",
         url="https://www.reddit.com/r/codes/comments/qbzbcb/spam_emails_with_weird_text_in_it_htmlxhtml/",
         text="EWNUBQ FTOPAZ CDYR XBV UEKFN FDYE YNBXG ABFAG PYK UIR IUXCZ BEOG CCOEEI HPK BVYTCF"),
    dict(who="u/SweetPotatoo00, email 4 + email 5 subject", thread="qbzbcb", date="2021-10",
         url="https://www.reddit.com/r/codes/comments/qbzbcb/spam_emails_with_weird_text_in_it_htmlxhtml/",
         text="WRR QHDQ GZSVZLO PLAIJYK NWCNY XVY YGD"),
    dict(who="u/sosuperanon, email 1 (subject + body; attachment text 'Быстрый старт - id.3527838')", thread="q5yt1p", date="2021-10-11",
         url="https://www.reddit.com/r/codes/comments/q5yt1p/i_received_2_random_emails_that_were_coded_and_i/",
         text="KQ 1 SR 1517 PJAI 0776 4274 228 851 3527838"),
    dict(who="u/sosuperanon, email 2 (attachment text 'Новая вакансия VBIW')", thread="q5yt1p", date="2021-10-11",
         url="https://www.reddit.com/r/codes/comments/q5yt1p/i_received_2_random_emails_that_were_coded_and_i/",
         text="VAAF ER SD FPR EXVA WFODIWW NAN UUDDBY SQKVI CWWXCL ASDVD IGZLUB ODTPWQS VW JFHSDF AI LXTC FAJOFBA VUKCTI NVWFS GQB OQK VBIW"),
    dict(who="u/Kevin_WWWW (comment)", thread="q2elvp", date="2021-10",
         url="https://www.reddit.com/r/Decoders/comments/q2elvp/i_got_an_email_with_this_some_htm_file_no_clue/",
         text="VFQEW 5FOEBUB 0 GRNGI 1RPTUHQ OBTTSO 1YWPCN 20PREE 4"),
    dict(who="u/Glittering-Isopod88 (comment, spaces removed by poster)", thread="q2m7nf", date="2021-10",
         url="https://www.reddit.com/r/codes/comments/q2m7nf/i_received_a_mysterious_email_that_may_contain_a/",
         text="ZFSXBSYJJSHNKKOUKBHAEDJSQLGEQIPNOYTTCNWCNGOCJVJTEYRCGSLRCNWNWXROFWHWXSDZSAFJWZLVKFAYNEFAYALLNXNYUGVH"),
    dict(who="Attachment codes (II3070, WS4153, QD252, XN3151, CU46073, GT3563, OU215, BI636)", thread="several", date="2021-10",
         url="",
         text="II3070 WS4153 QD252 XN3151 CU46073 GT3563 OU215 BI636"),
    dict(who="Query numbers in the two decoded redirect links (?7186128, ?1411)", thread="q2m7nf, q258m7", date="2021-10",
         url="", text="7186128 1411"),
]
