#!/usr/bin/env python3
"""Build deeper-youtube-arg/index.html from the entry table below + src/video_metadata.json."""
import json, os, html, datetime, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
meta = {m['id']: m for m in json.load(open(os.path.join(ROOT, 'src', 'video_metadata.json')))}

V = 'verified'      # re-done independently in this report
C = 'community'     # reported by commenters, not re-done here
O = 'open'          # unresolved

# steps: list of [op, arg]; ops understood by the in-page workbench
E = [
 # id, label(desc), steps, result, meaning, hidden, status, credit
 ('l79Ir9OGvX0','001',[['hex',None]],'secuti sunt','Latin "they followed"','','V','@mammon_is_god, @ryananimations5573'),
 ('bcx_3adQxeY','000',[],'a r o u n d','plain English (ceiling fan turning)','','V',''),
 ('baXN6sSgXYo','002',[],'culmus','Latin "stalk" (stem) &mdash; read as stalk/stalker','','V','@404UNFX'),
 ('S5eAfalp8gs','004',[['vig','POORYOU']],'metum','Latin "fear, dread"; key = song title "Poor You"','','V','@kostarau671'),
 ('PHcOs9058nA','003',[],'here','plain English; open-country landscape','Commenters proposed locations (39.047907,&minus;105.6391919 Colorado by @RyansColoradoRailProductions; 34.84119,&minus;100.42861 Texas by @dichlorobenzene8955); nothing on screen or in audio gives coordinates','C',''),
 ('AS1XL6q5djs','005',[],"kypw 'ixlavz",'<b>unsolved</b> &mdash; no song-title or dictionary key gives words (music: Boards of Canada "The Smallest Weird Number" per @404UNFX)','video shows a revolver','O',''),
 ('4KR118pqtdo','008',[],'l i s t e n','plain English','spectrogram at 23&ndash;28 s: <b>STEPHANIE ANN BAUMAN</b> <a href="#spec">[img]</a>','V','@tannerlacy7547'),
 ('8lGxxFzmFQA','007',[],'drop','plain English (storm-drain culvert)','','V',''),
 ('Ygh2CCRtlEk','009',[],'TWENTY FIVE','plain English','spectrogram 6&ndash;10 s: <b>EBSDZ BOEFSTPO</b> &rarr; Caesar &minus;1 &rarr; <b>DARCY ANDERSON</b>','V','@sour666, @jackm4628'),
 ('V2w4T9NeOj0','006',[],'finem','Latin "the end"','','V',''),
 ('2tq45gIMYGY','010',[],'mortem','Latin "death"','','V',''),
 ('gl2wODgsmIc','011',[],'s e l f','plain English','spectrogram 34&ndash;39 s: an <b>anglerfish</b> silhouette (the "angler" motif returns in 894 and its key ANGLER)','V','@tia1090, @pythonfurr'),
 ('UIXjfkm2ru0','012',[['hex',None]],'http://i.imgur.com/RiOlDnH.png','image URL (imgur removed it by May 2017; not archived)','per commenters the image carried a hex string &rarr; puu.sh/oZB5s/cab6d657ea.wav; that WAV (Wayback 2020) has <b>EDITH BERNICE LEHNERZ</b> in its spectrogram &mdash; WAV verified here, imgur step not recoverable','V','@estevantroi, @dichlorobenzene8955, @ethanbailey1760'),
 ('ZW4fulGbuDQ','013',[['vig','FAN']],'i loved all of them','key FAN (the ceiling fan of 000)','','V','@aaronkendo1054'),
 ('DLwktE8qrcw','028',[['vig','DISPOSE']],"it's not over",'key <b>DISPOSE</b> (found here; the "garbage disposal" key quoted in comments does not work)','','V','@bserk5 (plaintext); key: this report'),
 ('Imdv40kor6Y','035',[['vig','WATER']],'again','key WATER (song "Running Water")','','V','@bserk5, @janeka24'),
 ('UmPXE0jGyoQ','036',[['b64',None],['atbash',None],['vig','ONEFOURFIVE']],"SHE'S GONE",'Base64 &rarr; TFR\'C FRVQ &rarr; Atbash GUI\'X UIEJ &rarr; Vigen&egrave;re ONEFOURFIVE','','V','@greenlight2k (credits "BJA")'),
 ('QCjquncXZVo','037',[['b64',None],['vig','NERVOUSLOVE']],'WELTY','Base64 &rarr; JICOM &rarr; Vigen&egrave;re NERVOUSLOVE (meaning unclear)','','V','@Mi_KaruU'),
 ('9UCGl5vBiYg','038',[['vig','BRP']],'FORT COLLINS SOON','key BRP = Blue, Red, Purple (the three colours in the clip)','','V','@BloxHelper, @almupendeja9943'),
 ('MClgDhxIa_k','015',[],'r e l a p s e','plain English','','V',''),
 ('Dnpy14_0ouA','114',[['b64',None]],'wonderful','English','','V',''),
 ('TD5RkzRG6tY','148',[['hex',None]],'ITERUM','Latin "again"','spectrogram 51&ndash;56.6 s: <b>KARA NANCY NICHOLS</b>, then a sigil (Sigil of Lucifer per commenters)','V','@Mi_KaruU, @mousbeats9901'),
 ('9scwEqXWvpQ','---',[],'memoriae','Latin "of memory"','commenters say two codes in the clip give Pink Floyd "Mother" lyric lines &mdash; not re-checked','C','@briannanoelle04'),
 ('PyRsLkK1KCo','159',[],'inanis','Latin "empty, void"','','V',''),
 ('tmhTTPc2fo8','166',[['hex',None]],'desolation','English','commenters report faint Morse "PATRICIA ANN CORDOVA" &mdash; not re-checked','C','@cataryzed8969'),
 ('C7l2br5CxUE','014',[['vig','IMISSYOU']],'perpetuate','key IMISSYOU (song title)','','V','@EkbelOuanes'),
 ('hU-7eEPGO6g','017',[],'proxior','Latin "nearer"','','V',''),
 ('RdsZ8mkQFjY','---',[['vig','FOG']],'perdidit et sola','Latin "she lost, and alone"; key FOG (the foggy road)','','V','@EkbelOuanes, @moubeats271'),
 ('rAHa2J1mRj0','---',[['b64',None]],'https://puu.sh/vCdgt/4f3fdd6d14.jpg','image URL (Wayback 2020)','the image hides a dark Base64 block &rarr; Vigen&egrave;re DAYDREAM &rarr; <b>a letter signed "H."</b> <a href="#letter">[read]</a>','V','@hossambasha7909 (key), @nayoha772'),
 ('elqd34vjCOk','---',[['b64',None]],'dig','English','','V',''),
 ('3m_-RxBN1Jc','---',[['vig','GOODBYE'],['b64',None]],'https://puu.sh/xTDbZ/d5f4bd27d3.wav','Vigen&egrave;re GOODBYE on the Base64 letters, then Base64 (WAV gone, never archived)','description (after 55 blank lines): RGVrenp3dCBWIERuem8= &rarr; "Dekzzwt V Dnzo" &rarr; Vigen&egrave;re RETROSPECTIVE &rarr; <b>MARILEE R BURT</b>','V','@cataryzed8969'),
 ('C8jhjHnY4NM','284',[['b64',None]],'evlh','<b>unsolved</b> (4 letters: any key fits; comment guesses "tina", "cell")','','O',''),
 ('vv73UKyNTNw','288',[['b64',None]],'propius','Latin "nearer"','','V','@moubeats271'),
 ('Zyn11m4DHmM','302',[['b64',None],['bacon',None]],'LELANTOS','Base64 &rarr; 40 A/B &rarr; Bacon (26-letter) &rarr; Lelantos, Titan of moving unseen','','V','this report'),
 ('VmgiO1gEKKw','316',[['b64',None],['vig','WORLD']],'message','Base64 &rarr; isjddcs &rarr; Vigen&egrave;re WORLD','','V','@slaen1500'),
 ('F22WGH1EwSo','---',[['vig','MIRROR']],'occumbo','Latin "I meet death"; key MIRROR (Jandek "Down in a Mirror")','spectrogram 37&ndash;47 s: <b>700 BLOCK - MARIPOSA STREET</b>','V','@slaen1500, @thatGUYbehindthemask, @deanscott8165'),
 ('me9DEsonjfA','612',[['b64',None]],'ordinem mortis','Latin "the order of death"','','V','@Bountyhunterbane'),
 ('aW1vuBduT90','894',[['b64',None]],'death','English','audio = SSTV Scottie 1 &rarr; anglerfish + U1ZEIFhTRVRVWQ== &rarr; SVD XSETUY &rarr; Vigen&egrave;re ANGLER &rarr; <b>SIX MONTHS</b>','V','@PSIponies, @zrislaft933, @Unseen_warfare.'),
 ('3H4dvvhK8eE','live',[['b64',None]],'https://thinfi.com/6ls6','password-protected short link','<a href="#live">see the live-stream section</a>: NATO voice RECEIVE + Bacon beeps DISCIPLE','V','@vincecarr6372, @XenoghostTV, @MustyMouse, @shady4tv'),
 ('5O6dm5sILbk','---',[['b64',None],['vig','LSTF']],'https://puu.sh/CfQVn/c0f6737392.png','"peperit.png" (Latin "she gave birth"); Wayback 2019/2020','<a href="#main">see the main section</a>: SSTV &rarr; thinfi.com/6mi1; Enochian spectrogram','V','@kjsbomb, @shady4tv, @FluorescentApe (key LSTF)'),
 ('NBmovH4jFLk','',[['b64',None],['vig','REBIRTH']],'https://puu.sh/DGZ8D/8b73891417.jpg','still live; statement of "our mutual friend\'s passing" <a href="#rebirth">[read]</a>; key REBIRTH from the community post','spectrogram 43&ndash;46 s: a closed looped shape','V','this report (key); post text'),
]

def fmt_ts(m):
    t = m.get('timestamp')
    return datetime.datetime.utcfromtimestamp(t).strftime('%Y-%m-%d %H:%M') if t else m.get('upload_date', '')

rows = []
for i, (vid, lab, steps, res, meaning, hidden, st, credit) in enumerate(E, 1):
    m = meta[vid]
    sh = glob.glob(os.path.join(ROOT, 'img', 'sheets', '*_' + vid + '.jpg'))
    rows.append(dict(n=i, id=vid, label=lab, title=m['title'], date=fmt_ts(m), dur=m.get('duration'),
                     views=m.get('view_count'), comments=m.get('comment_count'), steps=steps, result=res,
                     meaning=meaning, hidden=hidden, status=st, credit=credit,
                     sheet=('img/sheets/' + os.path.basename(sh[0])) if sh else ''))

CLIPS = [
 ('5O6_enochian','5O6dm5sILbk last 3 s: four lines of Enochian script',3800,16500),
 ('148_kara_sigil','TD5RkzRG6tY end: KARA NANCY NICHOLS + sigil',0,16000),
 ('008_stephanie','4KR118pqtdo end: STEPHANIE ANN BAUMAN',0,3000),
 ('009_darcy','Ygh2CCRtlEk end: EBSDZ BOEFSTPO',0,3000),
 ('012_edith','puu.sh/oZB5s wav: EDITH BERNICE LEHNERZ',0,11000),
 ('aktlasa_mariposa','F22WGH1EwSo end: 700 BLOCK - MARIPOSA STREET',0,4000),
 ('011_anglerfish','gl2wODgsmIc end: anglerfish',0,4000),
 ('rebirth_loop','NBmovH4jFLk 43-46 s: looped shape',0,5000),
 ('live_loop','live stream: one 32 s loop (two-pitch Bacon beeps + NATO voice)',0,4000),
]

DATA = json.dumps(dict(rows=rows, clips=[dict(f=f, d=d, f0=a, f1=b) for f, d, a, b in CLIPS]), ensure_ascii=False)

LETTER = open(os.path.join(ROOT, 'src', 'letter_vCdgt_plaintext.txt'), encoding='utf-8').read()

TEMPLATE = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
out = TEMPLATE.replace('/*DATA*/null', DATA).replace('<!--LETTER-->', html.escape(LETTER))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out))
