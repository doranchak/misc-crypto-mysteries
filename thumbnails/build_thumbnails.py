#!/usr/bin/env python3
"""Build the README thumbnails (360x240 JPEG, shown at 180x120).

Each entry crops a box from a source image in the repo, grows the box to
3:2 around its centre (padding with a background colour when the image
runs out), and downsizes it.  Text-only reports have no source image, so
their entries crop from a 2x headless-Chrome screenshot of the report
(see SHOTS below); those screenshots are not committed.

Run from the repo root:
    python3 thumbnails/build_thumbnails.py [screenshot_dir]
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

W, H = 360, 240
OUT = "thumbnails"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Reports with no picture of their own: render them at 2x and crop.
# name -> (report page, window height in CSS px)
SHOTS = {
    "cyphersolver-5441": ("cyphersolver-5441/index.html", 4100),
    "dead-link-u-hint-chain": ("dead-link-u-hint-chain/index.html", 900),
    "several-encryption-ideas": ("several-encryption-ideas/index.html", 2600),
    "online-friend-leet-cyrillic-code": ("online-friend-leet-cyrillic-code/index.html", 2600),
    "help-please-navajo-vigenere": ("help-please-navajo-vigenere/index.html", 1400),
    "test-for-fonts-spreadsheet": ("test-for-fonts-spreadsheet/index.html", 8000),
    "office-calculator-message": ("office-calculator-message/index.html", 3200),
    "shouldnt-be-too-hard-binary-runs": ("shouldnt-be-too-hard-binary-runs/index.html", 900),
    "teacher-enigma-giftcard-contest": ("teacher-enigma-giftcard-contest/index.html", 900),
    "prize-bait-number-list": ("prize-bait-number-list/index.html", 3000),
    "fantarics-congratulations-vigenere": ("fantarics-congratulations-vigenere/index.html", 1400),
    "zigzag-shift-caesar-challenge": ("zigzag-shift-caesar-challenge/index.html", 5600),
    "sigaba-csp-889-part-3": ("sigaba-csp-889-part-3/index.html", 7400),
    "conundra-rune-letter-count": ("conundra-rune-letter-count/index.html", 1000),
    "random-cipher-challenge-ptr47": ("random-cipher-challenge-ptr47/index.html", 1600),
    "alan-benjy-challenge-cipher": ("alan-benjy-challenge-cipher/index.html", 2400),
    "good-luck-with-this-cipher": ("good-luck-with-this-cipher/index.html", 1000),
    "memeland-treasure-chest-question": ("memeland-treasure-chest-question/index.html", 1000),
    "stabbed-caesar-ascii-vigenere": ("stabbed-caesar-ascii-vigenere/index.html", 1400),
    "bip-bip-morse-roman-greek": ("bip-bip-morse-roman-greek/index.html", 3600),
    "numecla-qwerty-row-cipher": ("numecla-qwerty-row-cipher/index.html", 1000),
    "figaro-1884-u-notice": ("figaro-1884-u-notice/index.html", 1400),
    "figure-it-out-upside-down-a1z26": ("figure-it-out-upside-down-a1z26/index.html", 1000),
    "figaro-1900-2-notice": ("figaro-1900-2-notice/index.html", 1400),
    "figaro-petites-annonces-unsolved": ("figaro-petites-annonces-unsolved/index.html", 1400),
    "guess-the-sentence-morse-binary": ("guess-the-sentence-morse-binary/index.html", 1400),
    "music-based-cipher-organ-staves": ("music-based-cipher-organ-staves/index.html", 4500),
    "decode-this-mess-braille-morse-base64": ("decode-this-mess-braille-morse-base64/index.html", 1400),
    "cryptonomicon-club-cipher": ("cryptonomicon-club-cipher/index.html", 5200),
    "ajehals-hex-cipher": ("ajehals-hex-cipher/index.html", 1800),
    "brainrot-code": ("brainrot-code/index.html", 1800),
    "caesar-shift-per-word": ("caesar-shift-per-word/index.html", 1800),
    "channeled-message-notebook": ("channeled-message-notebook/index.html", 3400),
    "discord-group-code": ("discord-group-code/index.html", 3200),
    "enigma-plugboard-challenge": ("enigma-plugboard-challenge/index.html", 3600),
    "fawpond12ft-spanish-cipher": ("fawpond12ft-spanish-cipher/index.html", 2600),
    "friend-two-ciphers-base64-caesar": ("friend-two-ciphers-base64-caesar/index.html", 1800),
    "cyrillic-unicode-shift-cipher": ("cyrillic-unicode-shift-cipher/index.html", 1800),
    "sans-rng-wiki-vigenere": ("sans-rng-wiki-vigenere/index.html", 1800),
    "friedman-special-code-problem": ("friedman-special-code-problem/index.html", 2800),
    "geocache-colour-grid": ("geocache-colour-grid/index.html", 2800),
    "giokku-sci-fi-story-cipher": ("giokku-sci-fi-story-cipher/index.html", 2300),
    "hash-looking-arg-string": ("hash-looking-arg-string/index.html", 1800),
    "juniorappearance8347-pdf-password-puzzle": ("juniorappearance8347-pdf-password-puzzle/index.html", 1800),
    "jnvanderz-challenge": ("jnvanderz-challenge/index.html", 1800),
    "mentalis-seven-gates": ("mentalis-seven-gates/index.html", 1800),
    "morse-number-pattern": ("morse-number-pattern/index.html", 2600),
    "my-own-encrypted-text-hungarian": ("my-own-encrypted-text-hungarian/index.html", 5600),
    "my-own-encrypted-text-part2": ("my-own-encrypted-text-part2/index.html", 7000),
    "random-email-i-received": ("random-email-i-received/index.html", 4400),
    "solid-camp6739-code": ("solid-camp6739-code/index.html", 1800),
    "tbstewa-custom-cipher": ("tbstewa-custom-cipher/report.html", 1800),
    "vowel-cipher": ("vowel-cipher/index.html", 1800),
    "striking-rhubarb-number-cipher": ("striking-rhubarb-number-cipher/index.html", 1800),
    "yefimshifrin-profile-cipher": ("yefimshifrin-profile-cipher/index.html", 4400),
    "youtube-transposition-comment": ("youtube-transposition-comment/index.html", 4800),
    "ginter-code-2015": ("ginter-code-2015/index.html", 3600),
    "gboard-symbol-keyboard-cipher": ("gboard-symbol-keyboard-cipher/index.html", 1800),
    "keypad-drawn-letters": ("keypad-drawn-letters/index.html", 1800),
    "rayaman-additive-permutation-cipher": ("rayaman-additive-permutation-cipher/index.html", 1800),
    "deathbyandroid-bigram-cipher": ("deathbyandroid-bigram-cipher/index.html", 3200),
    "decodeme-reversed-octal-hex-binary": ("decodeme-reversed-octal-hex-binary/index.html", 2000),
    "deathbyandroid-life-of-pi-cipher": ("deathbyandroid-life-of-pi-cipher/index.html", 6000),
    "deathbyandroid-cube-pointer-cipher": ("deathbyandroid-cube-pointer-cipher/index.html", 2600),
    "heartbound-hard-to-starboard": ("heartbound-hard-to-starboard/index.html", 3400),
    "somewhat-hard-cipher-three-alphabets": ("somewhat-hard-cipher-three-alphabets/index.html", 4400),
    "jenny-kile-book-vigenere": ("jenny-kile-book-vigenere/index.html", 1400),
    "shady-loner-keyboard-string": ("shady-loner-keyboard-string/index.html", 2800),
    "decote-it-please-initials": ("decote-it-please-initials/index.html", 5200),
    "dad-text-message-cipher": ("dad-text-message-cipher/index.html", 4700),
    "curious-base128-message": ("curious-base128-message/index.html", 4200),
    "alternating-caps-keyboard-smash": ("alternating-caps-keyboard-smash/index.html", 900),
    "panul-challenges-group-1": ("panul-challenges-group-1/index.html", 2400),
    "cicada-3301-5-gram-school-sheet": ("cicada-3301-5-gram-school-sheet/index.html", 1000),
    "monotone-cipher": ("monotone-cipher/index.html", 3400),
    "nitectf-rsa-small-exponent": ("nitectf-rsa-small-exponent/index.html", 4400),
    "unicode-pigpen-latin-message": ("unicode-pigpen-latin-message/index.html", 6000),
    "datasoft-qr-nonogram-puzzle": ("datasoft-qr-nonogram-puzzle/index.html", 6400),
    "f04cb-thread-pasted-comments": ("f04cb-thread-pasted-comments/index.html", 7000),
    "hermit-crab-stranger-letter": ("hermit-crab-stranger-letter/index.html", 9000),
    "bronze-plaque-crowned-figures": ("bronze-plaque-crowned-figures/index.html", 3200),
}

# name -> (source, box (x0, y0, x1, y1) in source px, pad colour or None)
# A source of "shot:" means the 2x screenshot; its box is given in CSS px.
SPEC = {
    "worc-signed-glyph-page": ("worc-signed-glyph-page/src/images/5afxvzbypd0c1.jpg", (360, 440, 3087, 2258), None),
    "k25-kryptos-homage": ("k25-kryptos-homage/src/imgur/vtii12o.png", (100, 85, 700, 485), None),
    "target-store-goggles-letter": ("target-store-goggles-letter/src/i.redd.it/evj5ljrgfdn81.jpg", (450, 560, 2700, 2060), None),
    "xtu83rkd-codebreaking-ciphers": ("xtu83rkd-codebreaking-ciphers/src/images/ct1iwi_tqw4gawvpmh31.jpg", (20, 20, 690, 430), None),
    "california-attic-cryptogram": ("california-attic-cryptogram/src/schmeh/Gelotti-Cryptogram-3.jpg", (40, 160, 720, 613), None),
    "big-sleep-geiger-notebook": ("big-sleep-geiger-notebook/src/screenagekicks/framed214thebigsleep3.jpg", (160, 45, 375, 200), None),
    "potato-parcel-message": ("potato-parcel-message/img/potato.jpg", (100, 230, 1420, 770), None),
    "neskuchny-garden-cipher": ("neskuchny-garden-cipher/src/hamg653goux31.jpg", (200, 290, 740, 650), None),
    "kubricks-encoded-message": ("kubricks-encoded-message/src/reddit-image/gs048sl1onaa1.jpg", (64, 228, 440, 478), None),
    "tribunal95-challenges": ("tribunal95-challenges/img/ch10_grid.jpg", (0, 33, 834, 867), None),
    "transcending-the-horizon-symbols": ("transcending-the-horizon-symbols/img/post_text.png", (20, 85, 1180, 410), None),
    "snake-lines-2138": ("snake-lines-2138/src/layer2_png/snake_lines_2138_layer2.png", (18, 0, 1518, 1000), None),
    "aloft-hotel-shade-numbers": ("aloft-hotel-shade-numbers/src/heu5r1kuvh6h1.jpeg", (0, 300, 1500, 1300), None),
    "banishing-ritual-work-note": ("banishing-ritual-work-note/src/kz2me6debsqh1.jpeg", (540, 750, 2300, 1460), None),
    "pippinpaddleopsicus-semicircle-script": ("pippinpaddleopsicus-semicircle-script/src/original_gv4u4wu3otlc1.jpeg", (160, 60, 1860, 1000), None),
    "david-choe-gooong-gooong-language": ("david-choe-gooong-gooong-language/src/originals/page2_l8dv4p4k0cqa1.jpg", (1250, 2280, 2940, 3407), None),
    "many-alphabets-coded-message": ("many-alphabets-coded-message/src/6b925hnjhl7z.jpg", (200, 780, 2050, 2010), None),
    "dream-symbol-pages": ("dream-symbol-pages/src/img/rtbpr4_01_xj2iiqvja0981.jpg", (250, 350, 3850, 2750), None),
    "cyphersolver-6254-radiogram": ("cyphersolver-6254-radiogram/src/caw_660_3_p95.jpg", (80, 340, 1100, 760), None),
    "is-this-a-code-14hg3m3": ("is-this-a-code-14hg3m3/src/2tgnrdiafv7b1.jpg", (450, 420, 1650, 1220), None),
    "rocky-top-climbing-gym-cipher": ("rocky-top-climbing-gym-cipher/src/wc4i6igd3g7f1.png", (20, 20, 700, 473), None),
    "keypad-exponents-word-problem": ("keypad-exponents-word-problem/src/heniklkx83r61.jpg", (300, 1150, 1480, 1580), None),
    "cyphersolver-5441": ("shot:", (102, 3425, 762, 3865), None),
    "oceanology-gadget-meister-card": ("oceanology-gadget-meister-card/results/front_with_grille.jpg", (0, 40, 2100, 1440), None),
    "dead-link-u-hint-chain": ("shot:", (80, 180, 680, 400), None),
    "mbs47-subreddit-puzzles": ("mbs47-subreddit-puzzles/src/img/42_dg6w6b.jpg", (40, 30, 420, 283), None),
    "seeking-rot47-doc-qr": ("seeking-rot47-doc-qr/src/reddit_image_0v646j174ik51.jpg", (15, 140, 650, 265), None),
    "aikoncwd-barcode-and-spiral-challenges": ("aikoncwd-barcode-and-spiral-challenges/src/7pKJ3Ev.gif", (0, 37, 224, 187), None),
    "twenty-year-old-code": ("twenty-year-old-code/src/lmzqstww19uc1.jpeg", (160, 320, 2860, 2120), None),
    "several-encryption-ideas": ("shot:", (240, 2004, 600, 2244), None),
    "sebald-busch-1517-cryptogram": ("sebald-busch-1517-cryptogram/src/00000807.jpg", (360, 580, 1260, 960), None),
    "7943-salt-index-skerrin-puzzle": ("7943-salt-index-skerrin-puzzle/src/downloads/soundings.png", (180, 300, 1900, 840), None),
    "xg-jakops-31-digit-code": ("xg-jakops-31-digit-code/src/4ilh9hk7mhmc1.jpeg", (20, 115, 560, 215), None),
    "online-friend-leet-cyrillic-code": ("shot:", (128, 1575, 765, 1945), None),
    "help-please-navajo-vigenere": ("shot:", (120, 250, 750, 670), None),
    "test-for-fonts-spreadsheet": ("shot:", (108, 7443, 468, 7683), None),
    "office-calculator-message": ("shot:", (70, 2672, 640, 3012), None),
    "shouldnt-be-too-hard-binary-runs": ("shot:", (95, 186, 665, 566), None),
    "a-memory-of-walls-grid-cipher": ("a-memory-of-walls-grid-cipher/src/roblox_thumbnail.png", (55, 40, 715, 345), "auto"),
    "armchair-microfiber-letters": ("armchair-microfiber-letters/src/29rbci42tekh1.jpg", (420, 0, 1050, 420), None),
    "two-words-bust": ("two-words-bust/src/two-words-bust.png", (130, 140, 1070, 1090), "auto"),
    "teacher-enigma-giftcard-contest": ("shot:", (60, 150, 1140, 400), None),
    "illustrious-cycle-code-or-cipher": ("illustrious-cycle-code-or-cipher/img/original_norm.png", (0, 560, 321, 774), None),
    "friend-secret-codes-card": ("friend-secret-codes-card/src/friend-secret-codes-card.png", (230, 700, 1900, 1900), None),
    "crankshaft-riddle-book": ("crankshaft-riddle-book/img/page003-003.png", (110, 340, 770, 780), None),
    "bill-wurtz-thing-i-made": ("bill-wurtz-thing-i-made/src/thing-i-made.png", (620, 420, 3450, 1920), None),
    "hagoodluck-audio-puzzle": ("hagoodluck-audio-puzzle/results/picture_x2_bw.png", (0, 445, 720, 685), None),
    "prize-bait-number-list": ("shot:", (95, 2090, 545, 2390), None),
    "accounting-arg-swampy-secret-codes": ("accounting-arg-swampy-secret-codes/src/secret-passage-side-by-side.png", (0, 0, 400, 274), None),
    "fantarics-congratulations-vigenere": ("shot:", (113, 189, 1073, 829), None),
    "ptyalin-big-number-code": ("ptyalin-big-number-code/results/number_and_bitmap.png", (0, 0, 1101, 661), "auto"),
    "socialmixer-word-posts": ("socialmixer-word-posts/src/socialmixer-post-Vsx3UCH.png", (115, 80, 985, 455), None),
    "zigzag-shift-caesar-challenge": ("shot:", (113, 3584, 1073, 4145), None),
    "noita-eye-messages": ("noita-eye-messages/img/thumb_source.png", (25, 25, 735, 445), "auto"),
    "sigaba-csp-889-part-3": ("shot:", (20, 4796, 1180, 5202), None),
    "zweyte-silentium-dei-1798-book-cipher": ("zweyte-silentium-dei-1798-book-cipher/img/p83_key.jpg", (0, 0, 1248, 832), None),
    "conundra-rune-letter-count": ("shot:", (120, 110, 1080, 750), None),
    "tiny-usb-numbers-video": ("tiny-usb-numbers-video/img/reddit_preview_source_1918x1080.jpg", (300, 100, 1500, 900), None),
    "murder-mystery-transposition-cipher": ("murder-mystery-transposition-cipher/img/ec1jel_original.jpg", (100, 0, 3100, 2000), None),
    "paper-crane-fold-cipher": ("paper-crane-fold-cipher/results/thumb_composite.png", (0, 0, 1800, 1200), None),
    "phonetic-wooden-plank-cipher": ("phonetic-wooden-plank-cipher/img/ksghtmhz5qu31.jpg", (215, 282, 575, 432), None),
    "friends-fake-language-pangram": ("friends-fake-language-pangram/img/w4syye6v4u6i1.jpeg", (60, 90, 868, 630), None),
    "random-cipher-challenge-ptr47": ("shot:", (105, 870, 1080, 1520), None),
    "boyfriend-weird-text-message": ("boyfriend-weird-text-message/screenshot.jpg", (140, 1110, 990, 1770), None),
    "crypto-number-table-challenge": ("crypto-number-table-challenge/images/Crypto-Number-Table-Varied.png", (0, 0, 667, 445), None),
    "ucl-brougham-1724-letter": ("ucl-brougham-1724-letter/images/photo1.jpg", (480, 250, 1380, 850), None),
    "found-in-an-epstein-file": ("found-in-an-epstein-file/images/screenshot.jpg", (15, 380, 705, 840), None),
    "liber-loagaeth": ("liber-loagaeth/images/tfr1659_leaf9a_specimen.jpg", (0, 0, 990, 660), None),
    "the-secret-preiss-codes": ("the-secret-preiss-codes/images/glitches-punch-card.png", (0, 321, 1050, 1021), None),
    "kaliningrad-bottle-post": ("kaliningrad-bottle-post/images/attached-page1.png", (20, 62, 680, 502), None),
    "z360-fan-cipher": ("z360-fan-cipher/images/z360.jpg", (20, 30, 640, 443), None),
    "ghostemane-cryptogram": ("ghostemane-cryptogram/images/ghostemane-cipher-1133.jpg", (48, 28, 648, 428), None),
    "zodiacfinders-blog-cipher": ("zodiacfinders-blog-cipher/images/blog-screenshot-redacted.png", (250, 180, 770, 527), None),
    "alan-benjy-challenge-cipher": ("shot:", (120, 1038, 600, 1358), None),
    "cryptonomicon-club-cipher": ("shot:", (125, 4160, 640, 4362), None),
    "brainrot-code": ("shot:", (118, 430, 634, 760), None),
    "chaos-strikes-back-scroll": ("chaos-strikes-back-scroll/img/scroll_x3.png", (0, 0, 369, 219), "auto"),
    "cryptic-language-forest-video": ("cryptic-language-forest-video/media/rtty_closeup.jpg", (110, 20, 830, 500), None),
    "amerithrax-ciphers": ("amerithrax-ciphers/media/marked-glyphs.png", (0, 95, 1000, 762), None),
    "call-of-duty-zombies-ciphers": ("call-of-duty-zombies-ciphers/images/01_ZGhlTyp.jpeg", (12, 28, 702, 488), None),
    "4chan-manta-cipher": ("4chan-manta-cipher/4chan-screenshot.png", (25, 35, 645, 448), None),
    "1901-theology-book-note": ("1901-theology-book-note/note 2.webp", (30, 150, 1000, 797), None),
    "abyss-childhood-writing-system": ("abyss-childhood-writing-system/images/text.png", (85, 50, 640, 330), None),
    "ajehals-hex-cipher": ("shot:", (134, 668, 546, 1036), None),
    "artfight-odd-cipher": ("artfight-odd-cipher/images/profile-highlighted.png", (0, 0, 403, 150), "auto"),
    "my-own-encrypted-text-hungarian": ("shot:", (94, 5020, 574, 5340), None),
    "base-64-and-caesar-cipher": ("base-64-and-caesar-cipher/cipher.jpg", (0, 0, 640, 427), None),
    "friend-two-ciphers-base64-caesar": ("shot:", (130, 280, 655, 630), None),
    "fawpond12ft-spanish-cipher": ("shot:", (130, 1700, 670, 2060), None),
    "bulgarian-treasure-hunt-cipher": ("bulgarian-treasure-hunt-cipher/card.jpg", (125, 0, 1475, 900), None),
    "spanish-class-checkerboard-cipher": ("spanish-class-checkerboard-cipher/pic1.jpeg", (100, 150, 2900, 2017), None),
    "class-chalkboard-code": ("class-chalkboard-code/chalkboard.jpg", (715, 1200, 2095, 2130), None),
    "cipher-leads-to-an-image": ("cipher-leads-to-an-image/qkhHnIc.png", (180, 420, 1950, 1960), "auto"),
    "deabirth-locked-rar": ("deabirth-locked-rar/source/reddit-screenshot.png", (0, 0, 542, 361), None),
    "decipher-the-country": ("decipher-the-country/images/sheet.jpg", (200, 330, 2300, 1730), None),
    "discord-group-code": ("shot:", (94, 2620, 620, 2970), None),
    "enigma-plugboard-challenge": ("shot:", (118, 3022, 840, 3490), None),
    "dorabella-cipher": ("dorabella-cipher/img/dorabella.png", (0, 2, 200, 104), None),
    "disturbed-student-enciphered-journal": ("disturbed-student-enciphered-journal/page 1.webp", (40, 60, 1040, 727), None),
    "drian-made-my-own-code": ("drian-made-my-own-code/original.png", (175, 433, 475, 565), None),
    "early-1900s-quotation-book-cipher": ("early-1900s-quotation-book-cipher/images/original.png", (500, 960, 2300, 2160), None),
    "foxag3n-cipher": ("foxag3n-cipher/cipher.png", (95, 110, 815, 590), None),
    "oliver-twist-thrift-store": ("oliver-twist-thrift-store/book1.jpeg", (150, 250, 2900, 2083), None),
    "gareth-penn-crypto-curiosities": ("gareth-penn-crypto-curiosities/images/times17-cover.jpg", (6, 72, 794, 598), None),
    "gellensthobias-cipher": ("gellensthobias-cipher/original.png", (230, 980, 1700, 1960), None),
    "geocache-colour-grid": ("shot:", (84, 2171, 507, 2453), None),
    "giokku-sci-fi-story-cipher": ("shot:", (120, 1430, 760, 1857), None),
    "hash-looking-arg-string": ("shot:", (105, 1109, 640, 1464), None),
    "jackwhitch-cipher": ("jackwhitch-cipher/cipher.jpg", (430, 1780, 1900, 2760), None),
    "lamplighters-league-cipher": ("lamplighters-league-cipher/images/loading-screen.jpg", (650, 850, 915, 940), None),
    "humancalledchris-cipher": ("humancalledchris-cipher/images/original.png", (2290, 140, 3170, 727), None),
    "gods-can-see-monitor-cipher": ("gods-can-see-monitor-cipher/monitor.jpg", (200, 365, 1010, 905), None),
    "mock-trial-cipher": ("mock-trial-cipher/original.png", (0, 0, 600, 400), None),
    "mentalis-seven-gates": ("shot:", (120, 815, 700, 1202), None),
    "morse-number-pattern": ("shot:", (112, 2060, 430, 2272), None),
    "old-pcx": ("old-pcx/tuke9u99ew4i1.png", (0, 0, 1800, 1200), None),
    "juniorappearance8347-pdf-password-puzzle": ("shot:", (190, 150, 760, 530), None),
    "pigpen-notebook-cipher": ("pigpen-notebook-cipher/original.png", (450, 950, 2700, 2450), None),
    "random-email-i-received": ("shot:", (88, 3835, 590, 4170), None),
    "crimo-cipher": ("crimo-cipher/img/page1-detail.jpg", (95, 25, 545, 325), None),
    "caesar-shift-per-word": ("shot:", (120, 1000, 1080, 1640), None),
    "channeled-message-notebook": ("shot:", (84, 2392, 700, 2745), None),
    "sleepingmonads-kryptos-inspired-puzzle": ("sleepingmonads-kryptos-inspired-puzzle/puzzle.png", (448, 12, 862, 288), None),
    "solid-camp6739-code": ("shot:", (135, 840, 615, 1160), None),
    "spacehey-blog-cipher": ("spacehey-blog-cipher/images/ciphertext.png", (0, 0, 636, 424), None),
    "start-of-a-challenge": ("start-of-a-challenge/images/Good_job.png", (0, 0, 300, 200), None),
    "tbstewa-custom-cipher": ("shot:", (120, 225, 720, 625), None),
    "ternary-substitution-cipher": ("ternary-substitution-cipher/example.png", (60, 30, 540, 330), None),
    "tech-tools-substitution-cipher": ("tech-tools-substitution-cipher/images/cipher.png", (0, 0, 1074, 716), None),
    "the-lost-spiral": ("the-lost-spiral/lost-spiral.png", (0, 0, 790, 863), "auto"),
    "tifinagh-youtube-post": ("tifinagh-youtube-post/images/post.png", (60, 170, 480, 374), "auto"),
    "tiktok-comment": ("tiktok-comment/code.jpeg", (0, 0, 1080, 423), "auto"),
    "sumerian-cult-birthday-letter": ("sumerian-cult-birthday-letter/images/original.png", (1250, 1340, 2478, 1830), None),
    "toffyloffy-cipher": ("toffyloffy-cipher/original.jpg", (175, 15, 640, 325), None),
    "hardnote-chin-lhama": ("hardnote-chin-lhama/img/frame-stacked.jpg", (300, 70, 1200, 670), None),
    "meroitic-bottle-letter": ("meroitic-bottle-letter/pages/page1.jpg", (90, 180, 1230, 940), None),
    "transmission-detected-audio": ("transmission-detected-audio/img/spectrogram.jpg", (0, 0, 630, 420), None),
    "valorant-chamber-fracture-note": ("valorant-chamber-fracture-note/images/screenshot.png", (262, 388, 842, 676), None),
    "vowel-cipher": ("shot:", (130, 360, 565, 650), None),
    "striking-rhubarb-number-cipher": ("shot:", (118, 385, 600, 645), None),
    "wall-glyph-graffiti": ("wall-glyph-graffiti/img/photo.jpg", (180, 150, 1000, 697), None),
    "weird-message-from-a-strange-guy": ("weird-message-from-a-strange-guy/message.webp", (0, 0, 1080, 720), None),
    "xmr-monero-wallet": ("xmr-monero-wallet/cipher.png", (0, 0, 897, 598), None),
    "yefimshifrin-profile-cipher": ("shot:", (118, 3540, 598, 3860), None),
    "z340-inspired-art-codes": ("z340-inspired-art-codes/pic 1.webp", (0, 10, 1080, 730), None),
    "swedish-chifferkurs-problem-b": ("swedish-chifferkurs-problem-b/images/original.jpg", (1390, 930, 2440, 1310), None),
    "zodiac-hat": ("zodiac-hat/hat1.webp", (80, 60, 1060, 713), None),
    "zodiac-halloween-card-symbol": ("zodiac-halloween-card-symbol/img/Card_symbol_2.png", (0, 0, 482, 322), None),
    "zodiac-z13-cipher": ("zodiac-z13-cipher/img/z13-letter-1970-04-20.png", (15, 30, 395, 283), None),
    "zodiac-exorcist-letter-symbols": ("zodiac-exorcist-letter-symbols/img/exorcist-letter-zodiackiller-com.jpg", (205, 902, 868, 1342), None),
    "zodiac-z32-cipher": ("zodiac-z32-cipher/img/button-letter-1970-06-26.jpg", (20, 1270, 990, 1390), None),
    "zodiac-copycat-cipher": ("zodiac-copycat-cipher/source/photo1.png", (8, 330, 420, 605), None),
    "zodiac-z408-last-18": ("zodiac-z408-last-18/img/thumb-staircase.png", (0, 0, 776, 348), "auto"),
    "vigenere-dnd-campaign": ("vigenere-dnd-campaign/cipher.png", (180, 150, 2340, 1590), None),
    "friedman-special-code-problem": ("shot:", (100, 2250, 640, 2610), None),
    "the-masquerade": ("the-masquerade/cipher.png", (85, 300, 715, 685), None),
    "coordinates-code": ("coordinates-code/code.png", (0, 0, 786, 524), None),
    "please-help-im-so-confused": ("please-help-im-so-confused/source/reddit.png", (0, 0, 894, 478), "auto"),
    "jnvanderz-challenge": ("shot:", (130, 906, 650, 1253), None),
    "stevens-county-1910-coded-letter": ("stevens-county-1910-coded-letter/img/page1.jpg", (110, 20, 1010, 620), None),
    "ricky-mccormick-notes": ("ricky-mccormick-notes/source/fbi2011_note1_P1.jpg", (130, 200, 880, 500), None),
    "somerton-man-tamam-shud-code": ("somerton-man-tamam-shud-code/img/SomertonManCode_commons.jpg", (0, 80, 1800, 1280), None),
    "canterbury-museum-hieroglyphs": ("canterbury-museum-hieroglyphs/img/speech-bubble.png", (225, 45, 805, 432), None),
    "youtube-transposition-comment": ("shot:", (95, 1542, 583, 1867), None),
    "deng198510-lottery-charts": ("deng198510-lottery-charts/img/chart1-pai-lie-5.png", (0, 0, 480, 320), None),
    "vick-industries-cipher": ("vick-industries-cipher/img/pages/P01.jpg", (20, 30, 500, 350), None),
    "weldon-library-notes": ("weldon-library-notes/img/note3.jpg", (235, 215, 955, 695), None),
    "sam-blake-340-talk-hidden-cipher": ("sam-blake-340-talk-hidden-cipher/img/page1_revealed.png", (42, 50, 1047, 720), None),
    "sans-rng-wiki-vigenere": ("shot:", (128, 212, 592, 428), None),
    "ethan-crumbley-note": ("ethan-crumbley-note/img/note.png", (190, 45, 880, 505), None),
    "ufo-cipher": ("ufo-cipher/page.jpg", (35, 20, 715, 473), None),
    "postsecret-rs232-card": ("postsecret-rs232-card/source/card-front.jpg", (140, 285, 900, 792), None),
    "ginter-code-2015": ("shot:", (318, 2948, 858, 3308), None),
    "minecraft-scavenger-hunt-spreadsheet": ("minecraft-scavenger-hunt-spreadsheet/img/blocks-overview.png", (0, 0, 600, 400), None),
    "my-own-encrypted-text-part2": ("shot:", (94, 6216, 574, 6536), None),
    "therese-terry-chess-cryptogram": ("therese-terry-chess-cryptogram/img/note_times1990_scan.jpg", (20, 40, 1440, 990), None),
    "cyrillic-unicode-shift-cipher": ("shot:", (120, 700, 480, 840), None),
    "gboard-symbol-keyboard-cipher": ("shot:", (122, 872, 437, 1082), None),
    "keypad-drawn-letters": ("shot:", (126, 455, 736, 690), None),
    "rayaman-additive-permutation-cipher": ("shot:", (118, 1470, 476, 1708), None),
    "deathbyandroid-bigram-cipher": ("shot:", (135, 2146, 525, 2406), None),
    "deathbyandroid-life-of-pi-cipher": ("shot:", (133, 5445, 553, 5705), None),
    "deathbyandroid-cube-pointer-cipher": ("shot:", (133, 2010, 456, 2213), None),
    "heartbound-hard-to-starboard": ("shot:", (520, 2834, 1080, 3207), None),
    "decodeme-reversed-octal-hex-binary": ("shot:", (20, 1435, 560, 1795), None),
    "hamel-bruynincx-1737-cipher": ("hamel-bruynincx-1737-cipher/img/scan114_2000.jpg", (220, 280, 1000, 800), None),
    "fates-unwind-infinity-cipher": ("fates-unwind-infinity-cipher/img/cipher-page.jpg", (40, 0, 1020, 653), None),
    "lemko-genealogy-letter": ("lemko-genealogy-letter/img/scan_enhanced.jpg", (330, 225, 1180, 792), None),
    "andean-script-prayer-song": ("andean-script-prayer-song/img/prayer-song.png", (25, 30, 1155, 783), None),
    "evangylium-kryptos-cipher": ("evangylium-kryptos-cipher/img/ciphertext.png", (118, 290, 1045, 908), None),
    "pigpen-cipher-tattoo": ("pigpen-cipher-tattoo/img/columns.jpg", (0, 380, 678, 832), None),
    "osterspaziergang-faust-cipher": ("osterspaziergang-faust-cipher/data/zvx4f9by2m691.jpg", (150, 860, 1900, 1780), None),
    "allspaugh-civil-war-diary-cipher": ("allspaugh-civil-war-diary-cipher/img/pages/p12.jpg", (565, 175, 955, 435), None),
    "deceptively-simple-code": ("deceptively-simple-code/img/zulu_overlay.png", (0, 0, 900, 600), None),
    "good-luck-with-this-cipher": ("shot:", (95, 30, 1105, 560), None),
    "paradigm-kryptos-ctf": ("paradigm-kryptos-ctf/img/site_puzzles.png", (630, 195, 1235, 600), None),
    "memeland-treasure-chest-question": ("shot:", (130, 400, 550, 680), None),
    "letterbox-creepy-stalker-note": ("letterbox-creepy-stalker-note/img/5JyEr5H.jpg", (300, 560, 2230, 1560), None),
    "askreddit-secrets-imgur-code": ("askreddit-secrets-imgur-code/img/Ge6lx.png", (0, 150, 459, 422), None),
    "montecrypto-bitcoin-enigma": ("montecrypto-bitcoin-enigma/img/e11_temple.jpg", (130, 10, 700, 390), None),
    "stabbed-caesar-ascii-vigenere": ("shot:", (108, 160, 600, 488), None),
    "bip-bip-morse-roman-greek": ("shot:", (118, 1728, 560, 2024), None),
    "numecla-qwerty-row-cipher": ("shot:", (205, 482, 625, 756), None),
    "friend-journal-ligature-script": ("friend-journal-ligature-script/img/kvc6qjwd157i1.jpeg", (0, 908, 345, 1138), None),
    "figaro-1884-u-notice": ("shot:", (62, 196, 452, 456), None),
    "figure-it-out-upside-down-a1z26": ("shot:", (112, 150, 948, 600), None),
    "figaro-1900-2-notice": ("shot:", (58, 266, 598, 626), None),
    "figaro-petites-annonces-unsolved": ("shot:", (24, 20, 935, 320), None),
    "first-cipers-104-symbol-vigenere": ("first-cipers-104-symbol-vigenere/img/overlay.jpg", (20, 0, 860, 560), None),
    "yardley-mi8-mexico-city-cryptogram": ("yardley-mi8-mexico-city-cryptogram/img/friedman-copy-p205-figure.jpg", (0, 60, 2356, 1631), None),
    "guess-the-sentence-morse-binary": ("shot:", (122, 799, 458, 1023), None),
    "music-based-cipher-organ-staves": ("shot:", (536, 4060, 1014, 4366), None),
    "pithsts-fake-word-generator": ("pithsts-fake-word-generator/img/9y3n26eyqmy81.png", (75, 190, 545, 335), None),
    "decode-this-mess-braille-morse-base64": ("shot:", (108, 150, 640, 505), None),
    "custom-symbol-language-encryption": ("custom-symbol-language-encryption/img/r55b2elmrg7i1.jpeg", (270, 960, 2070, 2160), None),
    "two-sides-points-regions-2027": ("two-sides-points-regions-2027/img/n10_regions.png", (40, 30, 960, 1120), None),
    "littlewood-cipher": ("littlewood-cipher/img/wilson1979_challenge_ciphertext.png", (50, 20, 690, 425), None),
    "erics-codes-flickr-zodiac-like-cipher": ("erics-codes-flickr-zodiac-like-cipher/img/flickr_5423022540_original.jpg", (130, 60, 1190, 767), None),
    "preisaufgabe-1875-prize-cipher": ("preisaufgabe-1875-prize-cipher/img/storch1875_p13_preisaufgabe_scan.png", (0, 60, 699, 526), None),
    "cardiff-cybersoc-zodiac-challenge-2020": ("cardiff-cybersoc-zodiac-challenge-2020/img/overview.png", (0, 0, 1380, 882), None),
    "duman-340-challenge-cipher": ("duman-340-challenge-cipher/img/thumb_panel.png", (0, 0, 674, 440), "auto"),
    "zodiac-2-geocache-gc9gxtt": ("zodiac-2-geocache-gc9gxtt/img/cache/gc9gxtt_cipher_v2_current.jpg", (40, 40, 1300, 880), None),
    "albany-1973-medical-center-letter-cipher": ("albany-1973-medical-center-letter-cipher/img/sources/lafferty-p427-photo-oranchak-2017.jpg", (140, 2330, 2120, 3200), None),
    "umbrae-nearly-black-image": ("umbrae-nearly-black-image/img/bright_x20.png", (240, 600, 838, 900), (0, 0, 0)),
    "help-reading-a-letter-1875": ("help-reading-a-letter-1875/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "decipher-this-unary-ones-cipher": ("decipher-this-unary-ones-cipher/img/thumb_panel.png", (0, 0, 1200, 800), None),
    "spanish-strip-cipher-mtc3": ("spanish-strip-cipher-mtc3/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "beileag-reddit-cryptic-posts": ("beileag-reddit-cryptic-posts/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "end-game-youtube-cryptogram": ("end-game-youtube-cryptogram/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "antilanguages-calabar-lesbian-cryptic-languages": ("antilanguages-calabar-lesbian-cryptic-languages/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "tvmaxwell-channel-description-code": ("tvmaxwell-channel-description-code/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "human760-bored-keyboard-symbol-cipher": ("human760-bored-keyboard-symbol-cipher/img/thumb_panel.png", (0, 100, 1200, 700), None),
    "this-is-the-link-base64-rot18-subreddit": ("this-is-the-link-base64-rot18-subreddit/img/thumb_panel.png", (0, 0, 1200, 800), None),
    "have-fun-decoding-this-sun-tse-code": ("have-fun-decoding-this-sun-tse-code/img/thumb_panel.png", (30, 25, 1395, 935), None),
    "harwick-resould-lisbon-1598-cipher": ("harwick-resould-lisbon-1598-cipher/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "mtc3-three-grandchildren-one-safe": ("mtc3-three-grandchildren-one-safe/img/page-en-3.png", (60, 615, 850, 1142), None),  # spoiler-free (challenge page, not thumb_panel.png)
    "decodeme-wingdings-do-not-use-google": ("decodeme-wingdings-do-not-use-google/img/thumb_panel.png", (0, 50, 1500, 900), None),
    "mikes-mic-lost-s3-recap-code": ("mikes-mic-lost-s3-recap-code/img/thumb_panel.png", (0, 0, 1500, 1000), None),
    "verdacht-random-code-name-acrostic": ("verdacht-random-code-name-acrostic/img/thumb_panel.png", (0, 0, 1200, 800), None),
    "observer-e381-butterfly-challenge": ("observer-e381-butterfly-challenge/src/c7b0r5oenj7i1.png", (0, 0, 1536, 1024), None),
    "bible-reference-newspaper-ads": ("bible-reference-newspaper-ads/img/Agony-Bible-4.png", (0, 0, 614, 409), None),
    "z340-unexplained-phenomena": ("z340-unexplained-phenomena/img/thumb_panel.png", (0, 0, 624, 416), None),
    "happy-new-year-ai-bounty": ("happy-new-year-ai-bounty/source.png", (20, 345, 700, 800), None),
    "somewhat-hard-cipher-three-alphabets": ("shot:", (93, 3768, 800, 3982), None),
    "verso-0591-subject-intake": ("verso-0591-subject-intake/src/reddit/0591-catbox.png", (200, 260, 1000, 1060), None),
    "jenny-kile-book-vigenere": ("shot:", (123, 257, 700, 373), None),
    "shady-loner-keyboard-string": ("shot:", (120, 2295, 560, 2520), None),
    "decote-it-please-initials": ("shot:", (112, 3922, 692, 4300), None),
    "observer-e381-seek-first-gate": ("observer-e381-seek-first-gate/src/d7nak6lr2u7i1.jpeg", (25, 25, 565, 385), None),
    "dad-text-message-cipher": ("shot:", (130, 4125, 830, 4440), None),
    "good-boy-glyph-letter": ("good-boy-glyph-letter/src/blro6fzvhv7i1.jpeg", (60, 60, 1110, 395), None),
    "minecraft-polish-experiment-letter": ("minecraft-polish-experiment-letter/src/page1.jpeg", (330, 940, 2520, 2400), None),
    "curious-base128-message": ("shot:", (128, 3534, 848, 4014), None),
    "alternating-caps-keyboard-smash": ("shot:", (112, 135, 832, 330), None),
    "panul-challenges-group-1": ("shot:", (105, 2025, 600, 2210), None),
    "cicada-3301-5-gram-school-sheet": ("shot:", (120, 240, 1080, 680), None),
    "monotone-cipher": ("shot:", (165, 2560, 905, 3040), None),
    "ipad-flick-keyboard-story-cipher": ("ipad-flick-keyboard-story-cipher/img/ipad_flick_key.png", (0, 0, 1200, 800), None),
    "nitectf-rsa-small-exponent": ("shot:", (135, 2938, 615, 3258), None),
    "unicode-pigpen-latin-message": ("shot:", (118, 4708, 718, 5108), None),
    "datasoft-qr-nonogram-puzzle": ("shot:", (118, 2618, 606, 3052), None),
    "f04cb-thread-pasted-comments": ("shot:", (520, 4112, 1080, 4460), None),
    "hermit-crab-stranger-letter": ("shot:", (116, 6880, 884, 7392), None),
    "bronze-plaque-crowned-figures": ("shot:", (160, 1906, 1040, 2489), None),
    "kriper2004-youtube-arg": ("kriper2004-youtube-arg/img/chain_point_of_no_return.png", (0, 0, 1280, 720), "auto"),
    "mod-l-challenge": ("mod-l-challenge/img/collage.png", (0, 0, 1200, 800), "auto"),
    "oculus-sapientiam-cipher": ("oculus-sapientiam-cipher/src/original.png", (0, 0, 2100, 1400), None),
    "chatelard-rune-poster": ("chatelard-rune-poster/poster_scan.jpg", (0, 0, 1932, 1288), None),
    "imhere009-notebook-script": ("imhere009-notebook-script/src/codes_18q794h_sample.jpeg", (210, 280, 1560, 1180), None),
    "deeper-youtube-arg": ("deeper-youtube-arg/img/spec/5O6_enochian.jpg", (0, 0, 840, 560), None),
    "jkaamaine-six-glyph-cipher": ("jkaamaine-six-glyph-cipher/src/img.jpg", (130, 400, 2330, 1867), None),
}


def screenshot(name, shot_dir):
    path = os.path.join(shot_dir, name + ".png")
    if not os.path.exists(path):
        page, height = SHOTS[name]
        url = "file://" + os.path.abspath(page)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--virtual-time-budget=6000", f"--window-size=1200,{height}",
                        f"--screenshot={path}", url],
                       check=True, stderr=subprocess.DEVNULL)
    return path


def fit_box(box, iw, ih):
    """Grow box to 3:2 about its centre; shift it to stay inside the image."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if bw / bh < W / H:
        bw = bh * W / H
    else:
        bh = bw * H / W
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    x0, y0 = cx - bw / 2, cy - bh / 2
    # slide back inside where the image is big enough
    if bw <= iw:
        x0 = min(max(x0, 0), iw - bw)
    if bh <= ih:
        y0 = min(max(y0, 0), ih - bh)
    return x0, y0, x0 + bw, y0 + bh


def build(name, shot_dir):
    src, box, pad = SPEC[name]
    if src == "shot:":
        im = Image.open(screenshot(name, shot_dir)).convert("RGB")
        box = tuple(2 * v for v in box)
    else:
        im = Image.open(src).convert("RGB")
    x0, y0, x1, y1 = fit_box(box, *im.size)
    if pad == "auto":
        pad = im.getpixel((1, 1))
    canvas = Image.new("RGB", (round(x1 - x0), round(y1 - y0)), pad or (255, 255, 255))
    # paste the part of the image that falls inside the box
    cx0, cy0 = max(0, round(x0)), max(0, round(y0))
    cx1, cy1 = min(im.width, round(x1)), min(im.height, round(y1))
    canvas.paste(im.crop((cx0, cy0, cx1, cy1)), (cx0 - round(x0), cy0 - round(y0)))
    thumb = canvas.resize((W, H), Image.LANCZOS)
    out = os.path.join(OUT, name + ".jpg")
    thumb.save(out, "JPEG", quality=85, optimize=True, progressive=True)
    return out


def main():
    if len(sys.argv) > 1:
        shot_dir = sys.argv[1]
        os.makedirs(shot_dir, exist_ok=True)
    else:
        shot_dir = tempfile.mkdtemp(prefix="readme-shots-")
    for name in SPEC:
        out = build(name, shot_dir)
        print(f"{out}  {os.path.getsize(out) // 1024} KB")


if __name__ == "__main__":
    main()
