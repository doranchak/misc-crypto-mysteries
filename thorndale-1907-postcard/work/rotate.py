# Step 0: turn the posted photo 180 degrees (reading orientation) -> img/rotated180.jpg
from PIL import Image
Image.open('src/reddit/ye7x50xjj7e91.jpg').rotate(180).save('img/rotated180.jpg', quality=90)
