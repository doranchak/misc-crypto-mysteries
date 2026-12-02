"""Token-by-token reading of the notebook.

Class codes
  W  ordinary English spelling
  P  phonetic / invented spelling of an English word (gloss given, confident)
  U  probably a word attempt, but the gloss is a guess
  S  letter string: letters with no word behind them (Gentry's "precommunicative" writing)
Confidence for P/U glosses: 3 = high, 2 = medium, 1 = guess.
"""
R = [
 # 1
 [("VEE","U","we?",1),("LOFT","U","love?",1),("MOLLONOE","S"),("OLTOVNOEE","S")],
 # 2
 [("PHOENIX","W","Phoenix",3),("KOBAXTI","S"),("AOENIXI","S"),("PKOVSXI","S"),("FOEMOO","S")],
 # 3
 [("VEH","U","we?",1),("OTP","S"),("A","W","a",3),("BBE","P","baby",2),("VT","P","with",2),("ETS","P","its",2),
  ("MOM","W","mom",3),("GOA","U","goat? / go?",1),("HA","P","has / had",2),("A","W","a",3),("CAT","W","cat",3),("VEHL","U","whale? / well?",1)],
 # 4
 [("I","W","I",3),("SNCOP","S"),("NSIIX","S"),("HM","S"),("TOPSLN","S"),("TENI","S")],
 # 5
 [("SEN","S"),("JXNRHT","S"),("A","S"),("A","S"),("JXNRHT","S"),("SEN","S")],
 # 6
 [("BENIXAO","S"),("TOPHNT","S"),("GOTISDMX","S")],
 # 7
 [("PXHNOE","S"),("ANBBA","S"),("OXSIMV","S"),("TCOPX","S"),("AVABB","S"),("VXOYMV","S")],
 # 8
 [("AET","S"),("PAKONE","S"),("I","S"),("I","S"),("AET","S"),("PAKONE","S"),("MVH","S"),("TOKXSH","S"),("II","S")],
 # 9
 [("FTE","U","the?",1),("TON","U","tree? / town?",1),("WS","P","was",2),("A","W","a",3),("HEP","U","help? / happy?",1),
  ("WT","P","with",2),("NO","W","no",2),("LEFS","P","leaves (“leafs”)",2),("SKT","U","skate? / skirt?",1),
  ("TENUS","U","tennis?",1),("A","W","a / I?",1),("LE","U","love? (LE UV)",1),("UV","U","love? (LE UV)",1),("M","U","my?",1),
  ("FRAS","U","friends?",1),("NOELEVSPXH","S")],
 # 10
 [("TEN","U","ten / then?",1),("HPXOETPHKV","S")],
 # 11
 [("A","W","a",3),("FEH","P","fish",2),("ES","P","is",2),("SONM","P","swim(ming)",2),("THE","U","the / then?",1),("NO","U","in? / on?",1),
  ("TH","P","the",2),("WODR","P","water",3)],
 # 12
 [("GVTH","U","?",0),("UK","U","look? / us?",1),("A","W","a",3),("MOM","W","mom",3),("END","P","and",3),("A","W","a",3),
  ("BEY","P","baby",2),("POE","U","pony? / pig?",1)],
 # 13
 [("THOE","U","the? / those?",1),("VVNKONPHT","S")],
 # 14
 [("THHPKH","S"),("YKZ","S")],
 # 15
 [("H","S")],
 # 16
 [("I","W","I",3),("UUXANKO","S"),("AOTPT","S"),("I","W","I",2),("VOAPM","S"),("FOE","U","for?",1),("WXYSFN","S"),("PAS","U","pass?",1),("BITVON","S")],
 # 17
 [("THE","W","the",3),("BOK","P","duck (b/d reversed: DOK)",3),("GOS","P","goes",3),("KOAK","P","quack",3),("KOAK","P","quack",3)],
 # 18
 [("KOPUNCAB","S"),("XOKNIX","S"),("ROKOHGJ","S"),("MDK","S"),("ABYOXOKIXPV","S"),("OKR","S"),("AMKBSUWKOX","S")],
 # 19
 [("MY","W","my",3),("OVYKD","S"),("PPI","U","puppy?",1),("VH","S"),("RVDHXB","S")],
 # 20
 [("I","W","I",3),("WILL","W","will",3),("FOC","P","follow",3),("DRROKS","P","directions",3),("INS","P","and",2),
  ("I","W","I",3),("WILL","W","will",3),("KEP","P","keep",3),("MIY","P","my",3),("HWS","P","hands",3),("FET","P","feet",3),
  ("EID","P","and",3),("ORGKS","P","objects (OBGKS, B read as R?)",3),("TO","W","to",3),("MI","P","me (myself)",3)],
 # 21
 [("THOV","U","?",0)],
 # 22
 [("I","W","I",3),("AM","W","am",3),("GOING","W","going",3),("TO","W","to",3),("HELP","W","help",3),("WIT","P","with",3),
  ("THE","W","the",3),("LIYN","P","lion (or line)",2)],
 # 23
 [("KOTR","S"),("RKOL","S"),("BOKV","S")],
 # 24
 [("I","W","I",3),("DONT","W","don't",3),("LIKE","W","like",3),("LELE","U","jelly? (J read as L?) / a name",1),("BENSE","P","beans",2),("T","U","(unfinished)",0)],
]
SENT_GLOSS = {
 1: ("letters", "(we love …?) + letter strings"),
 2: ("letters", "PHOENIX, then strings built from its letters"),
 3: ("partial", "… a baby with its mom … has a cat …"),
 11:("read", "A fish is swim(ming) … the water."),
 12:("partial", "… a mom and a baby …"),
 17:("read", "The duck goes quack quack."),
 20:("read", "I will follow directions and I will keep my hands, feet and objects to me(myself)."),
 22:("read", "I am going to help with the lion (line?)."),
 24:("read", "I don't like jelly(?) beans …"),
 9: ("partial", "… was a … with no leaves …"),
 19:("partial", "My … (puppy?) …"),
}
