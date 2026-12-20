<div align="center">

**🌍 Dil:** 🇹🇷 **Türkçe** · [🇬🇧 English](README.en.md)

<img src="assets/banner.png" alt="Ekran Çevirmen - oyun, film ve videolardaki altyazıları anlık Türkçeye çevirir" width="100%">

# Ekran Çevirmen

### Türkçe dil desteği olmayan oyunları, altyazısı bulunmayan filmleri ve yabancı videoları artık Türkçe takip et.

**Oyun, film ve videolardaki yabancı dildeki altyazıları ekrandan okuyup anında Türkçeye çeviren, ücretsiz ve açık kaynak Windows programı.**

[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?logo=windows&logoColor=white)](#kurulum)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Lisans](https://img.shields.io/badge/lisans-MIT-green)](LICENSE)
[![Sürüm](https://img.shields.io/badge/s%C3%BCr%C3%BCm-6.4-blueviolet)](#)
[![Dil](https://img.shields.io/badge/aray%C3%BCz-T%C3%BCrk%C3%A7e%20%7C%20English-E30A17)](#kontrol-paneli)

### [⬇️ EkranCevirmen.exe'yi indir](https://github.com/enginbicen/ekran-cevirmen/releases/latest/download/EkranCevirmen.exe)

[Neler yapabilir?](#neler-yapabilir) · [Kurulum](#kurulum) · [Kullanım](#kullanım) · [SSS](#sık-sorulan-sorular)

</div>

---

## Bu program kimin için?

En sevdiğin oyunda Türkçe dil seçeneği yok mu? İzlediğin filmin, dizinin ya da YouTube videosunun Türkçe altyazısı bulunmuyor mu? Türkçe yamasının çıkmasını aylarca beklemek istemiyor musun?

**Ekran Çevirmen tam olarak bunun için yapıldı.** Ekranda yabancı dilde bir altyazı belirdiği anda okur, Türkçeye çevirir ve Türkçesini film altyazısı gibi orijinalin tam üstüne yazar. Oyunun ya da videonun dosyalarına dokunmaz, yama kurmaz. Altyazısı ekranda görünen neredeyse her şeyde çalışır.

- 🎮 **Oyuncular:** Türkçe dil desteği veya Türkçe yaması olmayan oyunlarda hikâyeyi, diyalogları ve görevleri anlamak için
- 🎬 **Film ve dizi izleyenler:** Türkçe altyazısı bulunmayan film, dizi ve belgeseller için
- 📺 **YouTube ve yayın izleyenler:** Altyazılı yabancı videolar, oyun videoları ve yayın tekrarları için
- 🌍 **Dil öğrenenler:** Arayüzü Türkçe bırakıp çeviriyi İngilizce, Almanca veya başka bir dile ayarlayarak pratik yapmak için
- 🕹️ **Retro ve emülatör oyuncuları:** Japonca, Çince ya da İngilizce eski oyunlarda menüleri ve diyalogları anlamak için

## Neler yapabilir?

### 🎯 Altyazıları kendisi bulur, hiçbir şey seçmen gerekmez
Program öndeki pencereye (oyun, video oynatıcı veya tarayıcı) kendisi bakar. Ekranın altyazı çıkan alt bandını sürekli izler. Yeni bir cümle belirince okur ve çevirir. Alan seçmek, ayar yapmak ya da tuşa basmak gerekmez: programı aç, oyununu başlat, o kadar.

### 🎬 Gerçek film altyazısı görünümü
Çeviri opak siyah bir kutuda, ortalanmış büyük beyaz yazıyla gösterilir. Kutu orijinal yabancı altyazının **tam üstüne oturur ve onu kapatır**, böylece ekranda iki altyazı birbirine karışmaz. Yazı boyutu oyundaki altyazının boyutuna göre otomatik ayarlanır.

### 🧠 Akıllı okuma
- İki satıra bölünmüş altyazıları **tek cümle olarak birleştirir**, böylece çeviri anlamlı olur.
- Para göstergesi, cephane sayısı, skor gibi **HUD yazılarını atlar**.
- Zaten Türkçe olan yazıları tekrar çevirmeye çalışmaz.
- Yazı tanıma (OCR) yapay zekâ ile **tamamen bilgisayarında, internetsiz** çalışır. Dış kenarlı, gölgeli oyun yazılarını bile okur.

### 📋 İki çalışma modu
| Mod | Ne çevirir? | Ne zaman? |
|-----|-------------|-----------|
| **Sadece altyazılar** (varsayılan) | Ekranın altındaki konuşma ve diyalog altyazıları | Oyun oynarken, film ve video izlerken |
| **Bütün yazılar** | Menüler, görev yazıları, ayarlar, ekrandaki her yazı | Oyunun menülerini ve arayüzünü anlamak için |

Çeviriyi orijinalin **üstünde** ya da ekranın altında **toplu bir bant** halinde de gösterebilirsin.

### 🌍 16 dile çeviri
Varsayılan dil Türkçe. İstersen İngilizce, Almanca, Fransızca, İspanyolca, İtalyanca, Portekizce, Rusça, Azerice, Felemenkçe, Lehçe, Ukraynaca, Japonca, Korece, Çince veya Arapçaya da çevirebilirsin. Oyun içinde **F11** ile diller arasında anında geçiş yapılır.

### 🎛️ Kontrol paneli
Ekranın köşesinde duran küçük bir pencereden her şeyi yönetirsin:
- Çeviri dili, çalışma modu ve görünüm seçimi
- Saydamlık ayarı
- Duraklat / devam et, çevirileri gizle / göster
- **Son çeviri** kutusu: kaçırdığın cümleyi geri oku
- Bütün kısayol tuşlarının listesi
- **Arayüz dili:** Türkçe veya English

### 🔁 7 çeviri servisi, kesintisiz çeviri
Tek bir servise bağlı kalmaz. Biri "çok fazla istek" derse ya da çalışmazsa program beklemeden sıradakine geçer:
**Google**, **Microsoft Translator**, **Google (ikinci adres)**, açık kaynaklı **Lingva Translate**, **MyMemory**, ayrıca isteğe bağlı olarak **DeepL** (kendi ücretsiz API anahtarınla, en yüksek kalite) ve açık kaynaklı **LibreTranslate** (kendi sunucunla).

### 🛡️ Oyunu ve kaydını bozmaz
- Çeviri katmanı **fare tıklamalarını geçirir**, oyunda farenle her şeyi yapmaya devam edersin.
- Çeviriler ve panel **ekran görüntüsüne ve yayın kaydına girmez** (Windows 10 2004 ve üstü).
- Oyun dosyalarına dokunmaz, hile ya da mod değildir. Sadece ekranı okur.
- Ekran değişmediğinde okuma yapmaz, işlemciyi gereksiz yormaz.

### ⌨️ Oyun içinde çalışan kısayollar
| Tuş | İşlev |
|-----|-------|
| **F11** | Çeviri dilini değiştir |
| **F8**  | Sadece altyazılar ↔ bütün yazılar |
| **F6**  | Yazının üstünde ↔ alt bantta |
| **F7**  | Çevirileri gizle / göster |
| **F9**  | Duraklat / devam et |
| **F10** | Programı kapat |

## Nasıl çalışır?

```mermaid
flowchart LR
    A["🖥️ Oyun / Film / Video"] --> B["📸 Ekranın altyazı bandı okunur"]
    B --> C["🔍 Yapay zekâ ile yazı tanıma<br/>(internetsiz, bilgisayarında)"]
    C --> D["🌍 Türkçeye çeviri"]
    D --> E["🎬 Türkçe altyazı<br/>orijinalin üstünde"]
```

## Neden Ekran Çevirmen?

| | Türkçe yama | Telefon kamerasıyla çeviri | **Ekran Çevirmen** |
|---|:---:|:---:|:---:|
| Her oyunda ve videoda çalışır | ❌ Sadece yaması olanlarda | ✅ | ✅ |
| Beklemeden hemen kullanılır | ❌ Yamanın çıkmasını beklemek gerekir | ✅ | ✅ |
| Ekranın üstünde, oynarken görünür | ✅ | ❌ Telefonu tutman gerekir | ✅ |
| Oyun dosyalarını değiştirmez | ❌ | ✅ | ✅ |
| Online modlarda sorun çıkarmaz | ❌ Çoğu zaman sorun çıkarır | ✅ | ✅ |
| Ücretsiz | Çoğu zaman | Çoğu zaman | ✅ |
| Çeviri kalitesi | ⭐ En iyisi (insan çevirisi) | Makine çevirisi | Makine çevirisi |

> Bir oyunun kaliteli Türkçe yaması varsa onu kullanmak her zaman en iyisidir. Ekran Çevirmen, **yaması olmayan** her şey için yanındadır.

## Kurulum

**Python kurmana gerek yok.**

1. **[EkranCevirmen.exe](https://github.com/enginbicen/ekran-cevirmen/releases/latest/download/EkranCevirmen.exe)** dosyasını indir ve istediğin bir klasöre koy.
2. Çift tıkla. Yönetici izni sorarsa **Evet** de (kısayol tuşlarının oyun içinde çalışması için).
3. Oyununu ya da videonu aç. Altyazılar kendiliğinden çevrilir.

> ⚠️ **"Windows kişisel bilgisayarınızı korudu" uyarısı çıkarsa:** **Ek bilgi** → **Yine de çalıştır**'a bas. Program açık kaynaklı ve dijital olarak imzasız olduğu için Windows bu uyarıyı gösterir. Kaynak kodun tamamı bu depoda.

İlk açılış, yazı tanıma modeli açıldığı için birkaç saniye sürebilir. Ayarlar (`ayarlar.json`) ve hata kaydı `.exe` ile aynı klasöre kaydedilir.

<details>
<summary>Geliştiriciler için: Python ile kaynaktan çalıştırma</summary>

1. [Python 3.10+](https://www.python.org/downloads/) kur ("Add python.exe to PATH" işaretli).
2. **Code** → **Download ZIP** ile indirip çıkar.
3. `baslat.bat` dosyasına çift tıkla. İlk açılışta paketleri kendisi kurar.

Her güncellemede [GitHub Actions](.github/workflows/windows-exe.yml) `.exe`'yi otomatik derler, kendini test eder ve [Releases](https://github.com/enginbicen/ekran-cevirmen/releases) sayfasına koyar.
</details>

## Kullanım

1. `baslat.bat` ile programı aç. Sağ altta kontrol paneli, sol üstte "çeviri bağlantısı çalışıyor" yazısı görünür.
2. Oyununu ya da videonu aç. **Oyunun kendi altyazılarının açık olduğundan emin ol.**
3. Oyunu **Kenarlıksız pencere** (Borderless / Windowed Fullscreen) modunda çalıştır.
4. Altyazılar ekrana geldikçe Türkçeleri otomatik olarak üstünde belirir.

## Sık sorulan sorular

<details>
<summary><b>Hangi oyunlarda ve programlarda çalışır?</b></summary>

Altyazısı ekranda yazı olarak görünen hemen her oyunda, video oynatıcıda (VLC, MPC, Windows Medya Oynatıcısı) ve tarayıcıda (YouTube, Twitch ve benzerleri) çalışır. Emülatörlerde de çalışır.
</details>

<details>
<summary><b>Netflix, Disney+ veya Prime Video'da çalışır mı?</b></summary>

Genellikle hayır. Bu platformlar korumalı içeriği ekran görüntüsünde siyah gösterir, bu yüzden program altyazıyı okuyamaz. YouTube ve bilgisayarındaki video dosyalarında sorunsuz çalışır.
</details>

<details>
<summary><b>Çeviri ne kadar hızlı?</b></summary>

Altyazı ekrana geldikten genellikle yaklaşık 1 saniye sonra Türkçesi görünür. Süre bilgisayarının hızına ve internet bağlantına göre değişir.
</details>

<details>
<summary><b>Oyunda ban yer miyim? Hile sayılır mı?</b></summary>

Program oyunun belleğine ya da dosyalarına dokunmaz, sadece ekran görüntüsünü okur ve üstüne bir pencere çizer. Ekran kaydı programları ve yayın araçları da aynı yöntemi kullanır. Yine de rekabetçi online oyunların kurallarını kendin kontrol etmeni öneririz.
</details>

<details>
<summary><b>Konsolda (Xbox, PlayStation) çalışır mı?</b></summary>

Hayır, yalnızca Windows bilgisayarlarda çalışır.
</details>

<details>
<summary><b>Altyazı ekranın daha yukarısında çıkıyor, okumuyor.</b></summary>

`ayarlar.json` dosyasındaki `altyazi_bandi` değerinin ikinci sayısını küçült (ör. `0.60` yerine `0.50`). Ya da kontrol panelinden **Bütün yazılar** moduna geç.
</details>

<details>
<summary><b>Japonca, Korece veya Rusça oyunları çevirir mi?</b></summary>

Şu anki yazı tanıma modeli Latin harfli dilleri (İngilizce, İspanyolca, Fransızca, Almanca vb.) ve Çinceyi okur. Japonca, Korece ve Kiril alfabesi desteği ileride eklenecek.
</details>

<details>
<summary><b>Çeviri gelmiyor, "sunucu hatası" diyor.</b></summary>

İnternet bağlantını kontrol et. Ücretsiz servisler yoğunlukta "çok fazla istek" (429) diyebilir; program bu durumda otomatik olarak sıradaki servise geçer. Hepsi aynı anda meşgulse kısa süre bekleyip tekrar dener. Sürekli sorun yaşıyorsan `ayarlar.json` dosyasına ücretsiz bir DeepL anahtarı eklemek en kesin çözümdür. Sorun sürerse klasördeki `hata_kaydi.txt` dosyasını [Issues](../../issues) bölümünden paylaş.
</details>

## Ayarlar

Çoğu ayar kontrol panelinden değiştirilir. İleri düzey ayarlar `ayarlar.json` dosyasındadır (ilk kapanıştan sonra oluşur):

| Ayar | Açıklama |
|------|----------|
| `dil_listesi` | F11 ile dolaşılacak diller, ör. `["tr", "en"]` |
| `dil_tusu` | Dil değiştirme tuşu (varsayılan `f11`; tarayıcıda tam ekranla çakışırsa `ctrl+f11`) |
| `altyazi_bandi` | Altyazının arandığı bölge: `[sol, üst, sağ, alt]`, 0–1 arası oran |
| `kaynak` | `pencere` (aktif pencere) veya `ekran` (tüm ana ekran) |
| `tarama_araligi_sn` | Ekranın kaç saniyede bir okunacağı |
| `min_guven` | Yazı tanıma güven eşiği (0–1) |
| `ceviri_servisleri` | Servislerin denenme sırası, ör. `["deepl", "microsoft", "google"]` |
| `deepl_anahtar` | İsteğe bağlı [DeepL API](https://www.deepl.com/pro-api) anahtarı (ücretsiz plan ayda 500.000 karakter). Girilirse ilk sırada kullanılır |
| `mymemory_eposta` | İsteğe bağlı: MyMemory'nin günlük ücretsiz kotasını artırır |
| `libretranslate_url` / `libretranslate_anahtar` | İsteğe bağlı: kendi ya da bildiğin bir [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate) sunucusu |

## Bilinen sınırlamalar

- Yalnızca Windows'ta çalışır (Windows 10 2004+ veya Windows 11 önerilir).
- Çeviri için internet bağlantısı gerekir. Makine çevirisi bazen isimleri ya da deyimleri yanlış çevirebilir.
- Altyazısı kapalı oyunlarda ya da sadece sesli konuşmalarda çevrilecek yazı olmadığı için çalışmaz.
- Özel tam ekran (Exclusive Fullscreen) modunda çeviriler oyunun arkasında kalabilir.

## Yol haritası

- [x] Tek tıkla açılan `.exe` sürümü (Python kurmadan)
- [x] [Android sürümü](https://github.com/enginbicen/ekran-cevirmen-android)
- [ ] Japonca, Korece ve Rusça yazı tanıma
- [ ] İnternetsiz çeviri seçeneği
- [ ] Oyuna göre hazır altyazı bölgesi ayarları
- [ ] Sesli konuşmaları yazıya döküp çevirme
- [ ] Daha fazla arayüz dili

Bir fikrin mi var? [Issues](../../issues) bölümünden yaz.

## 🌐 Çeviriye katkı ver

Ekran Çevirmen'in arayüzünü ve tanıtım sayfasını kendi diline çevirmek ister misin? [Issues](../../issues) bölümünden hangi dili üstlenmek istediğini yaz. Arayüz metinlerinin hepsi `ekran_cevirmen.py` içinde tek bir yerde (`METINLER` tablosu) duruyor. Yeni bir dil eklemek için `"en"` bloğunu kopyalayıp çevirmen yeterli.

## Destek ol

Program işine yaradıysa sayfanın sağ üstündeki **⭐ Star** düğmesine basarak destek olabilirsin. Böylece daha çok kişi programı bulur. Oyuncu ve film izleyen arkadaşlarınla paylaşmayı unutma! 🙌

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
- Çeviri hizmetleri: Google Translate, Microsoft Translator, [Lingva Translate](https://github.com/thedaviddelta/lingva-translate), [MyMemory](https://mymemory.translated.net), [DeepL](https://www.deepl.com), [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate)

Üçüncü taraf lisansları için [LISANSLAR.txt](LISANSLAR.txt) dosyasına bak.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile yayınlanmıştır.

Copyright © 2026 **Engin BİÇEN** · [GitHub](https://github.com/enginbicen) · [LinkedIn](https://www.linkedin.com/in/enginbicen/)

## Geliştirici

**Engin BİÇEN**

- GitHub: [github.com/enginbicen](https://github.com/enginbicen)
- LinkedIn: [linkedin.com/in/enginbicen](https://www.linkedin.com/in/enginbicen/)

---

🇬🇧 **English speaker?** Read the [English version of this page](README.en.md).

<sub>Anahtar kelimeler: oyun çeviri programı, anlık altyazı çevirisi, ekran çeviri, OCR çeviri, Türkçe altyazı, oyun Türkçe yapma, Türkçe yama alternatifi, film altyazı çevirisi, dizi altyazı çeviri, YouTube altyazı Türkçe, gerçek zamanlı çeviri, game translator, real-time screen translator, subtitle translator</sub>
