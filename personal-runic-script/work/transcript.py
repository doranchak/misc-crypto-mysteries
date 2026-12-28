# Image-verified transcription, one entry per manuscript line, using the OP's own letter labels
# (OP = u/TaxxieKab). Corrections vs. the OP's typed transcript are marked in CORRECTIONS.
LINES = [
 "abcbdebfgrbhijklmnopmdqsrpogfqsoi",
 "stkbulmrepbhks.soihmrpesrdovbroscbhc",
 "kepyfcjrobrxjmvykc.qsvmdbrbumksbrcwqykp",
 "oghksesoiabcchbwovbrqsfs2kqsdpajoi",
 "qscstvbznepyfoehirshvbrfspst3vgdbr",
 "kest4vbdqsp1roicwsh.nmoiabrmxh1yfcqs",
 "4qoihefspmvesjrp3espm51gkjcfgrbh",
 "jklmneoinsh1dvqsrqoi:_mg//jrpnqsam",
 "ves//bl6yffspta>hmr4joic./6g5jxrmg",
 "kqsx./7mcokqsh3s./",
]

import re
def tokens(line):
    return re.findall(r'//|:_|\./|[a-z0-9]|[.>]', line)
TOKENS = [tokens(l) for l in LINES]
PUNCT = {'.', '//', ':_', './', '>'}
