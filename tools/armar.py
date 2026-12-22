"""Une reseñas scrapeadas de Google Maps en data/resenas.json.
uso: armar.py <tienda> <raw.json> <fecha_scrape_iso> [rating] [total]
Para reseñas ya conocidas conserva la fecha calculada antes (es más precisa)."""
import json, re, sys, datetime, os
tienda, raw, cuando = sys.argv[1], sys.argv[2], sys.argv[3]
rating = float(sys.argv[4]) if len(sys.argv) > 4 else None
total = int(sys.argv[5]) if len(sys.argv) > 5 else None
base = datetime.datetime.fromisoformat(cuando)
NUM = {'un': 1, 'una': 1}
RESP = re.compile(r'(?i)equipo decathlon|gracias por (su|calificarnos|compartir|tomarse|elegirnos)|valoraci[oó]n es muy importante|agradecemos mucho|sentimos mucho que su visita')
def dias(rel):
    t = rel.lower().replace('hace', '').replace('\xa0', ' ').strip()
    m = re.match(r'(\d+|un|una)\s+(\w+)', t)
    if not m: return 0
    n = NUM.get(m.group(1)) or int(m.group(1)); u = m.group(2)
    if u.startswith(('segundo', 'minuto', 'hora')): return 0
    if u.startswith('día') or u.startswith('dia'): return n
    # "hace 2 semanas/meses/años" abarca hasta la unidad siguiente: se usa el punto medio
    if u.startswith('semana'): return 7 * n
    if u.startswith('mes'): return 30 * n + 15
    if u.startswith('año'): return 365 * n + 182
    return 0
def precision(rel):
    t = rel.lower()
    if 'año' in t: return 'año'
    if 'mes' in t: return 'mes'
    return None
def fecha(rel):
    h = rel.lower()
    if 'hora' in h or 'minuto' in h:
        horas = int(re.search(r'\d+', h).group()) if re.search(r'\d+', h) else 1
        return (base - datetime.timedelta(hours=horas)).date().isoformat()
    return (base - datetime.timedelta(days=dias(rel))).date().isoformat()
ruta = 'data/resenas.json'
D = json.load(open(ruta)) if os.path.exists(ruta) else {'tiendas': [], 'resenas': []}
prev = {r['id']: r for r in D['resenas']}
nuevas = 0
for rid, autor, est, rel, texto, resp in json.load(open(raw)):
    rel = re.sub(r'(?i)fecha de edición:\s*', '', rel.replace('\xa0', ' '))
    rel = re.sub(r'(?i)^hace\s+', '', rel).strip()
    # versiones viejas del scraper tomaban la respuesta de la tienda como texto
    if resp and RESP.search(texto or ''): texto = ''
    key = tienda[:2].upper() + '-' + rid
    r = {'id': key, 't': tienda, 'a': autor, 'e': int(est), 'f': fecha(rel), 'r': rel, 'x': texto, 's': int(resp)}
    if precision(rel): r['p'] = precision(rel)
    old = prev.get(key)
    # se conserva la fecha anterior si era igual o más precisa
    rango = {None: 0, 'mes': 1, 'año': 2}
    if old and rango[old.get('p')] <= rango[r.get('p')]:
        r['f'], r['r'] = old['f'], old['r']
        if old.get('p'): r['p'] = old['p']
        else: r.pop('p', None)
    if not old: nuevas += 1
    prev[key] = r
D['resenas'] = sorted(prev.values(), key=lambda r: (r['f'], r['id']), reverse=True)
info = next((t for t in D['tiendas'] if t['nombre'] == tienda), None)
if not info: info = {'nombre': tienda}; D['tiendas'].append(info)
MAPS = {'Tres Cruces': 'https://www.google.com/maps/search/Decathlon+Tres+Cruces+Montevideo',
        'Punta Carretas': 'https://www.google.com/maps/search/Decathlon+Punta+Carretas+Montevideo',
        'Car One': 'https://www.google.com/maps/search/Decathlon+Car+One+Ciudad+de+la+Costa',
        'Punta del Este': 'https://www.google.com/maps/search/Decathlon+Car+One+Punta+del+Este+tienda+de+ropa+de+deportes'}
if tienda in MAPS: info['maps'] = MAPS[tienda]
if rating: info['rating'] = rating
if total: info['total'] = total
fs = [r['f'] for r in D['resenas'] if r['t'] == tienda]
info['desde'] = min(fs) if fs else cuando[:10]
info['actualizado'] = cuando
D['actualizado'] = max(t.get('actualizado', cuando) for t in D['tiendas'])
json.dump(D, open(ruta, 'w'), ensure_ascii=False, separators=(',', ':'))
print(tienda, 'nuevas:', nuevas, 'total tienda:', len(fs), 'total:', len(D['resenas']))
