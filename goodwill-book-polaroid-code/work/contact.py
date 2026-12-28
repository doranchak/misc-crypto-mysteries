"""Contact sheet of glyph crops (positions are hand-picked x-centres in the original photo)."""
import sys
from PIL import Image, ImageDraw
X = [287, 328, 362, 393, 427, 467, 503, 537, 570, 603,
     710, 737, 768, 803,
     920, 948, 982, 1027, 1070, 1110, 1152, 1187, 1220, 1253, 1283, 1317, 1355, 1390, 1420, 1455, 1492, 1528, 1560, 1590, 1626]
im = Image.open(sys.argv[1]).convert('RGB')
S = 4; W = 44; H = 150
sheet = Image.new('RGB', (12 * W * S, 3 * (H * S + 30)), 'white')
d = ImageDraw.Draw(sheet)
for i, x in enumerate(X):
    c = im.crop((x - W // 2, 1690, x + W // 2, 1690 + H)).resize((W * S, H * S), Image.LANCZOS)
    r, k = divmod(i, 12)
    sheet.paste(c, (k * W * S, r * (H * S + 30) + 30))
    d.text((k * W * S + 5, r * (H * S + 30) + 5), str(i + 1), fill='black')
sheet.save(sys.argv[2])
