"""Extrae un volcado PREFIJO+JSON guardado por la herramienta del navegador. uso: desde_salida.py <archivo> <PREFIJO> <salida.json>"""
import json, sys
raw = open(sys.argv[1]).read()
o, _ = json.JSONDecoder().raw_decode(raw)
t = o[0]['text']
s = json.JSONDecoder().raw_decode(t)[0] if t.startswith('"') else t
assert s.startswith(sys.argv[2]), s[:20]
rows = json.loads(s[len(sys.argv[2]):])
json.dump(rows, open(sys.argv[3], 'w'), ensure_ascii=False)
print(len(rows))
