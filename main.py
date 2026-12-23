"""DonanımLab | Python + Ursina educational hardware assembly research prototype.
Run: pip install -r requirements.txt && python main.py
This is a native Python desktop application, not the uploaded HTML's original renderer.
"""
from ursina import *
from pathlib import Path
from datetime import datetime, timezone
import json, time, csv, os

APP = Ursina(borderless=False, title='DonanımLab Python | TÜBİTAK 2209-A', development_mode=False)
window.color = color.rgb(13, 19, 28)
window.size = (1280, 800)
window.fps_counter.enabled = False
camera.orthographic = True
camera.fov = 18
camera.position = (0, 10, -23)
camera.look_at((0, 0, 0))

DATA_DIR = Path(__file__).resolve().parent / 'veriler'
DATA_DIR.mkdir(exist_ok=True)
LOG_FILE = DATA_DIR / 'olaylar.jsonl'
TEST_FILE = DATA_DIR / 'test_sonuclari.csv'

PIECES = [
    ('Anakart', 'Bileşenleri birbirine bağlayan ana devre kartı.'),
    ('İşlemci (CPU)', 'Komutları işler ve hesaplamaları gerçekleştirir.'),
    ('RAM', 'Çalışan programların geçici verilerini tutar.'),
    ('SSD', 'Dosyaları kalıcı olarak depolar.'),
    ('Ekran Kartı (GPU)', 'Grafikleri ve görüntüleri işler.'),
    ('Güç Kaynağı (PSU)', 'Bileşenlere elektrik gücü sağlar.'),
    ('İşlemci Soğutucusu', 'İşlemcideki ısıyı uzaklaştırır.'),
    ('Kasa Fanı', 'Kasa içindeki hava akışını sağlar.'),
    ('SATA Kablosu', 'Depolama birimleriyle veri bağlantısı kurar.'),
    ('PCIe Yuvası', 'Ekran kartı gibi genişleme kartlarını bağlar.'),
    ('CMOS Pili', 'Saat ve bazı BIOS ayarlarını korumaya yardımcı olur.'),
    ('CPU_FAN Bağlantısı', 'İşlemci fanına güç ve kontrol bağlantısı sağlar.'),
]
# Educational assembly progression. Real component compatibility and detailed mounting are simplified.
ASSEMBLY = [
    ('Anakart', 'Kasa içindeki anakart yuvası'),
    ('İşlemci (CPU)', 'Anakart üzerindeki CPU soketi'),
    ('RAM', 'Bellek (DIMM) yuvası'),
    ('SSD', 'SSD montaj alanı'),
    ('İşlemci Soğutucusu', 'CPU üzerindeki soğutucu alanı'),
    ('Ekran Kartı (GPU)', 'PCIe genişleme yuvası'),
    ('Güç Kaynağı (PSU)', 'Güç kaynağı alanı'),
    ('Kasa Fanı', 'Ön fan bölümü'),
]
QUESTIONS = [
    ('Bilgisayarın işlemleri yürüten temel birimi hangisidir?', ['İşlemci (CPU)', 'RAM', 'SSD', 'Fan'], 0),
    ('Geçici bellek hangisidir?', ['SSD', 'RAM', 'PSU', 'Kasa'], 1),
    ('Kalıcı depolama için hangisi kullanılır?', ['SSD', 'CPU', 'Fan', 'Soket'], 0),
    ('Grafikleri işleyen birim hangisidir?', ['Anakart', 'GPU', 'RAM', 'PSU'], 1),
    ('Güç dağıtımını sağlayan parça hangisidir?', ['CPU', 'SSD', 'PSU', 'RAM'], 2),
    ('RAM hangi yuvaya takılır?', ['PCIe', 'DIMM', 'SATA güç', 'CPU_FAN'], 1),
    ('İşlemci soğutucusunun görevi nedir?', ['Veri saklamak', 'Isıyı uzaklaştırmak', 'Görüntü üretmek', 'Ağ bağlamak'], 1),
    ('Ekran kartı hangi genişleme yuvasına yerleştirilir?', ['DIMM', 'CPU', 'PCIe', 'USB'], 2),
]

S = dict(student='', group='masaustu', stage='welcome', lesson_index=0, assembly_index=0,
         selected=None, errors=0, retries=0, start=time.monotonic(), first_action=None,
         question=0, score=0, test_type='on_test', hints=0)
ui_nodes = []
world_nodes = []

def utc():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')

def log(event, **extra):
    data = dict(zaman=utc(), ogrenci_kodu=S['student'], grup=S['group'],
                oturum=S['stage'], adim=S['assembly_index'] + 1,
                olay=event, ilk_eyleme_kadar_sure_sn=S['first_action'],
                toplam_hata=S['errors'], tekrar_deneme=S['retries'],
                **extra)
    with LOG_FILE.open('a', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False) + '\n')

def record_action(event, **kw):
    if S['first_action'] is None:
        S['first_action'] = round(time.monotonic() - S['start'], 2)
    log(event, **kw)

def erase_ui():
    for item in ui_nodes:
        destroy(item)
    ui_nodes.clear()

def erase_world():
    for item in world_nodes:
        destroy(item)
    world_nodes.clear()

def ui(obj):
    ui_nodes.append(obj)
    return obj

def world(obj):
    world_nodes.append(obj)
    return obj

def txt(s, x, y, scale=1.0, col=color.white, parent=camera.ui, **kw):
    return ui(Text(text=str(s), parent=parent, x=x, y=y, scale=scale, color=col, **kw))

def btn(s, x, y, click, width=.3, height=.06, tint=color.rgb(38, 55, 73), size=.85):
    return ui(Button(text=s, parent=camera.ui, x=x, y=y, scale=(width, height),
                     color=tint, text_color=color.white, text_size=size, on_click=click))

def heading(subtitle):
    txt('DONANIMLAB', -.85, .45, 1.5, color.rgb(255, 171, 76))
    txt('TÜBİTAK 2209-A  |  Python / Ursina 3B Masaüstü', -.85, .405, .75, color.light_gray)
    txt(subtitle, -.85, .352, 1.08)
    txt('Öğrenci: '+S['student']+'   •   Ortam: '+S['group'], -.85, -.46, .7, color.light_gray)

def enter(stage):
    S['stage'] = stage
    S['start'] = time.monotonic()
    S['first_action'] = None
    log('oturum_basladi')
    render()

def begin():
    code = name_field.text.strip().upper()
    if not (2 <= len(code) <= 20) or any(ch not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for ch in code):
        status.text = 'Kod: 2–20 karakter; İngilizce harf, rakam, _ veya - kullan.'
        return
    S['student'] = code
    S['group'] = 'masaustu'
    enter('menu')

def render_welcome():
    global name_field, status
    heading('Araştırma katılımcı girişi')
    txt('Kişisel ad/soyad yerine anonim bir kod gir (örn. O01).', -.68, .16, .9)
    name_field = ui(InputField(parent=camera.ui, x=-.02, y=.06, scale=(.60, .07), default_value='O01'))
    status = txt('', -.6, -.12, .77, color.orange)
    btn('DEVAM', -.02, -.23, begin, width=.35, tint=color.rgb(71, 114, 72))
    txt('Not: Bu prototip yerel kayıt tutar; etik izin ve onam alınmadan gerçek araştırma verisi toplama.',
        -.84, -.41, .63, color.light_gray)

def render_menu():
    heading('Eğitsel oyun ve araştırma menüsü')
    txt('Araştırma aşamalarını seç. Ön test → Parça tanıma → Montaj → Son test.', -.75, .26, .84)
    btn('1 · ÖN TEST', -.48, .12, lambda: start_quiz('on_test'))
    btn('2 · PARÇALARI TANI', .03, .12, lambda: enter('lesson'))
    btn('3 · KASA MONTAJI', -.48, .005, lambda: enter('assembly'))
    btn('4 · SON TEST', .03, .005, lambda: start_quiz('son_test'))
    btn('5 · 4 HAFTA KALICILIK', -.22, -.11, lambda: start_quiz('kalicilik'), width=.37)
    txt('Kalıcılık testi uygulamadan dört hafta sonra uygulanmalıdır.', -.7, -.26, .8, color.yellow)
    txt('Dosyalar: veriler/olaylar.jsonl ve veriler/test_sonuclari.csv', -.7, -.32, .73)

def render_lesson():
    heading('Oturum 1 — Donanım parçası tanıma')
    idx = S['lesson_index'] % len(PIECES)
    name, desc = PIECES[idx]
    txt(f'PARÇA {idx+1} / {len(PIECES)}', -.72, .24, .86, color.azure)
    txt(name, -.73, .15, 1.6, color.rgb(255, 171, 76))
    txt(desc, -.73, .06, .89)
    btn('ÖNCEKİ', -.51, -.12, lambda: lesson_move(-1), width=.23)
    btn('SONRAKİ', -.2, -.12, lambda: lesson_move(1), width=.23)
    btn('PARÇAYI ÖĞRENDİM', .12, -.12, learn_piece, width=.34, tint=color.rgb(62, 105, 78))
    btn('MONTAJA GEÇ', -.2, -.29, lambda: enter('assembly'), width=.32)
    btn('MENÜ', .56, -.40, lambda: enter('menu'), width=.17)
    draw_part(idx)

def lesson_move(delta):
    S['lesson_index'] = (S['lesson_index'] + delta) % len(PIECES)
    record_action('parca_goruntulendi', parca=PIECES[S['lesson_index']][0])
    render()

def learn_piece():
    record_action('parca_tanindi', parca=PIECES[S['lesson_index']][0])
    S['lesson_index'] = (S['lesson_index'] + 1) % len(PIECES)
    render()

def cube(pos, scl, rgb, parent=scene, rot=None):
    e = world(Entity(parent=parent, model='cube', position=pos, scale=scl,
                     color=rgb, collider=None))
    if rot: e.rotation = rot
    return e

def draw_part(idx):
    name = PIECES[idx][0]
    if idx == 0:
        cube((5.2, 0, 0), (4.4, .23, 3.8), color.rgb(36, 112, 83))
        for j in range(6):
            cube((3.7+(j%3)*1.15,.18,-1+(j//3)*1.4), (.7,.22,.75), color.rgb(38, 49, 65))
    elif idx in (1,10):
        cube((5.1,0,0), (1.7,.28,1.7), color.rgb(184,188,190))
        cube((5.1,.18,0), (1.30,.08,1.30), color.rgb(34,46,59))
    elif idx in (2,9):
        cube((5,0,0),(3.2,.24,.72),color.rgb(27, 48, 65))
        for j in range(4): cube((3.7+j*.8,.17,0),(.52,.18,.43),color.rgb(63,106,93))
    elif idx in (3,4):
        cube((5,0,0),(3,.5,1.5),color.rgb(34, 42, 52))
        cube((5,.28,0),(2.5,.05,.95),color.rgb(70,135,117))
    elif idx in (5,):
        cube((5,0,0),(2.8,1.9,2.6),color.rgb(75,82,91))
    else:
        cube((5,0,0),(2,1,2),color.rgb(58,84,101))
        world(Entity(model='sphere', position=(5, .7, 0), scale=1.0, color=color.rgb(115,174,188)))

def render_case():
    cube((4.55,-1.25,.3),(5.0,.23,5.0),color.rgb(39,45,58))
    cube((2.15,.4,.3),(.25,3.3,5.0),color.rgb(50,62,79))
    cube((6.97,.4,.3),(.25,3.3,5.0),color.rgb(50,62,79))
    cube((4.55,.4,2.68),(5.0,3.3,.25),color.rgb(43,54,71))
    cube((4.55,.2,-2.13),(5.0,.17,.15),color.rgb(70,82,101))
    cube((4.55,-.12,.3),(3.8,.15,3.3),color.rgb(34,99,84))
    targets = [
        (3.25,.15,-.4), (3.85,.32,-.2), (4.2,.28,.8), (3.1,.29,1.05),
        (3.85,.51,-.2), (5.7,-.2,1.1), (5.2,.28,-.5), (6.2,.3,-1.25)
    ]
    for i, (name, place) in enumerate(ASSEMBLY):
        xyz=targets[i]
        complete = i < S['assembly_index']
        tint = color.rgb(67,148,111) if complete else (color.rgb(255,175,78) if i==S['assembly_index'] else color.rgb(66,91,115))
        marker=world(Button(parent=scene, model='cube', position=xyz,
                            scale=(.65,.18,.65), color=tint, highlight_color=color.cyan,
                            collider='box'))
        marker.on_click = (lambda ix=i: try_place(ix))
        if complete:
            cube((xyz[0],xyz[1]+.16,xyz[2]),(.57,.21,.57),color.rgb(92,161,129))

def select(name):
    S['selected']=name
    record_action('parca_secildi', parca=name)
    render()

def show_hint():
    S['hints'] += 1
    record_action('ipucu_istendi', ipucu_sayisi=S['hints'])
    hint_text.text = 'İpucu: sıradaki parça '+ASSEMBLY[S['assembly_index']][0]+'; turuncu hedefi tıkla.'

def try_place(ix):
    if S['assembly_index'] >= len(ASSEMBLY): return
    desired = ASSEMBLY[S['assembly_index']][0]
    chosen = S['selected']
    if chosen is None:
        feedback.text='Önce soldan bir parça seç.'
        return
    duration = round(time.monotonic()-S['start'], 2)
    if ix != S['assembly_index']:
        S['errors'] += 1; S['retries'] += 1
        record_action('montaj_hatasi', hata_turu=('hatali_konumlandirma' if chosen == desired else 'sira_hatasi'), secilen_parca=chosen,
                      hedef=ASSEMBLY[ix][1], beklenen=desired, sure_sn=duration)
        feedback.text='Sıra hatası! Turuncu hedefin adımını tamamla.'
    elif chosen != desired:
        S['errors'] += 1; S['retries'] += 1
        record_action('montaj_hatasi', hata_turu='yanlis_parca_secimi', secilen_parca=chosen,
                      hedef=ASSEMBLY[ix][1], beklenen=desired, sure_sn=duration)
        feedback.text='Yanlış parça! Bu konum için farklı bir parça gerekiyor.'
    else:
        record_action('montaj_adimi_tamamlandi', parca=chosen, hedef=ASSEMBLY[ix][1],
                      dogru=True, sure_sn=duration)
        S['assembly_index'] += 1
        S['selected']=None
        if S['assembly_index']>=len(ASSEMBLY):
            log('montaj_tamamlandi', sure_sn=round(time.monotonic()-S['start'], 2))
            enter('complete')
        else:
            render()

def render_assembly():
    global feedback, hint_text
    heading('Oturum 2 — Etkileşimli kasa montajı')
    ix=S['assembly_index']
    if ix>=len(ASSEMBLY): enter('complete'); return
    name, target=ASSEMBLY[ix]
    txt(f'ADIM {ix+1} / {len(ASSEMBLY)}  •  HEDEF: {target}', -.86, .29, .78, color.rgb(255,175,78))
    txt('Soldan parça seç → 3B kasadaki turuncu işarete tıkla.', -.85, .22, .72)
    txt('Seçilen: '+str(S['selected'] or '—'), -.85, .15, .78, color.azure)
    for j,(piece,_) in enumerate(ASSEMBLY):
        x=-.7 if j<4 else -.36
        y=.055-(j%4)*.089
        btn(piece, x, y, lambda p=piece: select(p), width=.30, height=.068, size=.72,
            tint=color.rgb(56,107,87) if piece==S['selected'] else color.rgb(42,58,74))
    feedback=txt('', -.82, -.34, .73, color.orange)
    hint_text=txt('', -.82, -.39, .65, color.yellow)
    txt(f'Hata: {S["errors"]}  •  Tekrar deneme: {S["retries"]}', .20, -.36, .71)
    btn('İPUCU', .30, .29, show_hint, width=.16, height=.05)
    btn('MENÜ', .55, -.43, lambda: enter('menu'), width=.16, height=.05)
    render_case()

def render_complete():
    heading('Montaj tamamlandı!')
    txt('Tebrikler, uygulamalı montaj görevini bitirdin.', -.7, .18, 1.06, color.lime)
    txt(f'Toplam hata: {S["errors"]}    Tekrar deneme: {S["retries"]}', -.66, .065, .91)
    btn('SON TESTE GEÇ', -.25, -.10, lambda: start_quiz('son_test'), width=.34)
    btn('MENÜ', -.25, -.22, lambda: enter('menu'), width=.22)

def start_quiz(test_type):
    S['question']=0
    S['score']=0
    S['test_type']=test_type
    enter('quiz')

def answer(idx):
    q_idx=S['question']
    q, options, correct=QUESTIONS[q_idx]
    good = idx==correct
    if good: S['score']+=1
    record_action('test_cevabi', test_turu=S['test_type'], soru=q_idx+1,
                  secilen_cevap=idx, dogru_cevap=correct, dogru=good)
    S['question']+=1
    if S['question'] >= len(QUESTIONS):
        with TEST_FILE.open('a',encoding='utf-8',newline='') as f:
            w=csv.writer(f)
            if f.tell()==0: w.writerow(['tarih','ogrenci_kodu','grup','test_turu','dogru','toplam','puan_100'])
            w.writerow([utc(),S['student'],S['group'],S['test_type'],S['score'],len(QUESTIONS),round(S['score']*100/len(QUESTIONS),1)])
        log('test_tamamlandi', tur=S['test_type'], puan=S['score'])
        enter('quiz_finished')
    else: render()

def render_quiz():
    heading('Bilgi testi — '+S['test_type'].replace('_',' ').upper())
    q,choices,_=QUESTIONS[S['question']]
    txt(f'Soru {S["question"]+1} / {len(QUESTIONS)}', -.74, .26, .9, color.azure)
    txt(q, -.74, .15, .94)
    for i,choice in enumerate(choices):
        btn(f'{chr(65+i)}) {choice}', -.25, .035-i*.092, lambda j=i: answer(j), width=.70, height=.071)
    txt('Not: Bu 8 maddelik örnek test, araştırmada planlanan uzman onaylı ~30 maddelik testin yerine geçmez.',
        -.84,-.42,.67,color.light_gray)

def render_quiz_finished():
    heading('Test kaydedildi')
    txt(f'{S["test_type"]}  |  Doğru: {S["score"]} / {len(QUESTIONS)}', -.72,.15,1.16,color.lime)
    txt('Sonuç: veriler/test_sonuclari.csv', -.72,.035,.85)
    btn('MENÜYE DÖN', -.18,-.16,lambda: enter('menu'), width=.32)

def render():
    erase_ui(); erase_world()
    if S['stage']=='welcome': render_welcome()
    elif S['stage']=='menu': render_menu()
    elif S['stage']=='lesson': render_lesson()
    elif S['stage']=='assembly': render_assembly()
    elif S['stage']=='complete': render_complete()
    elif S['stage']=='quiz': render_quiz()
    elif S['stage']=='quiz_finished': render_quiz_finished()

render()
APP.run()
