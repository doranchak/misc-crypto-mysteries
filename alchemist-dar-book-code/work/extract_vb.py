# Extract vBulletin posts (author, date, text, images) from saved tweleve.org thread pages.
import sys, re, html, os, json, glob
src = sys.argv[1]; outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
allposts = {}
for f in sorted(glob.glob(os.path.join(src, '*.html'))):
    s = open(f, encoding='latin-1', errors='replace').read()
    t = re.search(r'<title>([^<]*)', s)
    title = html.unescape(t.group(1)).replace(' - Tweleve.org','').strip() if t else ''
    posts = []
    for m in re.finditer(r'id="postmenu_(\d+)".*?class="bigusername"[^>]*>(.*?)</a>', s, re.S):
        pid = m.group(1); user = re.sub(r'<[^>]+>','',m.group(2))
        # date: look backwards for the post header date
        pre = s[max(0,m.start()-3000):m.start()]
        d = re.findall(r'<!-- status icon and date -->(.*?)<!-- / status icon and date -->', pre, re.S)
        date = re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',d[-1])).strip() if d else ''
        mm = re.search(r'id="post_message_%s">(.*?)</div>\s*<!-- / message -->' % pid, s[m.end():], re.S)
        if not mm:
            mm = re.search(r'id="post_message_%s">(.*?)</div>' % pid, s[m.end():], re.S)
        body = mm.group(1) if mm else ''
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', body)
        txt = re.sub(r'<br\s*/?>','\n',body)
        txt = re.sub(r'<div[^>]*class="smallfont"[^>]*>Quote:</div>','[QUOTE] ',txt)
        txt = re.sub(r'<[^>]+>','',txt)
        txt = html.unescape(txt)
        txt = re.sub(r'[ \t]+',' ',txt); txt = re.sub(r'\n\s*\n+','\n',txt).strip()
        posts.append({'id':pid,'user':user,'date':date,'text':txt,'images':[i for i in imgs if 'smilies' not in i]})
    if not posts:
        # vBulletin 4 markup
        for m in re.finditer(r'<li class="postbit[^"]*" id="post_(\d+)">', s):
            pid=m.group(1); seg=s[m.end():]
            nxt=re.search(r'<li class="postbit[^"]*" id="post_\d+">', seg)
            seg=seg[:nxt.start()] if nxt else seg
            d=re.search(r'<span class="date">(.*?)</span>', seg, re.S)
            date=re.sub(r'<[^>]+>','',d.group(1)).replace('&nbsp;',' ').strip() if d else ''
            u=re.search(r'class="username[^"]*"[^>]*>(.*?)</a>', seg, re.S)
            user=re.sub(r'<[^>]+>','',u.group(1)).strip() if u else ''
            mm=re.search(r'id="post_message_%s">(.*?)</blockquote>' % pid, seg, re.S)
            body=mm.group(1) if mm else ''
            imgs=re.findall(r'<img[^>]+src="([^"]+)"', body)
            txt=re.sub(r'<br\s*/?>','\n',body); txt=re.sub(r'<[^>]+>','',txt); txt=html.unescape(txt)
            txt=re.sub(r'[ \t]+',' ',txt); txt=re.sub(r'\n\s*\n+','\n',txt).strip()
            posts.append({'id':pid,'user':user,'date':date,'text':txt,'images':[i for i in imgs if 'smilies' not in i]})
    name = os.path.basename(f).replace('http___tweleve.org_80_secrets-alchemist-dar_','').replace('http___tweleve.org_secrets-alchemist-dar_','').replace('.html.html','')
    with open(os.path.join(outdir, name + '.txt'),'w') as o:
        o.write('# ' + title + '\n# source: ' + os.path.basename(f) + '\n\n')
        for p in posts:
            o.write('--- %s | %s | post %s\n%s\n' % (p['user'], p['date'], p['id'], p['text']))
            if p['images']: o.write('[images: ' + ' '.join(p['images']) + ']\n')
            o.write('\n')
    allposts[name] = {'title': title, 'posts': posts}
json.dump(allposts, open(os.path.join(outdir, '_all.json'),'w'), indent=0)
print(len(allposts), 'pages', sum(len(v['posts']) for v in allposts.values()), 'posts')
