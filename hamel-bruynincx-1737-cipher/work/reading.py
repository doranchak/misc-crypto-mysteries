"""Hand-checked reading of each manuscript line, line positions on scan 114, and the prose text."""

# Reading per line: [..] = clear text written in the letter, <..> = letters lost in a hole/tear or
# omitted by the encipherer (restored from context), (sic: ..) = the cipher's own spelling.
READING = {
    'L01': 'ne seroit',
    'L02': '-il pas possible',
    'L03': '[Que] l’Empereur [donnât]',
    'L04': 'à la Russie, le',
    'L05': 's <t>rente à qua',
    'L06': 'r<an>te mille',
    'L07': '<h>o<mm>es(?) [Qu’il doit] p<ar le>',
    'L08': 't<r>aitté [en forme]',
    'L09': 'trouppes auxi',
    'L10': 'liaires [se tenant] p<o>',
    'L11': 'ur le reste, c<o>',
    'L12': 'mme une puiss',
    'L13': 'ance neutre [ho<rs>]',
    'L14': 'de la guerre (sic: gverre).',
    'L15': '[Si] la paix, ne po',
    'L16': 'uvoit [pas] se fair',
    'L17': 'e avant la cam',
    'L18': 'pagne; l’on croi',
    'L19': 't icy, [que] la Russ',
    'L20': 'ie; [Et que] dans un a',
    'L21': 'u<t>e (sic: aute) tems [de plus] pr',
    'L22': 'essante neces',
    'L23': 'sité les Russe',
    'R01': 's [en pourroient] user de [186] même',
    'R02': 'envers l’Empereu',
    'R03': 'r. [—] pensés-y [et] mandés-',
    'R04': 'moy votre opinion [là dessus;]',
    'R05': 'prenez [aussi bien] guarde',
    'R06': '[aux] negotia<t>ions des',
    'R07': 'deux Suédois, Carls',
    'R08': 'on [et] Hepken (Höpken) [car leur] co',
    'R09': 'nduite [—] paroit',
    'R10': '[fort] su<s>pecte [en] Angle',
    'R11': 'terre [et] chez nous.',
}

# y of each line's ink baseline on the full-resolution scan (4920 x 3860), from an ink profile
LINE_Y = dict(zip(
    [f'L{i:02d}' for i in range(1, 24)] + [f'R{i:02d}' for i in range(1, 12)],
    [1038, 1164, 1284, 1391, 1511, 1630, 1700, 1846, 1945, 2026, 2133, 2245, 2352, 2465, 2574, 2684,
     2793, 2902, 3010, 3108, 3208, 3316, 3415,
     484, 576, 661, 736, 824, 906, 990, 1074, 1161, 1260, 1349]))
LEFT_X, RIGHT_X = (560, 2430), (2990, 4880)

CLEAR_BEFORE = ('Delicate. Posé donc en fait, que cette Cour preferera toujours la Paix a la guerre '
                'dans les Circonstances presentes')

FRENCH = (
    '<i>Delicate.</i> Posé donc en fait que cette Cour préférera toujours la Paix à la guerre dans les '
    'Circonstances présentes, <b>ne seroit-il pas possible</b> que <b>l’Empereur</b> donnât <b>à la Russie '
    'les trente à quarante mille hommes</b> qu’il doit <b>par le traitté</b>, en forme <b>de trouppes '
    'auxiliaires</b>, se tenant <b>pour le reste comme une puissance neutre</b> hors <b>de la guerre</b>, si '
    '<b>la paix ne pouvoit</b> pas <b>se faire avant la campagne&nbsp;? L’on croit icy</b> que <b>la Russie</b>; '
    'et que <b>dans un autre tems</b> de plus <b>pressante nécessité les Russes</b> en pourroient <b>user de '
    'même envers l’Empereur</b>. — <b>Pensés-y</b> et <b>mandés-moy votre opinion</b> là-dessus; '
    '<b>prenez</b> aussi bien <b>guarde</b> aux <b>negotiations des deux Suédois, Carlson</b> et '
    '<b>Hepken</b>, car leur <b>conduite</b> — <b>paroit</b> fort <b>suspecte</b> en <b>Angleterre</b> '
    'et <b>chez nous</b>.')

ENGLISH = (
    '<i>Delicate.</i> Taking it as given, then, that this Court will always prefer peace to war in the present '
    'circumstances: would it not be possible for the Emperor to give Russia the thirty to forty thousand men that '
    'he owes under the treaty, in the form of auxiliary troops, while for the rest keeping himself out of the war '
    'as a neutral power, if peace could not be made before the campaign? It is believed here that Russia '
    '[the sentence breaks off here as written]; and that at another time of more pressing necessity the Russians '
    'could deal with the Emperor in the same way. — Think about it and send me your opinion on it. Also keep a '
    'close watch on the negotiations of the two Swedes, Carlson [Carleson] and Hepken [Höpken], for their '
    'conduct looks very suspect in England and with us.')

# measured ink extent (x0, x1) of each line on the full-resolution scan
LINE_X = {'L01': (1240, 2303), 'L02': (652, 2278), 'L03': (635, 2424), 'L04': (639, 2369), 'L05': (631, 2384), 'L06': (604, 2301), 'L07': (606, 2174), 'L08': (555, 2166), 'L09': (625, 2320), 'L10': (637, 2357), 'L11': (612, 2375), 'L12': (617, 2239), 'L13': (630, 2284), 'L14': (628, 2293), 'L15': (616, 2319), 'L16': (581, 2386), 'L17': (620, 2353), 'L18': (628, 2391), 'L19': (626, 2346), 'L20': (606, 2341), 'L21': (624, 2404), 'L22': (617, 2361), 'L23': (631, 2439), 'R01': (3083, 4830), 'R02': (3054, 4800), 'R03': (3065, 4830), 'R04': (3066, 4830), 'R05': (3014, 4830), 'R06': (3073, 4800), 'R07': (3071, 4830), 'R08': (3070, 4830), 'R09': (3079, 4830), 'R10': (3068, 4830), 'R11': (3038, 4830)}
