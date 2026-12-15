#!/usr/bin/env python3
"""Extract the S3E1..S3E23 episode title cards from short 1080p clips of the
Mike's Mic video "An appropriately unhinged recap of LOST (Season 3)" (YouTube rqaR-e2et3U).

Clips were cut with yt-dlp around each chapter start (see get_clips.sh); they are NOT
stored in the repo (copyright, size).  Usage:
    python3.11 extract_cards.py <clip_dir>        (clips named ep01.mp4 .. ep23.mp4)
Outputs (relative to this file):
    ../img/cards/epNN_card.jpg      normal title card (median of the steady card frames), 960x540
    ../img/cards/epNN_flash.jpg     the "flash" frame where the board turns into flat colour squares, 960x540
    ../img/boards/epNN_flash_board.png  full-resolution crop of the flash board (826x826 -> 413x413)
    ../img/codes/epNN_code.jpg      full-resolution crop of the 7-character corner code
    ../results/cards_log.txt
"""
import os, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'img')
os.makedirs(os.path.join(IMG, 'cards'), exist_ok=True)
os.makedirs(os.path.join(IMG, 'codes'), exist_ok=True)
os.makedirs(os.path.join(IMG, 'boards'), exist_ok=True)

BG = (slice(600, 880), slice(1000, 1900))      # empty stone texture (no text) on every card
BOARD = (slice(124, 944), slice(124, 956))      # inner black board
CODE = (slice(900, 1010), slice(1440, 1880))    # corner code
FBOARD = (slice(123, 949), slice(128, 954))     # exact 826x826 inner board (found on a flash frame)
HALF = lambda im: cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA)


def frames(path):
    cap = cv2.VideoCapture(path)
    while True:
        ok, f = cap.read()
        if not ok:
            break
        yield f
    cap.release()


def main(clipdir):
    ref = None
    log = []
    for n in range(1, int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 24):
        path = os.path.join(clipdir, 'ep%02d.mp4' % n)
        fs = list(frames(path))
        if ref is None:
            # reference stone texture: take the frame 5.5 s into clip 2 if present, else from this clip
            r = list(frames(os.path.join(clipdir, 'ep02.mp4')))[int(5.5 * 25)]
            ref = r[BG].astype(np.float32)
        d = np.array([np.abs(f[BG].astype(np.float32) - ref).mean() for f in fs])
        card_idx = [i for i, v in enumerate(d) if v < 12]
        if not card_idx:
            log.append('ep%02d: no card found (min diff %.1f)' % (n, d.min()))
            continue
        boards = np.stack([fs[i][BOARD].astype(np.float32) for i in card_idx])
        med = np.median(boards, axis=0)
        bd = np.array([np.abs(b - med).mean() for b in boards])
        flash = [card_idx[i] for i, v in enumerate(bd) if v > 8]
        steady = [card_idx[i] for i, v in enumerate(bd) if v <= 8]
        card = np.median(np.stack([fs[i] for i in steady]), axis=0).astype(np.uint8)
        cv2.imwrite(os.path.join(IMG, 'cards', 'ep%02d_card.jpg' % n), HALF(card), [cv2.IMWRITE_JPEG_QUALITY, 80])
        cv2.imwrite(os.path.join(IMG, 'codes', 'ep%02d_code.jpg' % n), card[CODE], [cv2.IMWRITE_JPEG_QUALITY, 92])
        # flash: group consecutive flash frames, keep the median of the longest run
        runs, cur = [], []
        for i in flash:
            if cur and i != cur[-1] + 1:
                runs.append(cur); cur = []
            cur.append(i)
        if cur:
            runs.append(cur)
        if runs:
            # every card flashes twice (39 frames, then 2 frames) with the same board; keep the long run
            run = max(runs, key=len)
            fl = np.median(np.stack([fs[i] for i in run]), axis=0).astype(np.uint8)
            cv2.imwrite(os.path.join(IMG, 'cards', 'ep%02d_flash.jpg' % n), HALF(fl), [cv2.IMWRITE_JPEG_QUALITY, 80])
            cv2.imwrite(os.path.join(IMG, 'boards', 'ep%02d_flash_board.png' % n),
                        cv2.resize(fl[FBOARD], (413, 413), interpolation=cv2.INTER_AREA))
        log.append('ep%02d: card frames %d (%.2f-%.2f s), flash runs %s' % (
            n, len(card_idx), card_idx[0] / 25, card_idx[-1] / 25,
            [(r[0] / 25, len(r)) for r in runs]))
        print(log[-1], flush=True)
    open(os.path.join(HERE, '..', 'results', 'cards_log.txt'), 'w').write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main(sys.argv[1])
