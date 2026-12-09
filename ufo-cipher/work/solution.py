"""Final key and per-word plaintext (shared by the analysis and report builders)."""
KEY={'W':'A','/':'B','K':'C','n':'D','r':'E','1':'E','R':'F','P':'G','^':'H','m':'I','E':'J','S':'K',
     'h':'L','G':'M','l':'N','6':'O','8':'P','7':'R','T':'S','<':'T',')':'U','H':'V','9':'W','t':'X','3':'Y'}
# plaintext for each cipher word, line by line (transcription.txt order)
PLAIN=[['PRESIDENT'],
 ['UFO','EXISTS','AND','JESUS','EXISTED'],
 ['THEREFORE','GOD','IS','REAL','ANY'],
 ['GOVERNMENT','IS','CONTROLLED','BY'],
 ['ALIENS','H','WO','ARE','DEMONS'],
 ['THEN','IN','TWO','YEARSOBAMA','WILL'],
 ['BE','SHOT','IN','THE','HEAD','HE','WILL'],
 ['HEAL','AND','THE','ANTI','H','CRIST'],
 ['WILL','BE','FULFILLED','THE','MIDDLE'],
 ['EAST','WILL','ERUPT','INTO','A'],
 ['MAJOR','WAR','FORGIVE','ME','GOD'],
 ['FOR','WRITING','THIS','YOU','KNOW'],
 ['JESUS','WILL'],
 ['CAN','I','EVER','BE','HAPPY']]
NOTES={(4,1):'lone H: together with the next word (W,O) it spells WHO',
       (4,2):'with the lone H before it: WHO',
       (5,3):'two words written as one: YEARS OBAMA',
       (7,4):'lone H: together with the next word (C,R,I,S,T) it spells CHRIST',
       (7,5):'with the lone H before it: CHRIST (so ANTI + CHRIST = ANTICHRIST)',
       (1,3):'the E here is written with a variant glyph (transcribed "1")',
       (8,4):'2012 transcription read the last glyph as E; it is the L glyph (as in WILL)'}
PLAINTEXT=("PRESIDENT\n"
 "UFO EXISTS AND JESUS EXISTED, THEREFORE GOD IS REAL. ANY GOVERNMENT IS CONTROLLED BY ALIENS WHO ARE DEMONS. "
 "THEN IN TWO YEARS OBAMA WILL BE SHOT IN THE HEAD. HE WILL HEAL AND THE ANTICHRIST WILL BE FULFILLED. "
 "THE MIDDLE EAST WILL ERUPT INTO A MAJOR WAR. FORGIVE ME GOD FOR WRITING THIS. YOU KNOW JESUS WILL. CAN I EVER BE HAPPY")
# how split / merged words are shown in the report
DISPLAY={(4,1):'H → WHO',(4,2):'WO → WHO',(5,3):'YEARS OBAMA',(7,4):'H → CHRIST',(7,5):'CRIST → CHRIST'}
