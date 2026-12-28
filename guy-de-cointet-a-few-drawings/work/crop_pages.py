"""Cut the u/YefimShifrin screencaps into one image per page (img/page_NN.jpg).
Usage: python3.11 -I work/crop_pages.py
"""
from PIL import Image
L = {'cwam4az6ruc81': ['01', '02', '03'], 'y6yvrwj7ruc81': ['04', '05', '06'], '2u6cdec8ruc81': ['07', '08', '09'],
     '4q0oeka9ruc81': ['15', '16', '17'], 'nf2rqrs9ruc81': ['18', '19', '20', '21']}
cols = [(20, 241), (250, 471), (480, 701), (710, 931)]
for f, pages in L.items():
    im = Image.open(f'src/reddit/{f}.jpg')
    for (x0, x1), p in zip(cols, pages):
        im.crop((x0, 20, x1, 410)).save(f'img/page_{p}.jpg', quality=92)
im = Image.open('src/reddit/a44jg1u8ruc81.jpg')
for (y0, y1), p in zip([(20, 241), (250, 471), (480, 701), (710, 931), (940, 1161)], ['10', '11', '12', '13', '14']):
    im.crop((20, y0, 410, y1)).save(f'img/page_{p}.jpg', quality=92)
print('ok')
