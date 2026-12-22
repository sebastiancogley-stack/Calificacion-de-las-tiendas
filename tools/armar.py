"""Une reseñas scrapeadas de Google Maps en data/resenas.json.
uso: armar.py <tienda> <raw.json> <fecha_scrape_iso> [nota] [total]

<raw.json> es una lista en el orden de Google Maps («Más recientes»):
[id, autor, estrellas, fecha_relativa, texto, respondida].
Google solo da fechas relativas («hace 2 meses», «hace 3 años»). Como la lista viene
ordenada de la más nueva a la más vieja, dentro de cada tramo («hace 2 años» = entre 2 y 3
años atrás) las fechas se reparten según la posición. Una reseña ya guardada conserva su
fecha si la anterior era igual o más precisa."""
import json, re, sys, datetime, os
tienda, raw, cuando = sys.argv[1], sys.argv[2], sys.argv[3]
rating = float(sys.argv[4]) if len(sys.argv) > 4 else None
total = int(sys.argv[5]) if len(sys.argv) > 5 else None
base = datetime.datetime.fromisoformat(cuando)
NUM = {'un': 1, 'una': 1}
RESP = re.compile(r'(?i)equipo decathlon|gracias por (su|calificarnos|compartir|tomarse|elegirnos)|valoraci[oó]n es muy importante|agradecemos mucho|sentimos mucho que su visita')
MAPS = {'Tres Cruces': 'https://www.google.com/maps/search/Decathlon+Tres+Cruces+Montevideo',
        'Punta Carretas': 'https://www.google.com/maps/search/Decathlon+Punta+Carretas+Montevideo',
        'Car One': 'https://www.google.com/maps/search/Decathlon+Car+One+Ciudad+de+la+Costa',
        'Punta del Este': 'https://www.google.com/maps/search/Decathlon+Car+One+Punta+del+Este+tienda+de+ropa+de+deportes'}

def limpiar(rel):
    rel = rel.replace('\xa0', ' ')
    rel = re.sub(r'(?i)fecha de edición:\s*|^editado\s*', '', rel.strip())
    return re.sub(r'(?i)^hace\s+', '', rel).strip()

def ventana(rel):
    """(desde, hasta) en días hacia atrás que abarca la fecha relativa."""
    t = rel.lower()
    m = re.match(r'(\d+|un|una)\s+(\w+)', t)
    if not m: return (0, 0)
    n = NUM.get(m.group(1)) or int(m.group(1)); u = m.group(2)
    if u.startswith(('segundo', 'minuto', 'hora')): return (0, 0)
    if u.startswith(('día', 'dia')): return (n, n)
    if u.startswith('semana'): return (7 * n, 7 * n + 6)
    if u.startswith('mes'): return (30 * n, 30 * n + 29)
    if u.startswith('año'): return (365 * n, 365 * n + 364)
    return (0, 0)

def precision(rel):
    t = rel.lower()
    return 'año' if 'año' in t else 'mes' if 'mes' in t else None

filas = json.load(open(raw))
# posición de cada reseña dentro de su tramo de fecha relativa
tramos = {}
for f in filas: tramos.setdefault(limpiar(f[3]), []).append(f[0])
pos = {}
for rel, ids in tramos.items():
    for i, rid in enumerate(ids): pos[rid] = (i + 0.5) / len(ids)

ruta = 'data/resenas.json'
D = json.load(open(ruta)) if os.path.exists(ruta) else {'tiendas': [], 'resenas': []}
prev = {r['id']: r for r in D['resenas']}
rango = {None: 0, 'mes': 1, 'año': 2}
nuevas = 0
for rid, autor, est, rel, texto, resp in filas:
    rel = limpiar(rel)
    if resp and RESP.search(texto or ''): texto = ''  # respuesta de la tienda tomada como texto
    d0, d1 = ventana(rel)
    dias = d0 + (d1 - d0) * pos[rid]
    if 'hora' in rel or 'minuto' in rel:
        h = int(re.search(r'\d+', rel).group()) if re.search(r'\d+', rel) else 1
        fecha = (base - datetime.timedelta(hours=h)).date().isoformat()
    else:
        fecha = (base - datetime.timedelta(days=round(dias))).date().isoformat()
    key = tienda[:2].upper() + '-' + rid
    r = {'id': key, 't': tienda, 'a': autor, 'e': int(est), 'f': fecha, 'r': rel, 'x': texto, 's': int(resp)}
    if precision(rel): r['p'] = precision(rel)
    old = prev.get(key)
    if old and rango[old.get('p')] < rango[r.get('p')]:
        r['f'], r['r'] = old['f'], old['r']
        if old.get('p'): r['p'] = old['p']
        else: r.pop('p', None)
    if not old: nuevas += 1
    prev[key] = r
D['resenas'] = sorted(prev.values(), key=lambda r: (r['f'], r['id']), reverse=True)
info = next((t for t in D['tiendas'] if t['nombre'] == tienda), None)
if not info: info = {'nombre': tienda}; D['tiendas'].append(info)
if tienda in MAPS: info['maps'] = MAPS[tienda]
APERTURA = {'Car One': '2021-11-12'}  # para avisar si falta historial
if tienda in APERTURA: info['inicioReal'] = APERTURA[tienda]
if rating: info['rating'] = rating
if total: info['total'] = total
fs = [r['f'] for r in D['resenas'] if r['t'] == tienda]
info['desde'] = min(fs) if fs else cuando[:10]
info['actualizado'] = cuando
D['actualizado'] = max(t.get('actualizado', cuando) for t in D['tiendas'])
json.dump(D, open(ruta, 'w'), ensure_ascii=False, separators=(',', ':'))
print(tienda, 'nuevas:', nuevas, 'total tienda:', len(fs), 'total:', len(D['resenas']))
