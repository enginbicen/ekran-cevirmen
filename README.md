# Ekran Çevirmen

**Oyunlardaki ve videolardaki yabancı dildeki altyazıları anlık olarak Türkçeye çeviren Windows programı.**

Hiçbir alan seçmen gerekmez. Ekran Çevirmen öndeki pencereye (oyun, video oynatıcı, tarayıcı) bakar, ekranın altında çıkan altyazıları okur ve Türkçesini film altyazısı gibi siyah bir kutu içinde orijinal yazının tam üstüne yazar.

> *English:* Ekran Çevirmen is a Windows tool that reads on-screen subtitles in games and videos (OCR) and overlays a live translation on top of them. Turkish by default; 16 target languages selectable.

## Özellikler

- **Otomatik altyazı algılama:** Altyazıların çıktığı alt bandı kendisi okur; menüleri ve HUD yazılarını atlar.
- **Bütün yazılar modu:** İstersen menüler dahil ekrandaki tüm yazıları çevirir.
- **Film altyazısı görünümü:** Opak siyah kutu, ortalanmış büyük beyaz yazı; orijinal altyazıyı örter.
- **Kontrol paneli:** Türkçe veya İngilizce arayüz; dil, mod, görünüm, saydamlık, duraklat/gizle, son çeviri ve kısayollar tek pencerede.
- **16 dil:** Türkçe, İngilizce, Almanca, Fransızca, İspanyolca, Rusça, Azerice ve diğerleri. F11 ile hızlıca geçiş.
- **Oyunu engellemez:** Çeviri katmanı fare tıklamalarını oyuna geçirir; panel ve çeviriler ekran kaydına girmez.
- **Yerel OCR:** Yazı tanıma internetsiz, bilgisayarında çalışır (RapidOCR). Sadece çeviri için internet gerekir.

## Kurulum

1. [Python 3.10 veya üstünü](https://www.python.org/downloads/) kur. Kurulumda **"Add python.exe to PATH"** kutusunu işaretle.
2. Bu depoyu indir: yeşil **Code** düğmesi → **Download ZIP**, sonra zip'i bir klasöre çıkar.
3. `baslat.bat` dosyasına çift tıkla. İlk açılışta gerekli paketleri kendisi kurar (birkaç dakika sürebilir).
   Yönetici izni ister: kısayol tuşlarının oyun içinde çalışması için gereklidir.

## Kullanım

Programı aç, sonra oyununu ya da videonu başlat. Altyazılar kendiliğinden çevrilir.

| Tuş | İşlev |
|-----|-------|
| F11 | Çeviri dilini değiştir |
| F8  | Sadece altyazılar ↔ bütün yazılar |
| F6  | Yazının üstünde ↔ alt bantta |
| F7  | Çevirileri gizle / göster |
| F9  | Duraklat / devam et |
| F10 | Programı kapat |

**İpuçları**

- Oyunu **Kenarlıksız pencere** (Borderless / Windowed Fullscreen) modunda çalıştır. Özel tam ekran modunda çeviriler oyunun arkasında kalabilir.
- Oyunun kendi altyazıları **açık** olmalı; program ekranda görünen yazıyı okur.
- Altyazı ekranın daha yukarısında çıkıyorsa `ayarlar.json` içindeki `altyazi_bandi` değerini değiştir.

## Ayarlar

Ayarlar ilk kapanıştan sonra `ayarlar.json` dosyasına kaydedilir. Çoğu ayar kontrol panelinden değiştirilebilir; diğerleri:

| Ayar | Açıklama |
|------|----------|
| `dil_listesi` | F11 ile dolaşılacak diller, ör. `["tr", "en"]` |
| `dil_tusu` | Dil değiştirme tuşu (varsayılan `f11`; tarayıcıda tam ekranla çakışırsa `ctrl+f11`) |
| `altyazi_bandi` | Altyazının arandığı bölge: `[sol, üst, sağ, alt]`, 0–1 arası oran |
| `kaynak` | `pencere` (aktif pencere) veya `ekran` (tüm ana ekran) |
| `tarama_araligi_sn` | Ekranın kaç saniyede bir okunacağı |
| `min_guven` | OCR güven eşiği (0–1) |

## Sınırlamalar

- Yalnızca Windows'ta çalışır (Windows 10 2004+ veya Windows 11 önerilir). Konsollarda çalışmaz.
- Okuma modeli Latin harfli dilleri ve Çinceyi tanır. Japonca, Korece ve Kiril alfabesi için ek model gerekir.
- Netflix, Disney+ gibi korumalı videolar ekran görüntüsünde siyah göründüğü için okunamaz.
- Çeviri yazı ekrana geldikten yaklaşık 1 saniye sonra görünür; makine çevirisi hatalı olabilir.
- Çeviriler Google Translate'in ücretsiz hizmetiyle yapılır; yoğun kullanımda geçici olarak sınırlanabilir.

## Sorun giderme

- Açılışta sol üstte **"çeviri bağlantısı çalışıyor"** yazısını görmelisin.
- Çeviri gelmiyorsa program klasöründeki `hata_kaydi.txt` dosyasına bak.
- Kısayollar çalışmıyorsa programı yönetici olarak açtığından emin ol.

Hata bildirmek veya öneri için [Issues](../../issues) bölümünü kullanabilirsin.

## Özel Teşekkürler

Bu program aşağıdaki açık kaynak projeler sayesinde mümkün oldu:

- [RapidOCR](https://github.com/RapidAI/RapidOCR) ve [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR): yazı tanıma ve modelleri
- [ONNX Runtime](https://github.com/microsoft/onnxruntime): yapay zekâ modellerinin çalıştırılması
- [OpenCV](https://github.com/opencv/opencv-python): görüntü işleme
- [python-mss](https://github.com/BoboTiG/python-mss): hızlı ekran görüntüsü
- [Pillow](https://python-pillow.org), [NumPy](https://numpy.org), [Shapely](https://github.com/shapely/shapely), [pyclipper](https://github.com/fonttools/pyclipper), [PyYAML](https://pyyaml.org), [six](https://github.com/benjaminp/six)
- [requests](https://github.com/psf/requests): internet bağlantısı
- [keyboard](https://github.com/boppreh/keyboard): oyun içinde çalışan kısayol tuşları
- [Python](https://www.python.org) ve Tkinter
- Google Translate: çeviri hizmeti

Üçüncü taraf lisansları için [LISANSLAR.txt](LISANSLAR.txt) dosyasına bak.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile yayınlanmıştır.

Copyright © 2026 **Engin BİÇEN** · [GitHub](https://github.com/enginbicen) · [LinkedIn](https://www.linkedin.com/in/enginbicen/)

## Geliştirici

**Engin BİÇEN**

- GitHub: [github.com/enginbicen](https://github.com/enginbicen)
- LinkedIn: [linkedin.com/in/enginbicen](https://www.linkedin.com/in/enginbicen/)
