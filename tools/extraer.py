import json,sys
# uso: extraer.py <marcador_unico> <salida.json>
T='/root/.claude/projects/-home-claude/5b0c4a71-ee84-5f37-9724-bb02b10ca88a.jsonl'
mark,out=sys.argv[1],sys.argv[2]
for line in open(T):
    if mark not in line: continue
    o=json.loads(line)
    for tr in (o.get('toolUseResult') or []):
        t=tr.get('text','') if isinstance(tr,dict) else ''
        if t.startswith('"[[') and mark in t:
            end=t.index('"\n') + 1 if '"\n' in t else len(t)
            rows=json.loads(json.loads(t[:end]))
            json.dump(rows,open(out,'w'),ensure_ascii=False); print(len(rows)); sys.exit()
print('no encontrado')
