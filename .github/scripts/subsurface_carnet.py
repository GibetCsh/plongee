#!/usr/bin/env python3
"""Convertit un dépôt git du cloud Subsurface en carnet JSON chiffré pour Scylio.

Usage : subsurface_carnet.py <dossier du dépôt Subsurface> <fichier de sortie> [commit source]

Le mot de passe de chiffrement est lu dans la variable d'environnement
SCYLIO_CARNET_PASSWORD (secret GitHub). Sans elle, rien n'est écrit : le carnet
ne doit jamais être publié en clair sur le dépôt public.

Format lu : celui de Subsurface (core/save-git.cpp) :
  AAAA/MM/[JJ-Voyage~xxxx/][[AAAA-]MM-]JJ-Jou-hh=mm=ss[~xxxx]/Dive-N + Divecomputer[-NNN]
  01-Divesites/Site-xxxxxxxx, et 00-Trip dans chaque dossier de voyage.
Chiffrement : AES-256-GCM, clé PBKDF2-HMAC-SHA256 (déchiffrée par WebCrypto dans Scylio).
"""
import base64
import json
import os
import re
import sys
from datetime import datetime, timezone

PBKDF2_ITER = 600_000
MAX_POINTS = 150  # points du profil gardés par plongée

DIVE_DIR = re.compile(r'^(?:(\d{4})-)?(?:(\d{2})-)?(\d{2})-[A-Za-z]{3}-(\d{2})[=:](\d{2})[=:](\d{2})(?:~[0-9a-f]+)?$')
SAMPLE = re.compile(r'^\s*(\d+):(\d{2})\s+(-?[\d.]+)m(?:\s+(-?[\d.]+)°C)?(.*)$')
PRESSURE = re.compile(r'\s(-?[\d.]+)bar:(\d+)')


def read(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        return f.read()


def strings(rest):
    """Chaînes entre guillemets d'une ligne (échappements \\ et \", suites de ligne avec tabulation)."""
    out, i = [], 0
    while True:
        i = rest.find('"', i)
        if i < 0:
            return out
        i += 1
        s = []
        while i < len(rest):
            c = rest[i]
            if c == '\\' and i + 1 < len(rest):
                s.append(rest[i + 1]); i += 2; continue
            if c == '"':
                i += 1; break
            if c == '\n' and i + 1 < len(rest) and rest[i + 1] == '\t':
                s.append('\n'); i += 2; continue
            s.append(c); i += 1
        out.append(''.join(s))


def lines(text):
    """Découpe en lignes logiques : une chaîne sur plusieurs lignes continue par une tabulation."""
    out = []
    for raw in text.split('\n'):
        if raw.startswith('\t') and out:
            out[-1] += '\n' + raw
        elif raw:
            out.append(raw)
    return out


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def unit(rest, suffix):
    m = re.match(r'\s*(-?[\d.]+)\s*' + re.escape(suffix), rest)
    return num(m.group(1)) if m else None


def minutes(rest):
    m = re.match(r'\s*(\d+):(\d{2})', rest)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def attrs(rest):
    """Attributs clé=valeur d'une ligne cylinder / weightsystem (valeurs entre guillemets possibles)."""
    out = {}
    for m in re.finditer(r'(\w+)=("(?:[^"\\]|\\.)*"|\S+)', rest):
        v = m.group(2)
        out[m.group(1)] = strings(v)[0] if v.startswith('"') else v
    return out


def split(line):
    k, _, rest = line.partition(' ')
    return k, rest


def parse_site(text):
    site = {}
    for line in lines(text):
        k, rest = split(line)
        if k == 'name':
            site['name'] = (strings(rest) or [''])[0]
        elif k == 'gps':
            p = rest.split()
            if len(p) >= 2 and num(p[0]) is not None and num(p[1]) is not None:
                site['gps'] = [round(num(p[0]), 6), round(num(p[1]), 6)]
        elif k == 'geo':
            g = strings(rest)
            if g:
                site.setdefault('geo', []).append(g[0])
    return site


def parse_trip(text):
    for line in lines(text):
        k, rest = split(line)
        if k == 'location':
            return (strings(rest) or [''])[0]
    return ''


def parse_dive(text, dive):
    for line in lines(text):
        k, rest = split(line)
        if k == 'duration':
            dive['dur'] = minutes(rest)
        elif k == 'rating':
            dive['rating'] = int(num(rest) or 0)
        elif k == 'visibility':
            dive['vis'] = int(num(rest) or 0)
        elif k == 'divesiteid':
            dive['_site'] = rest.strip().lower()
        elif k in ('buddy', 'divemaster', 'suit', 'notes', 'location'):
            v = (strings(rest) or [''])[0]
            if v:
                dive[{'divemaster': 'guide', 'location': '_loc'}.get(k, k)] = v
        elif k == 'tags':
            dive['tags'] = strings(rest)
        elif k == 'cylinder':
            a = attrs(rest)
            c = {}
            for key, short, suf in (('vol', 'vol', 'l'), ('workpressure', 'wp', 'bar'), ('start', 'start', 'bar'),
                                    ('end', 'end', 'bar'), ('o2', 'o2', '%'), ('he', 'he', '%')):
                if key in a:
                    v = num(a[key].rstrip(suf))
                    if v is not None:
                        c[short] = v
            if a.get('description'):
                c['desc'] = a['description']
            if a.get('use'):
                c['use'] = a['use']
            dive.setdefault('cyl', []).append(c)
        elif k == 'weightsystem':
            a = attrs(rest)
            w = num(a.get('weight', '').rstrip('kg'))
            if w:
                dive['lest'] = round(dive.get('lest', 0) + w, 1)
        elif k == 'watertemp':
            dive['wt'] = unit(rest, '°C')
        elif k == 'airtemp':
            dive['at'] = unit(rest, '°C')
        elif k == 'gps':
            p = rest.split()
            if len(p) >= 2:
                dive['_gps'] = [num(p[0]), num(p[1])]


def parse_dc(text):
    dc, samples, temps = {}, [], []
    for line in lines(text):
        m = SAMPLE.match(line)
        if m:
            t = int(m.group(1)) * 60 + int(m.group(2))
            d = num(m.group(3)) or 0
            samples.append((t, d))
            if m.group(4) is not None:
                temps.append(num(m.group(4)))
            for p in PRESSURE.finditer(m.group(5) or ''):
                dc.setdefault('_p', {}).setdefault(p.group(2), []).append(num(p.group(1)))
            continue
        k, rest = split(line)
        if k == 'model':
            dc['model'] = (strings(rest) or [''])[0]
        elif k == 'maxdepth':
            dc['max'] = unit(rest, 'm')
        elif k == 'meandepth':
            dc['avg'] = unit(rest, 'm')
        elif k == 'watertemp':
            dc['wt'] = unit(rest, '°C')
        elif k == 'airtemp':
            dc['at'] = unit(rest, '°C')
        elif k == 'duration':
            dc['dur'] = minutes(rest)
    dc['samples'] = samples
    if temps:
        dc['tmin'] = min(t for t in temps if t is not None)
    return dc


def downsample(samples):
    if len(samples) <= MAX_POINTS:
        pts = samples
    else:
        # garde le point le plus profond de chaque tranche pour ne pas lisser le max
        step = len(samples) / MAX_POINTS
        pts = []
        for i in range(MAX_POINTS):
            chunk = samples[int(i * step):int((i + 1) * step)] or [samples[-1]]
            pts.append(max(chunk, key=lambda s: s[1]))
        if pts[0] != samples[0]:
            pts.insert(0, samples[0])
        if pts[-1] != samples[-1]:
            pts.append(samples[-1])
    return [[t, round(d, 1)] for t, d in pts]


def mean_depth(samples):
    if len(samples) < 2:
        return None
    area = sum((t2 - t1) * (d1 + d2) / 2 for (t1, d1), (t2, d2) in zip(samples, samples[1:]))
    span = samples[-1][0] - samples[0][0]
    return area / span if span > 0 else None


def convert(root):
    sites, dives = {}, []
    sdir = os.path.join(root, '01-Divesites')
    if os.path.isdir(sdir):
        for name in os.listdir(sdir):
            if name.startswith('Site-'):
                sites[name[5:].lower()] = parse_site(read(os.path.join(sdir, name)))

    for year in sorted(os.listdir(root)):
        if not re.fullmatch(r'\d{4}', year):
            continue
        for month in sorted(os.listdir(os.path.join(root, year))):
            mdir = os.path.join(root, year, month)
            if not (re.fullmatch(r'\d{2}', month) and os.path.isdir(mdir)):
                continue
            for entry in sorted(os.listdir(mdir)):
                path = os.path.join(mdir, entry)
                if not os.path.isdir(path):
                    continue
                if DIVE_DIR.match(entry):
                    dives.append(dive_from_dir(path, entry, int(year), int(month), None))
                    continue
                trip = parse_trip(read(os.path.join(path, '00-Trip'))) if os.path.isfile(os.path.join(path, '00-Trip')) else ''
                for sub in sorted(os.listdir(path)):
                    if DIVE_DIR.match(sub) and os.path.isdir(os.path.join(path, sub)):
                        dives.append(dive_from_dir(os.path.join(path, sub), sub, int(year), int(month), trip or None))

    dives = [d for d in dives if d]
    for d in dives:
        sid = d.pop('_site', None)
        site = sites.get(sid) if sid else None
        if site:
            if site.get('name'):
                d['site'] = site['name']
            if site.get('gps'):
                d['gps'] = site['gps']
            if site.get('geo'):
                d['pays'] = site['geo'][0]
        loc = d.pop('_loc', None)
        if loc and 'site' not in d:
            d['site'] = loc
        gps = d.pop('_gps', None)
        if gps and 'gps' not in d and None not in gps:
            d['gps'] = [round(gps[0], 6), round(gps[1], 6)]
    dives.sort(key=lambda d: (d['date'], d['time']), reverse=True)
    return dives


def dive_from_dir(path, name, year, month, trip):
    m = DIVE_DIR.match(name)
    yy = int(m.group(1)) if m.group(1) else year
    mm = int(m.group(2)) if m.group(2) else month
    dive = {'date': f'{yy:04d}-{mm:02d}-{int(m.group(3)):02d}',
            'time': f'{m.group(4)}:{m.group(5)}'}
    if trip:
        dive['trip'] = trip
    files = sorted(os.listdir(path))
    for f in files:
        if f == 'Dive' or re.fullmatch(r'Dive-\d+', f):
            if f != 'Dive':
                dive['n'] = int(f[5:])
            parse_dive(read(os.path.join(path, f)), dive)
            break
    else:
        return None
    dcs = [f for f in files if f == 'Divecomputer' or re.fullmatch(r'Divecomputer-\d+', f)]
    if dcs:
        dc = parse_dc(read(os.path.join(path, dcs[0])))
        if dc.get('model'):
            dive['ordi'] = dc['model']
        if not dive.get('dur') and dc.get('dur'):
            dive['dur'] = dc['dur']
        smp = dc['samples']
        dive['max'] = dc.get('max') or (max(d for _, d in smp) if smp else None)
        dive['avg'] = dc.get('avg') or mean_depth(smp)
        if 'wt' not in dive:
            dive['wt'] = dc.get('wt', dc.get('tmin'))
        if 'at' not in dive and dc.get('at') is not None:
            dive['at'] = dc['at']
        if not dive.get('dur') and smp:
            dive['dur'] = smp[-1][0]
        if smp:
            dive['prof'] = downsample(smp)
        # pressions de début et de fin mesurées par l'ordi si le bloc ne les donne pas
        for i, (sensor, vals) in enumerate(sorted(dc.get('_p', {}).items())):
            cyl = dive.get('cyl') or []
            if i < len(cyl) and vals:
                cyl[i].setdefault('start', vals[0])
                cyl[i].setdefault('end', vals[-1])
    for k in ('max', 'avg', 'wt', 'at'):
        if dive.get(k) is not None:
            dive[k] = round(dive[k], 1)
        else:
            dive.pop(k, None)
    return dive


def encrypt(data, password):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=PBKDF2_ITER).derive(password.encode('utf-8'))
    ct = AESGCM(key).encrypt(iv, data, None)
    b64 = lambda b: base64.b64encode(b).decode('ascii')
    return {'v': 1, 'kdf': 'PBKDF2-SHA256', 'iter': PBKDF2_ITER, 'salt': b64(salt), 'iv': b64(iv), 'ct': b64(ct)}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    root, out = sys.argv[1], sys.argv[2]
    source = sys.argv[3] if len(sys.argv) > 3 else ''
    password = os.environ.get('SCYLIO_CARNET_PASSWORD', '')
    if not password:
        sys.exit('SCYLIO_CARNET_PASSWORD manquant : le carnet ne sera pas publié en clair.')
    dives = convert(root)
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    payload = json.dumps({'v': 1, 'sync': now, 'dives': dives}, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    doc = encrypt(payload, password)
    doc['sync'] = now
    doc['source'] = source  # identifiant du commit Subsurface, pour ne republier que s'il change
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with open(out, 'w') as f:
        json.dump(doc, f)
    print(f'{len(dives)} plongées, {len(payload) // 1024} Ko avant chiffrement')


if __name__ == '__main__':
    main()
