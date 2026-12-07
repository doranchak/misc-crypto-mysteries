"""Data for the report: line geometry, literal decodes, reading text, translation, key notes."""

# line label -> (x0, x1, y_centre) in original-scan pixels (2478 x 3501)
GEOM = {
    'L01': (60, 2440, 371), 'L02': (60, 2440, 484), 'L03': (60, 2440, 603), 'L04': (60, 2440, 712),
    'L05': (60, 2440, 835), 'L06': (60, 2440, 955), 'L07': (60, 2440, 1073), 'L08': (60, 1000, 1163),
    'L09': (60, 2440, 1299), 'L10': (60, 2100, 1416), 'L11': (60, 2440, 1654), 'L12': (60, 2470, 1762),
    'L13': (60, 2300, 1890), 'L14': (330, 2000, 2007), 'L15': (60, 2300, 2120), 'L16': (60, 2420, 2241),
    'L17': (60, 930, 2347), 'L17b': (930, 2478, 2357), 'L18': (60, 2420, 2464), 'L19': (240, 2440, 2592),
    'L20': (60, 2440, 2706), 'L21': (60, 2300, 2826), 'L22': (60, 2100, 2941), 'L23': (450, 900, 3168),
}

# Literal reading of each manuscript line, as the writer spelled it.
# The shared б/п glyph is resolved from context; [..] = letters lost at the scan edge.
LITERAL = {
    'L01': 'когда-то луна сидела на веранде',
    'L02': 'окруженая желтыми головками эпифилума',
    'L03': 'разодетыми в плать из белых лепестков.',
    'L04': 'напротив не шло утомленое солнце.',
    'L05': 'но скиптр его шумел как и всегда и радость била',
    'L06': 'из него будоража сон луны. фастхедеры тонкие',
    'L07': 'ветки лежали на солнце как плащ. на луне',
    'L08': 'лежали звезды.',
    'L09': 'раздраженая резким светом луна не сдержала',
    'L10': 'свой холодный язык и бросила солнцу:',
    'L11': 'вечно дурешь и несешься ты солнце но никогда',
    'L12': 'тебе не увидеть настоящей красоты. иза собственого жар[а.]',
    'L13': 'обречен на печаль. красота звезд тебе недоступна.',
    'L14': 'но раскаленый радушно ей ответил:',
    'L15': 'ошибается соная луна. видно ты слишком быстро',
    'L16': 'проснулась и мудрость не поспела вернуться за тобой',
    'L17': 'из туманости снов.',
    'L17b': 'я никога не печален особео когд[а]',
    'L18': 'уставший иду к вечернему краю и не скипетр тому',
    'L19': 'причиной. каждый вечер моя усталость разбивается',
    'L20': 'как сердце ведьмы влюбленой в короля ибо я опять',
    'L21': 'грею тебя. спящую красоту этого старого мира которой',
    'L22': 'не будет конца. уж это я ?адал сих земель',
    'L23': 'тебе',
}

LINE_NOTES = {
    'L01': 'Opening: "Когда-то" (once upon a time). The decorative German heading above it is not part of the cipher.',
    'L02': '"эпифилума" = эпифиллума (Epiphyllum). The writer usually writes double letters once (окруженая, утомленое, соная, туманости).',
    'L03': '"плать" has no final я; probably платья.',
    'L04': '"не" is probably неё ("напротив неё шло…").',
    'L06': '"фастхедеры" = fatshedera (×Fatshedera lizei, a cross of Fatsia and Hedera/ivy); the glyphs read с-т, not т-с.',
    'L07': 'щ = the ш glyph with a base stroke and tick.',
    'L11': '"дурешь" = дуреешь (double е written once).',
    'L12': '"иза" = из-за (written изза, double letter once). The line runs off the right edge after "жар".',
    'L15': 'One glyph in "ошибается" was first read as ш; the word needs т (marked ! in the transcription).',
    'L17b': 'Written upside down. Each glyph is rotated 180° but the words run in the page\'s normal left-to-right order. "никога" = никогда, "особео" = особенно; the end is cut off at the scan edge.',
    'L18': 'The first nine words are written right-to-left (word order and letter order reversed). Read from the right end: "уставший иду к вечернему краю, и не скипетр тому" + L19 "причиной."',
    'L20': 'сердце starts with с; I first read the look-alike т glyph (marked !). "ведьмы" and "влюбленой" were first split at wrong places.',
    'L21': 'First glyph is faint/cut; "грею" fits. "спящую": щ glyph assumed.',
    'L22': '"Уж" starts with a large capital У. The next-to-last word begins with a large U-shaped capital with a filled box (not seen elsewhere), followed by а-д-а-л: "?адал сих земель" (the ? of these lands) is unread.',
    'L23': 'Closing word "тебе" (to you), set apart like a dedication.',
}

READING_RU = [
    'Когда-то Луна сидела на веранде, окружённая жёлтыми головками эпифиллума, разодетыми в платья из белых лепестков. Напротив не[ё] шло утомлённое Солнце, но скипетр его шумел, как и всегда, и радость била из него, будоража сон Луны. Фатсхедеры тонкие ветки лежали на Солнце, как плащ. На Луне лежали звёзды.',
    'Раздражённая резким светом, Луна не сдержала свой холодный язык и бросила Солнцу: «Вечно дуреешь и несёшься ты, Солнце, но никогда тебе не увидеть настоящей красоты. Из-за собственного жара обречён на печаль. Красота звёзд тебе недоступна».',
    'Но раскалённый радушно ей ответил: «Ошибается сонная Луна. Видно, ты слишком быстро проснулась, и мудрость не поспела вернуться за тобой из туманности снов. Я никогда не печален, особенно когда, уставший, иду к вечернему краю, и не скипетр тому причиной. Каждый вечер моя усталость разбивается, как сердце ведьмы, влюблённой в короля, ибо я опять грею тебя, спящую красоту этого старого мира, которой не будет конца. Уж это я — ?адал сих земель».',
    'Тебе.',
]

READING_EN = [
    'Once upon a time the Moon sat on the veranda, surrounded by the yellow heads of epiphyllum, dressed in gowns of white petals. Opposite her walked the weary Sun, but his sceptre rustled as always, and joy poured out of him, stirring the Moon from her sleep. The thin branches of a fatshedera lay on the Sun like a cloak. On the Moon lay the stars.',
    'Irritated by the harsh light, the Moon could not hold her cold tongue and flung at the Sun: "You are forever going wild and rushing about, Sun, but you will never see true beauty. Your own heat dooms you to sorrow. The beauty of the stars is beyond your reach."',
    'But the blazing one answered her kindly: "The sleepy Moon is mistaken. You must have woken too quickly, and wisdom did not manage to come back for you from the mist of dreams. I am never sad, especially when, weary, I go down to the evening edge, and it is not because of the sceptre. Every evening my weariness breaks like the heart of a witch in love with a king, because once again I warm you, the sleeping beauty of this old world, which will have no end. For it is I, the ?adal of these lands."',
    'To you.',
]

# letter -> (code, note)
KEY = [
    ('а', '9', '9-shape with a filled blob at the foot'),
    ('б', 'u', 'same U-hook glyph as п (no consistent difference found)'),
    ('в', 'a', 'open fish / sideways alpha, no dot'),
    ('г', '6', 'small 6-loop on a base stroke'),
    ('д', 'N', 'check-mark with a filled flag'),
    ('е', '4', 'ч / 4 shape'),
    ('ж', 's', 'y-shape with a small ring at the foot'),
    ('з', 'y', 'U on a stem with a v-tick'),
    ('и', 'q', 'hook with a loop on top'),
    ('й', 'E', 'ε on an underline'),
    ('к', 'h', 'stem with a foot and a small hook'),
    ('л', 'A', 'alpha with a heavy dot and a k-like tail'),
    ('м', 'w', 'dot + hump + crossed loop'),
    ('н', 'k', 'ƙ-like hooked stroke'),
    ('о', '7', 'ŋ-like open hook'),
    ('п', 'u', 'U with a hooked right arm (shared with б)'),
    ('р', 'B', 'crossed loop with a dot (ß-like)'),
    ('с', 'g', 'long slanted stroke through a small v'),
    ('т', 'f', 'ʃ-stroke with a flag'),
    ('у', '3', 'numeral-3 shape'),
    ('ф', 'F', 'large spiral with a tail (two words only)'),
    ('х', 'l', 'stem with an s at the foot'),
    ('ц', 't', 'cross with a long bar'),
    ('ч', 'Y', 'Ψ-like crossed U'),
    ('ш', 'c', '⊂ with a dot and a base stroke'),
    ('щ', 'C', 'ш glyph with an extra tick'),
    ('ы', 'x', 'crossed loop (ꭓ)'),
    ('ь', 'T', 'T in parentheses'),
    ('э', 'e', '2-shape with an open loop (ℊ)'),
    ('ю', 'O', 'heavy spiral'),
    ('я', '2', '2-shape with a loop and a zig-zag base'),
    ('У', 'z', 'large capital У (start of "Уж")'),
    ('?', 'U', 'large U with a filled box: capital, unread (once, in "?адал")'),
]
