"""Real, free-to-use photographs for a reel, with their licences written down.

  pictures.py find FOLDER "chocolate chip cookies" [more words...] [--from commons|nasa|openverse] [--any]
        searches, and makes FOLDER/pics/sheet.jpg with numbered thumbnails to look at
  pictures.py get FOLDER 3 cookie            saves number 3 as FOLDER/art/cookie.jpg and notes the credit in FOLDER/credits.txt

  pictures.py cut FOLDER cookie --box .3 .2 .7 .8 [--round | --oval] [--bare] [--as name]
        cuts the thing inside the box (fractions of the width and height) out of art/cookie.jpg -> art/cookie.png,
        with a white scissor edge (--bare: none). --round for bowls, plates, coins, planets.
        --oval trusts your box exactly, for when the background looks like the thing. Look at the result.

Without --any only pictures that need no credit are shown (public domain, CC0). With --any also "credit the author" ones (CC BY):
put the lines from credits.txt in the post's caption. Search gently: a few searches per reel. The libraries block heavy use for a day.
"""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
UA = {'User-Agent': 'reel-pictures/1.0 (generic script)'}


def ask(url, tries=3):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise SystemExit(f'{urllib.parse.urlparse(url).netloc} asks us to slow down. Use another source with --from, or try again tomorrow.')
            time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    return {}


def commons(q, n):
    base = 'https://commons.wikimedia.org/w/api.php?'
    info = dict(action='query', format='json', prop='imageinfo', iiprop='url|size|extmetadata|mime', iiurlwidth=420, iiextmetadatafilter='LicenseShortName|Artist|AttributionRequired')
    out, seen = [], set()
    name = q.strip().capitalize()
    ways = [dict(generator='search', gsrnamespace=6, gsrlimit=n * 2, gsrsearch=q + ' filetype:bitmap')] + \
           [dict(generator='categorymembers', gcmtype='file', gcmlimit=n * 2, gcmtitle='Category:' + c) for c in dict.fromkeys((name, name + 's', re.sub('s$', '', name), 'Quality images of ' + q.lower(), 'Featured pictures of ' + q.lower()))]
    for w in ways:
        d = ask(base + urllib.parse.urlencode({**info, **w}))
        for p in sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0)):
            i = (p.get('imageinfo') or [{}])[0]
            if p['title'] in seen or i.get('mime') not in ('image/jpeg', 'image/png') or min(i.get('width', 0), i.get('height', 0)) < 900:
                continue
            seen.add(p['title'])
            m = i.get('extmetadata', {})
            lic = m.get('LicenseShortName', {}).get('value', '?')
            who = re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', '')).strip()[:80]
            out.append(dict(title=p['title'][5:], thumb=i.get('thumburl') or i['url'], url=i['url'], licence=lic, who=who, page=i.get('descriptionurl', ''), size=f"{i['width']}x{i['height']}"))
        if len(out) >= n:
            break
    return out


def nasa(q, n):
    d = ask('https://images-api.nasa.gov/search?' + urllib.parse.urlencode(dict(q=q, media_type='image', page_size=n)))
    o = []
    for i in d.get('collection', {}).get('items', []):
        x, t = i['data'][0], i['links'][0]['href']
        o.append(dict(title=x['title'], thumb=t, url=re.sub(r'~\w+\.jpg$', '~orig.jpg', t), licence='NASA, public domain', who=x.get('photographer') or x.get('center', 'NASA'), page='https://images.nasa.gov/details/' + x['nasa_id'], size=''))
    return o


def openverse(q, n):
    d = ask('https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(dict(q=q, license_type='commercial,modification', page_size=min(20, n))))
    return [dict(title=r['title'] or '', thumb=r['thumbnail'], url=r['url'], licence=(r['license'] + ' ' + (r.get('license_version') or '')).upper().replace('PDM', 'public domain'), who=r.get('creator') or '', page=r.get('foreign_landing_url') or '', size=f"{r.get('width')}x{r.get('height')}") for r in d.get('results', [])]


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def cut(a):
    import paper as PP
    im = cv2.imdecode(np.fromfile(os.path.join(a.folder, 'art', a.words[0] + '.jpg'), np.uint8), 1)
    h, w = im.shape[:2]
    x0, y0, x1, y1 = (int(v * q) for v, q in zip(a.box, (w, h, w, h)))
    px, py = int((x1 - x0) * .12), int((y1 - y0) * .12)
    X0, Y0, X1, Y1 = max(0, x0 - px), max(0, y0 - py), min(w, x1 + px), min(h, y1 + py)
    c = im[Y0:Y1, X0:X1]
    k = a.size / max(c.shape[:2])
    c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    H, W = c.shape[:2]
    b = [int((v - o) * k) for v, o in ((x0, X0), (y0, Y0), (x1, X0), (y1, Y0))]
    m = np.full((H, W), cv2.GC_BGD, np.uint8)
    if a.round:
        mid, ax = ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), ((b[2] - b[0]) // 2, (b[3] - b[1]) // 2)
        cv2.ellipse(m, mid, (int(ax[0] * 1.03), int(ax[1] * 1.03)), 0, 0, 360, cv2.GC_PR_BGD, -1)
        cv2.ellipse(m, mid, (int(ax[0] * .97), int(ax[1] * .97)), 0, 0, 360, cv2.GC_PR_FGD, -1)
        cv2.ellipse(m, mid, (int(ax[0] * .86), int(ax[1] * .86)), 0, 0, 360, cv2.GC_FGD, -1)
    else:
        m[b[1]:b[3], b[0]:b[2]] = cv2.GC_PR_FGD
        cv2.ellipse(m, ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), ((b[2] - b[0]) // 7, (b[3] - b[1]) // 7), 0, 0, 360, cv2.GC_FGD, -1)
    if a.oval:
        m[:] = cv2.GC_BGD
        cv2.ellipse(m, ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), ((b[2] - b[0]) // 2, (b[3] - b[1]) // 2), 0, 0, 360, cv2.GC_FGD, -1)
    else:
        cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((m == 1) | (m == 3)).astype(np.uint8)
    f = cv2.morphologyEx(cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    n, l, st, _ = cv2.connectedComponentsWithStats(f)
    f = (l == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    hole = cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    cv2.drawContours(f, hole, -1, 1, -1)
    al = np.clip((cv2.GaussianBlur(f.astype(np.float32), (0, 0), 3) - .5) * 4 + .5, 0, 1)
    rgb = c[..., ::-1].astype(np.float32) / 255
    o = PP.rgba(rgb, al) if a.bare else PP.cut(rgb, al, 13, 2.6, 4)
    ys, xs = np.where(o[..., 3] > 8)
    o = o[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
    out = os.path.join(a.folder, 'art', (a.name or a.words[0]) + '.png')
    cv2.imencode('.png', o[..., [2, 1, 0, 3]])[1].tofile(out)
    print(out, o.shape[1], 'x', o.shape[0])


free = lambda l: any(k in l.lower() for k in ('public domain', 'cc0', 'nasa', 'no restrictions', 'pd'))
by = lambda l: re.match(r'(cc[ -])?by[ -]?\d', l.lower()) is not None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['find', 'get', 'cut'])
    ap.add_argument('folder')
    ap.add_argument('words', nargs='+')
    ap.add_argument('--from', dest='src', default='commons', choices=['commons', 'nasa', 'openverse'])
    ap.add_argument('--any', action='store_true')
    ap.add_argument('-n', type=int, default=16)
    ap.add_argument('--box', type=float, nargs=4, default=[.05, .05, .95, .95])
    ap.add_argument('--round', action='store_true')
    ap.add_argument('--oval', action='store_true')
    ap.add_argument('--bare', action='store_true')
    ap.add_argument('--as', dest='name')
    ap.add_argument('--size', type=int, default=1100)
    a = ap.parse_args()
    if a.what == 'cut':
        return cut(a)
    d = os.path.join(a.folder, 'pics')
    os.makedirs(d, exist_ok=True)
    lst = os.path.join(d, 'list.json')
    if a.what == 'find':
        q = ' '.join(a.words)
        r = dict(commons=commons, nasa=nasa, openverse=openverse)[a.src](q, a.n * 3)
        k = [x for x in r if free(x['licence']) or (a.any and by(x['licence']))][:a.n]
        print(f'{len(r)} found, {len(k)} usable' + ('' if a.any or len(k) == len(r) else ' without credit (add --any to see those that need one)'))
        T = []
        for i, x in enumerate(k, 1):
            try:
                im = cv2.imdecode(np.frombuffer(fetch(x['thumb']), np.uint8), 1)
                s = 300 / max(im.shape[:2])
                im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            except Exception:
                im = np.zeros((300, 300, 3), np.uint8)
            c = np.full((330, 306, 3), 30, np.uint8)
            c[28:28 + im.shape[0], 3:3 + im.shape[1]] = im
            cv2.putText(c, str(i), (6, 22), 0, .75, (0, 230, 255), 2, cv2.LINE_AA)
            T.append(c)
            print(f"{i:2d}  {x['licence']:22s} {x['size']:11s} {x['title'][:70]}  {x['who'][:36]}")
            time.sleep(.15)
        json.dump(k, open(lst, 'w', encoding='utf-8'), indent=1)
        if T:
            while len(T) % 6:
                T.append(np.full((330, 306, 3), 30, np.uint8))
            cv2.imencode('.jpg', np.vstack([np.hstack(T[i:i + 6]) for i in range(0, len(T), 6)]))[1].tofile(os.path.join(d, 'sheet.jpg'))
            print('look at', os.path.join(d, 'sheet.jpg'))
    else:
        x = json.load(open(lst, encoding='utf-8'))[int(a.words[0]) - 1]
        im = cv2.imdecode(np.frombuffer(fetch(x['url']), np.uint8), 1)
        if max(im.shape[:2]) > 3200:
            s = 3200 / max(im.shape[:2])
            im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        os.makedirs(os.path.join(a.folder, 'art'), exist_ok=True)
        p = os.path.join(a.folder, 'art', a.words[1] + '.jpg')
        cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 94])[1].tofile(p)
        with open(os.path.join(a.folder, 'credits.txt'), 'a', encoding='utf-8') as f:
            f.write(f"{a.words[1]}: \"{x['title']}\" by {x['who'] or 'unknown'}, {x['licence']}, {x['page']}{'' if free(x['licence']) else '   <- NEEDS CREDIT in the caption'}\n")
        print(p, im.shape[1], 'x', im.shape[0], '|', x['licence'])


if __name__ == '__main__':
    main()
