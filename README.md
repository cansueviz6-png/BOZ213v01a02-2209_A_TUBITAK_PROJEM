# DonanımLab — Python 3B Masaüstü Prototipi

**Araştırma:** TÜBİTAK 2209-A · Bilgisayar donanımı öğretiminde sanal gerçeklik ve masaüstü simülasyon ortamlarının karşılaştırılması.

Bu, gönderilen **DonanımLab V5 HTML örneğinden esinlenerek Python/Ursina ile ayrıca geliştirilmiş bir masaüstü araştırma prototipidir**. HTML dosyasının birebir dönüşümü değildir. Kasa ve parçalar şimdilik temsili 3B geometrilerdir; gerçekçi donanım modelleri, ayrıntılı fizik ve VR sürümü sonraki geliştirme aşamalarıdır.

## Çalıştırma — Windows

1. Python 3.11 veya 3.12 (64-bit) kurun. Kurulumda **Add Python to PATH** seçili olsun.
2. Zip dosyasını bir klasöre çıkartın.
3. `BASLAT.bat` dosyasına çift tıklayın (ilk çalıştırmada `ursina` indirilecektir).
4. Alternatif: terminalde `py -m pip install -r requirements.txt`, ardından `py main.py`.

## Uygulama içeriği

- Öğrenciye **anonim kod** tanımlama (`O01` gibi).
- **12 bilgisayar parçası** için parça tanıma oturumu.
- **8 adımlı temel kasa montajı**; parçayı seçme, 3B kasadaki yuvasına tıklama.
- Yanlış parça, yanlış sıra ve hatalı konumlandırmaya yönelik geri bildirim.
- Hata, tekrar deneme, ipucu, işlem zamanı gibi olayların Python ile **JSONL biçiminde kaydı**.
- Ön test, son test, dört hafta sonraki kalıcılık testinin **8 soruluk örnek gösterimi**.
- `veri_ozeti.py` ile katılımcı bazlı CSV özet raporu.

## Dosyalar

- `main.py` — Python ile hazırlanmış Ursina 3B uygulaması.
- `veri_ozeti.py` — JSONL olaylarından `veriler/katilimci_ozeti.csv` üretir.
- `requirements.txt` — Ursina bağımlılığı.
- `BASLAT.bat` — Windows tek tıkla çalıştırma.

## Araştırma veri şeması

`veriler/olaylar.jsonl`: UTC zaman, katılımcı kodu, grup, oturum, adım, olay, hata türü, seçilen parça, hedef, süre, tekrar deneme vb.

`veriler/test_sonuclari.csv`: katılımcı kodu, grup, test türü, doğru sayısı, toplam, 100 puan üzerinden puan.

### Bilimsel kullanım için yapılması gerekenler

- Bu prototip **yalnızca masaüstü (Python) sürümünü** içerir. Meta Quest 3 için **Unity VR sürümü henüz geliştirilmemiştir**; içerik, görev ve log formatı eşdeğer hale getirilmelidir.
- 8 soruluk örnek test yerine **yaklaşık 30 maddelik**, uzman görüşü ve pilot çalışmayla incelenen gerçek ölçme aracı hazırlanmalıdır.
- Gerçek araştırma için etik kurul izni, yazılı onam, anonim kodlama, güvenli veri saklama, erişilebilirlik ve uygun test zamanlaması gerekir.
- Eğitim amaçlı montaj sırası basitleştirilmiştir. Gerçek PC montajına ilişkin bütün fiziksel ve elektriksel ayrıntıları simüle etmez.
- Log kayıtları daha sonra Pandas, SciPy ve Statsmodels ile analiz edilebilir; bu örnek projedeki `veri_ozeti.py` sadece **tanımlayıcı CSV** üretir, istatistiksel anlamlılık testi yapmaz.
- Bu sürümün Python sözdizimi denetlendi; grafik arayüzü hedef kullanıcının bilgisayarında ayrıca test edilmelidir.

## Hoca için kısa teknik açıklama

"Mevcut HTML prototipime ek olarak Python ve Ursina ile çalışan bir masaüstü simülasyon prototipi oluşturdum. Python olay kayıt sistemiyle öğrenci kodunu, parça seçimlerini, montaj hatalarını ve görev sürelerini JSONL dosyasına yazıyorum. Bu verileri Python ile analiz edebileceğim. Araştırmanın tam uygulanması için 3B modellerin geliştirilmesi, testlerin uzman incelemesi ve Unity/Meta Quest 3 sürümüyle eşdeğerlik çalışması gerekiyor."
