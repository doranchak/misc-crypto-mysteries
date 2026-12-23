# Master transcription of the note (one string per written line).
LINES = [
 "НДФВ ДЪЕ ПСЭЛКЙ",
 "Ъ ЁЭЕЭЙСЧЩТК ТЦЧВК",
 "АРЦНТЙСЩ; ТКБЩЕГЩ-",
 "ШРОУ ВЭЩЕ ФАДЦ,",
 "РБШ ЙЯЭМФП ТЬУ",
 "ЩАХБИСШЛ, ЩДП",
 "МИЭ ЩЦЩЬЁЧ",
 "КГРЦСЬОУ: ЗДФ",
 "АРЩЁХРЯЙУЖ Ъ",
 "ИШННЕМУАЬКБЯ",
 "ТФТДГТ!",
]
# What I read from the photo before any decryption (5 misreadings), used for the blind solve.
FIRST_READING = [
 "НДФВ ДЪС ПСЭЛКЙ","Ъ ЁЭВЭЙСЧЩТК ТЦЧВК,","ПРЦНТЙСЩ; ТКБЩЕГЩ-","ШРОУ ВЭЩЕ ФПДЦ,","РБШ ЙЯЭНФП ТЬУ",
 "ЩАХБИСШЛ, ЩДП","МИЭ ЩЦЩЬЁЧ","КГРЦСЬОУ: ЗДФ","АРЩЁХРЯЙУЖ Ъ","ИШННЕМУАЬКБЯ","ТФТДГТ!"]
A33="АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
import os
if os.environ.get("FIRST"): LINES=FIRST_READING
TEXT="\n".join(LINES)
CT="".join(c for c in TEXT if c in A33)
