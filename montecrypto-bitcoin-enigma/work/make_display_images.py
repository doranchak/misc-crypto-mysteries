"""Copy + downscale the screenshots used in the report into img/ (fair-use excerpts, max 760 px wide).

Usage: python3.11 -I work/make_display_images.py <folder> <argss_img_dir> <gd_img_dir> <gd_rooms_dir>
"""
import os
import sys
from PIL import Image

root, A, G, R = sys.argv[1:5]
T = os.path.join(root, 'img', 'orig')  # original tweet images (fetched via cdn.syndication.twimg.com)
OUT = os.path.join(root, 'img')
MAP = [
    # (source dir, file, output name)
    (R, 'Room_Epilepsy.jpg', 'e01_room.jpg'), (A, 'image77.png', 'e01_maze_map.jpg'),
    (A, 'image70.png', 'e01_cube_words.jpg'), (G, '5mzuzwana.png', 'e01_solution.jpg'),
    (R, 'Outside.jpg', 'e02_room.jpg'), (A, 'image68.png', 'e02_topdown.jpg'),
    (R, 'White_Glass.jpg', 'e03_room.jpg'), (G, 'qlCtYy8h.jpg', 'e03_password.jpg'), (A, 'image65.png', 'e03_solution.png'),
    (R, 'Loud_Sky.jpg', 'e04_room.jpg'), (A, 'image63.png', 'e04_visible_stairs.jpg'),
    (A, 'image66.jpg', 'e04_jobwelldone.jpg'), (A, 'image6.png', 'e04_solution.png'),
    (R, 'Fairy.jpg', 'e05_room.jpg'), (A, 'image48.png', 'e05_spectrogram.jpg'),
    (R, 'Desk.jpg', 'e06_room.jpg'), (A, 'image26.png', 'e06_commit.jpg'),
    (R, 'Wooden_Pits.jpg', 'e07_room.jpg'), (G, 'i0Ph85y.png', 'e07_pit_words.jpg'), (A, 'image25.png', 'e07_disasm.jpg'),
    (R, 'Skulls.jpg', 'e08_room.jpg'), (A, 'image79.png', 'e08_0333.jpg'), (A, 'image18.png', 'e08_solution.jpg'),
    (R, '4_Doors.jpg', 'e09_room.jpg'), (A, 'image58.png', 'e09_braille_floor.jpg'), (A, 'image1.png', 'e09_braille_material.png'),
    (R, 'Parlor.jpg', 'e10_room.jpg'), (A, 'image46.png', 'e10_horses.jpg'), (A, 'image27.png', 'e10_solution.jpg'),
    (R, 'Rain_Room.jpg', 'e11_room.jpg'), (A, 'image38.png', 'e11_50280.jpg'), (A, 'image17.png', 'e11_temple.jpg'),
    (G, 'KKtwOwy.png', 'e11_grids.png'), (A, 'image44.png', 'e11_argss_table.png'),
    (R, 'Twitter.jpg', 'e12_statue.jpg'),
    (T, 'tweet_964464404598272000_mayor_2reprodukcja.jpg', 'e12_tweet_2reprodukcja.jpg'),
    (T, 'tweet_964465837372354560_mayor_0jaojenn.jpg', 'e12_tweet_0jaojenn.jpg'),
    (T, 'tweet_964466851244802050_mayor_4befons.jpg', 'e12_tweet_4befons.jpg'),
    (R, 'Frog_Jump.jpg', 'e13_room.jpg'), (G, 'npYHQXC.jpg', 'e13_solution.jpg'),
    (R, 'Server.jpg', 'e14_room.jpg'), (A, 'image14.png', 'e14_solution.jpg'),
    (R, 'Room_Robot.jpg', 'e15_room.jpg'),
    (R, 'Harry_Potter.jpg', 'e16_room.jpg'), (A, 'image74.png', 'e16_wall.jpg'), (A, 'image42.png', 'e16_achievement.png'),
    (R, 'Pi_Room.jpg', 'e17_room.jpg'), (A, 'image34.jpg', 'e17_qr.jpg'),
    (R, 'Blue_Room.jpg', 'e18_room.jpg'),
    (R, 'Candles.jpg', 'e19_room.jpg'), (A, 'image80.png', 'e19_vibractor.jpg'), (A, 'image10.png', 'e19_strings.jpg'),
    (A, 'image31.png', 'e19_ascii_hex.jpg'), (G, 'Colle.png', 'e19_solution.png'),
    (R, 'Meditate.jpg', 'e20_room.jpg'), (A, 'image50.png', 'e20_terminal.jpg'), (A, 'image9.png', 'e20_tweet.png'),
    (R, 'Routine.jpg', 'e21_room.jpg'), (A, 'image69.png', 'e21_solution.jpg'),
    (R, 'Binary.jpg', 'e22_room.jpg'), (A, 'image21.png', 'e22_window.png'),
    (R, 'Bedroom.jpg', 'e23_room.jpg'), (G, 'IqLLI9B.jpg', 'e23_solution.jpg'),
    (R, 'Lake-Waves.jpg', 'e24_room.jpg'), (A, 'image76.png', 'e24_konami_strings.png'), (A, 'image72.png', 'e24_solution.jpg'),
    (R, 'NotThisWay.jpg', 'pi_notthatway.jpg'), (A, 'image61.png', 'maze_map.jpg'), (A, 'image28.jpg', 'argss_logo.jpg'),
    (A, 'image7.png', 'hashcat_crack.png'), (A, 'image75.png', 'argss_gloss_table.png'), (A, 'image2.png', 'electrum_sweep.png'),
    (A, 'image3.png', 'e02_dots_capture.png'), (A, 'image73.png', 'e02_dots_decode.png'),
]
os.makedirs(OUT, exist_ok=True)
for d, f, o in MAP:
    im = Image.open(os.path.join(d, f))
    im = im.convert('RGBA' if o.endswith('.png') else 'RGB')
    if im.width > 760 and not o.startswith('e02_dots'):
        im = im.resize((760, round(im.height * 760 / im.width)), Image.LANCZOS)
    if o.endswith('.png'):
        im.save(os.path.join(OUT, o), optimize=True)
    else:
        im.save(os.path.join(OUT, o), quality=80, optimize=True)
    print(o, im.size)
