"""Create anonymized, descriptive analysis from educational event log (stdlib only)."""
import json, csv, collections
from pathlib import Path
p=Path(__file__).resolve().parent/'veriler'
f=p/'olaylar.jsonl'
if not f.exists():
    print('Henüz kayıt yok. Önce main.py ile uygulamayı çalıştır.');raise SystemExit
rows=[]
for line in f.read_text(encoding='utf-8').splitlines():
    try: rows.append(json.loads(line))
    except json.JSONDecodeError: pass
by=collections.defaultdict(list)
for r in rows: by[(r.get('ogrenci_kodu',''),r.get('grup',''))].append(r)
with (p/'katilimci_ozeti.csv').open('w',encoding='utf-8-sig',newline='') as out:
    w=csv.writer(out);w.writerow(['ogrenci_kodu','grup','yanlis_parca','sira_hatasi','hatali_konumlandirma','tamamlanan_adim','ipucu','toplam_olay'])
    for (sid,group),rr in by.items():
        errs=collections.Counter(r.get('hata_turu') for r in rr if r.get('olay')=='montaj_hatasi')
        w.writerow([sid,group,errs['yanlis_parca_secimi'],errs['sira_hatasi'],errs['hatali_konumlandirma'],
                    sum(r.get('olay')=='montaj_adimi_tamamlandi' for r in rr),
                    sum(r.get('olay')=='ipucu_istendi' for r in rr),len(rr)])
print('Hazır:',p/'katilimci_ozeti.csv')
