# Extract every text span with font, size, colour, flags and bbox from the PDF.
import sys, json, pymupdf
doc = pymupdf.open(sys.argv[1])
out = []
for pno, page in enumerate(doc):
    d = page.get_text("rawdict")
    for b in d["blocks"]:
        if b["type"] != 0:
            out.append({"page": pno+1, "type": "image", "bbox": b["bbox"]})
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                txt = "".join(c["c"] for c in s["chars"])
                out.append({"page": pno+1, "font": s["font"], "size": round(s["size"],2),
                            "color": s["color"], "flags": s["flags"], "bbox": [round(x,1) for x in s["bbox"]],
                            "text": txt})
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
print(len(out), "spans")
