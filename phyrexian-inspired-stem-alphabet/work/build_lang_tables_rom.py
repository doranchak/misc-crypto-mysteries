# romanize()/letters() shared with build_lang_tables.py (copied so they can be imported without running the builder).
import re
from unidecode import unidecode

def romanize(code, text):
    if code == 'jpn':
        import pykakasi
        kk = romanize.kk = getattr(romanize, 'kk', None) or pykakasi.kakasi()
        out = []
        for it in kk.convert(text):
            h = it['hepburn']
            if it['orig'] == 'は': h = 'wa'
            if it['orig'] == 'へ': h = 'e'
            out.append(h)
        return ' '.join(out)
    if code in ('cmn', 'yue'):
        from pypinyin import lazy_pinyin
        return ' '.join(lazy_pinyin(text))
    if code in ('hin', 'mar', 'ben', 'tam', 'tel'):
        from indic_transliteration import sanscript
        src = {'hin': sanscript.DEVANAGARI, 'mar': sanscript.DEVANAGARI, 'ben': sanscript.BENGALI,
               'tam': sanscript.TAMIL, 'tel': sanscript.TELUGU}[code]
        return unidecode(sanscript.transliterate(text, src, sanscript.IAST))
    return unidecode(text)

def letters(s):
    return re.sub('[^a-z]', '', s.lower())

