"""Transcription of the framed Goodwill number poster (r/codes hrexsu, u/jonlemon, 2020-07-15).

Checked digit by digit against the photo i.redd.it/20ozyuvuhxa51.jpg (img/poster.jpg);
it agrees with OP's posted transcription. The three rows of nines were measured at
about 37 digits each from the glyph spacing.
"""
ROWS = [
    "9999999999999999999999999999999999999",
    "9999999999999999999999999999999999999",
    "9999999999999999999999999999999999999",
    "82456352444788954226654485652145563635",
    "75654869221455879963354125489632545564",
    "656587412356478899632115654889621582257",
    "546498795616651321568451321654856543336",
    "4532158532156696932121568631156547856134",
    "365469887961132525796133266541321365560",
    "278964532121354898545315789541321365485",
    "154563878651265489532123654865132125453",
]

# Body = the eight non-nine rows without their first digit (the 8..1 countdown column).
BODY_LINES = [r[1:] for r in ROWS[3:]]
BODY = "".join(BODY_LINES)

# Keypad coordinates (row, col). 0 on a numpad is the double-wide key under 1 and 2.
NUMPAD = {"7": (0, 0), "8": (0, 1), "9": (0, 2),
          "4": (1, 0), "5": (1, 1), "6": (1, 2),
          "1": (2, 0), "2": (2, 1), "3": (2, 2),
          "0": (3, 0.5)}
PHONE = {"1": (0, 0), "2": (0, 1), "3": (0, 2),
         "4": (1, 0), "5": (1, 1), "6": (1, 2),
         "7": (2, 0), "8": (2, 1), "9": (2, 2),
         "0": (3, 1)}
NUMROW = {d: (0, i) for i, d in enumerate("1234567890")}


def step_kind(a, b, layout=NUMPAD):
    """same / orth (edge neighbour) / diag (corner neighbour) / far."""
    if a == b:
        return "same"
    if layout is NUMPAD and "0" in (a, b):
        other = b if a == "0" else a
        return {"1": "orth", "2": "orth", "3": "diag"}.get(other, "far")
    (r1, c1), (r2, c2) = layout[a], layout[b]
    dr, dc = abs(r1 - r2), abs(c1 - c2)
    if dr + dc == 1:
        return "orth"
    if dr == 1 and dc == 1:
        return "diag"
    return "far"


if __name__ == "__main__":
    for r in ROWS:
        print(len(r), r)
    print("body digits", len(BODY))
