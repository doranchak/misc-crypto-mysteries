import sys, json
import parse590, swet
O090 = json.load(open(swet.SRC / "wires.json"))["369"]["order"]
O090B = O090[:19] + [O090[20], O090[19]] + O090[21:]


def grid(body, order=O090B, fill=3, show_addr=False):
    row = swet.invert(swet.stream(body), order, fill)
    W = len(order)
    lines = []
    for r in range(0, len(row), W):
        seg = row[r:r + W]
        digs = "".join(d for d, a in seg)
        prs = [digs[i:i + 2] for i in range(0, len(digs), 2)]
        txt = " ".join((swet.KEY.get(p, "?") if "?" not in p else "?").ljust(2) for p in prs)
        line = f"{r // W:2d} {' '.join(prs):34s} | {txt}"
        if show_addr:
            line += " | " + " ".join(a for d, a in seg if d == "?" )
        lines.append(line)
    return "\n".join(lines)


if __name__ == "__main__":
    _, b = parse590.body()
    print(grid(b, show_addr=True))
    print("".join(p[1] for p in swet.decode(b, O090B, 3)))
