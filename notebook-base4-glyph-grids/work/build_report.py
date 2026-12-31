#!/usr/bin/env python3
"""Build index.html for the notebook glyph-grid report.

  /opt/homebrew/bin/python3.11 work/analyze.py        # transcription + checks
  /opt/homebrew/bin/python3.11 work/build_report.py   # images + index.html

Makes images/paper.jpg (the sheet cropped out of the phone screenshot,
2x upscaled) and fills work/template.html with the transcription data and
the analysis output.
"""
import html
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAPER_BOX = (880, 40, 1240, 1000)   # crop of the 2340x1080 screenshot
SCALE = 2


def main():
    src = Image.open(os.path.join(ROOT, "images", "original-post-image.jpg")).convert("RGB")
    x0, y0, x1, y1 = PAPER_BOX
    paper = src.crop(PAPER_BOX).resize(((x1 - x0) * SCALE, (y1 - y0) * SCALE), Image.LANCZOS)
    paper.save(os.path.join(ROOT, "images", "paper.jpg"), "JPEG", quality=88)

    data = json.load(open(os.path.join(ROOT, "transcription.json"), encoding="utf-8"))
    data["paper"] = {"box": PAPER_BOX, "scale": SCALE, "w": paper.width, "h": paper.height}
    analysis = open(os.path.join(ROOT, "results", "analysis.txt"), encoding="utf-8").read()

    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    out = (tpl.replace("/*DATA*/", json.dumps(data, ensure_ascii=False))
              .replace("<!--ANALYSIS-->", html.escape(analysis)))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)
    print("index.html", len(out), "bytes; paper.jpg", paper.size)


if __name__ == "__main__":
    main()
