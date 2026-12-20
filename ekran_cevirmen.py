# -*- coding: utf-8 -*-
# ==========================================================================
#  Ekran Çevirmen
#  Geliştirici : Engin BİÇEN
#  GitHub      : https://github.com/enginbicen
#  LinkedIn    : https://www.linkedin.com/in/enginbicen/
#  Üçüncü taraf lisansları ve teşekkürler: LISANSLAR.txt
# ==========================================================================
"""
Ekran Çevirmen v6.4 - Ekrandaki yabancı yazıları otomatik ve anlık olarak Türkçeye çevirir.
Hiçbir alan seçmen gerekmez: oyun, video, menü, altyazı... aktif pencerede
görünen bütün yazıları bulur ve Türkçesini orijinalin üstüne yazar.

Kısayollar (oyun açıkken de çalışır):
  F11 : Çeviri dilini değiştir (Türkçe, İngilizce, Almanca...)
  F8  : Sadece altyazılar <-> ekrandaki bütün yazılar
  F6  : Görünüm: "yerinde" (yazının üstüne) <-> "altyazı" (alt bantta toplu)
  F7  : Çevirileri gizle / göster
  F9  : Duraklat / devam et
  F10 : Programı kapat
"""

import ctypes
import difflib
import html
import json
import os
import queue
import re
import sys
import threading
import time
import tkinter as tk

SURUM = "6.4"
GELISTIRICI = "Engin BİÇEN"
GITHUB = "https://github.com/enginbicen"
LINKEDIN = "https://www.linkedin.com/in/enginbicen/"
IMZA = f"Ekran Çevirmen v{SURUM}  ·  {GELISTIRICI}  ·  github.com/enginbicen"

def _veri_klasoru():
    """Ayar ve kayıt dosyalarının klasörü.
    .exe olarak çalışırken .exe'nin yanı; yazılamıyorsa (ör. Program Files) %APPDATA%\\EkranCevirmen."""
    if getattr(sys, "frozen", False):
        klasor = os.path.dirname(sys.executable)
    else:
        klasor = os.path.dirname(os.path.abspath(__file__))
    try:
        deneme = os.path.join(klasor, ".yazma_testi")
        with open(deneme, "w") as f:
            f.write("")
        os.remove(deneme)
        return klasor
    except Exception:
        yedek = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "EkranCevirmen")
        os.makedirs(yedek, exist_ok=True)
        return yedek


VERI_KLASORU = _veri_klasoru()


def kaynak_yolu(goreli):
    """Pakete gömülü dosyanın yolu (.exe içinde ya da kaynak koddan çalışırken)."""
    temel = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(temel, goreli)
AYAR_DOSYASI = os.path.join(VERI_KLASORU, "ayarlar.json")

VARSAYILAN_AYARLAR = {
    "hedef_dil": "tr",
    "arayuz_dili": "tr",          # panel ve mesajların dili: "tr" veya "en"
    # Çeviri servisleri, bu sırayla denenir; biri sınıra takılırsa sıradakine geçilir.
    "ceviri_servisleri": ["deepl", "google", "microsoft", "google2", "lingva", "mymemory", "libretranslate"],
    "deepl_anahtar": "",          # isteğe bağlı: ücretsiz DeepL API anahtarı (deepl.com/pro-api)
    "mymemory_eposta": "",        # isteğe bağlı: MyMemory günlük kotasını artırır
    "libretranslate_url": "",     # isteğe bağlı: ör. kendi LibreTranslate sunucun
    "libretranslate_anahtar": "",
    "dil_listesi": ["tr", "en", "de", "fr", "es", "ru", "az"],   # F11 bu sırayla dolaşır
    "dil_tusu": "f11",
    "kaynak_dil": "auto",
    "kaynak": "pencere",          # "pencere" = aktif pencere, "ekran" = tüm ana ekran
    "gorunum": "yerinde",         # "yerinde" veya "altyazi"
    "okuma_modu": "altyazi",      # "altyazi" = sadece altyazı bandı, "hepsi" = tüm yazılar
    "altyazi_bandi": [0.08, 0.60, 0.92, 0.97],   # pencerenin sol, üst, sağ, alt oranı
    "altyazi_min_kelime": 2,      # altyazı modunda tek kelimelik yazıları atla
    "tarama_araligi_sn": 0.25,    # iki okuma arasındaki bekleme
    "min_guven": 0.6,             # OCR güven eşiği (0-1)
    "min_harf": 3,                # bundan az harfli yazıları (sayı, HUD) atla
    "degisim_esigi": 1.5,         # ekran bu kadar az değiştiyse yeniden okuma
    "yazi_rengi": "#FFFFFF",
    "arka_plan": "#000000",
    "saydamlik": 1.0,
    "altyazi_yazi_boyutu": 22,
}

DIL_KODLARI = ["tr", "en", "de", "fr", "es", "it", "pt", "ru",
               "az", "nl", "pl", "uk", "ja", "ko", "zh-CN", "ar"]

# --------------------------------------------------------------------------
# Arayüz dilleri. Yeni bir dil eklemek için "en" bloğunu kopyalayıp çevirmen yeterli.
# --------------------------------------------------------------------------
ARAYUZ_DILLERI = {"tr": "Türkçe", "en": "English"}

METINLER = {
    "tr": {
        "diller": ["Türkçe", "İngilizce", "Almanca", "Fransızca", "İspanyolca", "İtalyanca",
                   "Portekizce", "Rusça", "Azerice", "Felemenkçe", "Lehçe", "Ukraynaca",
                   "Japonca", "Korece", "Çince", "Arapça"],
        "on_ek": "Ekran Çevirmen: ",
        "ocr_yukleniyor": "OCR modeli yükleniyor...",
        "baslatilamadi": "Başlatılamadı: {e}",
        "hazir": "Hazır - çeviri bağlantısı çalışıyor ({ornek})",
        "baglanti_yok": "Çeviri bağlantısı kurulamadı: {e}",
        "hata_ayrinti": "Hata: {e} (ayrıntı: hata_kaydi.txt)",
        "servis_mesgul": "Bütün çeviri servisleri meşgul, {sn} sn sonra tekrar denenecek",
        "internet_hatasi": "İnternet bağlantı hatası: {e}",
        "sunucu_hatasi": "Çeviri sunucusu hata verdi ({kod}), {sn} sn bekleniyor",
        "sunucu_beklenmeyen": "Çeviri sunucusu beklenmeyen yanıt: {kod}",
        "yanit_okunamadi": "Çeviri yanıtı okunamadı",
        "tum_servisler_hata": "Hiçbir çeviri servisine ulaşılamadı ({hata})",
        "keyboard_yok": "'keyboard' paketi yok: pip install keyboard",
        "kisayol_kurulamadi": "Kısayollar kurulamadı (yönetici olarak açın): {e}",
        "hata_on_ek": "HATA - ",
        "ceviri_dili": "Çeviri dili: {ad}",
        "mod_altyazi": "Mod: sadece altyazılar",
        "mod_hepsi": "Mod: ekrandaki bütün yazılar",
        "gorunum_alt": "Görünüm: alt bant",
        "gorunum_ust": "Görünüm: yazının üstünde",
        "duraklatildi": "Duraklatıldı (F9 ile devam)",
        "calisiyor": "Çalışıyor",
        "arayuz_degisti": "Arayüz dili: Türkçe",
        "baslatiliyor": "Başlatılıyor...",
        "b_ceviri_dili": "ÇEVİRİ DİLİ",
        "b_arayuz_dili": "ARAYÜZ DİLİ",
        "b_ne": "NE ÇEVRİLSİN?",
        "r_altyazi": "Sadece altyazılar",
        "r_hepsi": "Bütün yazılar",
        "b_gorunum": "ÇEVİRİ NASIL GÖRÜNSÜN?",
        "r_ust": "Yazının üstünde",
        "r_alt": "Alt bantta",
        "b_saydamlik": "SAYDAMLIK",
        "d_duraklat": "⏸ Duraklat",
        "d_devam": "▶ Devam et",
        "d_gizle": "Gizle",
        "d_goster": "Göster",
        "b_son": "SON ÇEVİRİ",
        "b_kisayol": "KISAYOL TUŞLARI (oyun içinde de çalışır)",
        "k_dil": "Çeviri dilini değiştir",
        "k_mod": "Altyazılar / bütün yazılar",
        "k_gorunum": "Yazının üstünde / alt bant",
        "k_gizle": "Çevirileri gizle / göster",
        "k_duraklat": "Duraklat / devam et",
        "k_cik": "Programı kapat",
    },
    "en": {
        "diller": ["Turkish", "English", "German", "French", "Spanish", "Italian",
                   "Portuguese", "Russian", "Azerbaijani", "Dutch", "Polish", "Ukrainian",
                   "Japanese", "Korean", "Chinese", "Arabic"],
        "on_ek": "Ekran Çevirmen: ",
        "ocr_yukleniyor": "Loading OCR model...",
        "baslatilamadi": "Could not start: {e}",
        "hazir": "Ready - translation service connected ({ornek})",
        "baglanti_yok": "Could not reach the translation service: {e}",
        "hata_ayrinti": "Error: {e} (details: hata_kaydi.txt)",
        "servis_mesgul": "All translation services are busy, retrying in {sn} s",
        "internet_hatasi": "Internet connection error: {e}",
        "sunucu_hatasi": "Translation server error ({kod}), waiting {sn} s",
        "sunucu_beklenmeyen": "Unexpected response from translation server: {kod}",
        "yanit_okunamadi": "Could not read the translation response",
        "tum_servisler_hata": "No translation service could be reached ({hata})",
        "keyboard_yok": "'keyboard' package missing: pip install keyboard",
        "kisayol_kurulamadi": "Hotkeys could not be set (run as administrator): {e}",
        "hata_on_ek": "ERROR - ",
        "ceviri_dili": "Translation language: {ad}",
        "mod_altyazi": "Mode: subtitles only",
        "mod_hepsi": "Mode: all text on screen",
        "gorunum_alt": "View: bottom bar",
        "gorunum_ust": "View: over the text",
        "duraklatildi": "Paused (F9 to resume)",
        "calisiyor": "Running",
        "arayuz_degisti": "Interface language: English",
        "baslatiliyor": "Starting...",
        "b_ceviri_dili": "TRANSLATE TO",
        "b_arayuz_dili": "INTERFACE LANGUAGE",
        "b_ne": "WHAT TO TRANSLATE?",
        "r_altyazi": "Subtitles only",
        "r_hepsi": "All text",
        "b_gorunum": "HOW TO SHOW IT?",
        "r_ust": "Over the text",
        "r_alt": "Bottom bar",
        "b_saydamlik": "OPACITY",
        "d_duraklat": "⏸ Pause",
        "d_devam": "▶ Resume",
        "d_gizle": "Hide",
        "d_goster": "Show",
        "b_son": "LAST TRANSLATION",
        "b_kisayol": "HOTKEYS (work in-game too)",
        "k_dil": "Change translation language",
        "k_mod": "Subtitles / all text",
        "k_gorunum": "Over the text / bottom bar",
        "k_gizle": "Hide / show translations",
        "k_duraklat": "Pause / resume",
        "k_cik": "Quit",
    },
}

ARAYUZ = {"dil": "tr"}   # o anki arayüz dili (Uygulama ayarlardan doldurur)


def t(anahtar, **degerler):
    """Arayüz metnini seçili dilde döndürür."""
    tablo = METINLER.get(ARAYUZ["dil"], METINLER["tr"])
    metin = tablo.get(anahtar, METINLER["tr"].get(anahtar, anahtar))
    return metin.format(**degerler) if degerler else metin


def dil_adi(kod):
    tablo = METINLER.get(ARAYUZ["dil"], METINLER["tr"])["diller"]
    return tablo[DIL_KODLARI.index(kod)] if kod in DIL_KODLARI else kod


ANAHTAR_RENK = "#010203"          # kaplama penceresinde saydam olan renk


# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------
def sistem_dili():
    """Bilgisayarın arayüz dilinin kısa kodu: "tr", "en", "de"... (bilinmiyorsa "")."""
    try:
        import locale
        if sys.platform.startswith("win"):
            lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            ad = locale.windows_locale.get(lcid, "")
        else:
            ad = locale.getlocale()[0] or os.environ.get("LANG", "")
    except Exception:
        ad = ""
    return ad.replace("-", "_").split("_")[0].split(".")[0].lower()


def ilk_acilis_dili(ayarlar):
    """İlk açılışta: sistem Türkçe değilse arayüz İngilizce, çeviri dili sistem dili olsun."""
    kod = sistem_dili()
    if not kod or kod == "tr":
        return
    ayarlar["arayuz_dili"] = "en"
    hedef = {"zh": "zh-CN"}.get(kod, kod)
    ayarlar["hedef_dil"] = hedef if hedef in DIL_KODLARI else "en"
    liste = list(ayarlar["dil_listesi"])
    if ayarlar["hedef_dil"] in liste:
        liste.remove(ayarlar["hedef_dil"])
    ayarlar["dil_listesi"] = [ayarlar["hedef_dil"]] + liste


def ayarlari_yukle():
    ayarlar = dict(VARSAYILAN_AYARLAR)
    ayarlar["dil_listesi"] = list(VARSAYILAN_AYARLAR["dil_listesi"])
    if not os.path.exists(AYAR_DOSYASI):
        ilk_acilis_dili(ayarlar)
    else:
        try:
            with open(AYAR_DOSYASI, "r", encoding="utf-8") as f:
                ayarlar.update(json.load(f))
        except Exception as e:
            print("Ayar dosyası okunamadı, varsayılanlar kullanılıyor:", e)
    return ayarlar


def ayarlari_kaydet(ayarlar):
    try:
        with open(AYAR_DOSYASI, "w", encoding="utf-8") as f:
            json.dump(ayarlar, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Ayarlar kaydedilemedi:", e)


WINDOWS = sys.platform.startswith("win")


def dpi_farkindaligini_ac():
    """%125/%150 ölçekli ekranlarda koordinatlar kaymasın."""
    if not WINDOWS:
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def aktif_pencere_alani(haric_hwndler):
    """Öndeki pencerenin ekran koordinatları (sol, üst, gen, yük) ya da None."""
    if not WINDOWS:
        return None
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    hwnd = user32.GetForegroundWindow()
    if not hwnd or hwnd in haric_hwndler or user32.IsIconic(hwnd):
        return None
    r = wintypes.RECT()
    try:  # gölgeler hariç gerçek çerçeve
        ctypes.windll.dwmapi.DwmGetWindowAttribute(
            wintypes.HWND(hwnd), 9, ctypes.byref(r), ctypes.sizeof(r))
    except Exception:
        user32.GetWindowRect(hwnd, ctypes.byref(r))
    gen, yuk = r.right - r.left, r.bottom - r.top
    if gen < 200 or yuk < 120:
        return None
    return (r.left, r.top, gen, yuk)


HARF = re.compile(r"[^\W\d_]", re.UNICODE)
TURKCE_HARF = re.compile(r"[ğĞşŞıİçÇöÖüÜ]")


def cevrilmeye_deger_mi(metin, min_harf, hedef="tr"):
    if len(HARF.findall(metin)) < min_harf:
        return False
    if hedef == "tr" and TURKCE_HARF.search(metin):   # zaten Türkçe görünüyor
        return False
    return True


# --------------------------------------------------------------------------
# OCR: görüntüdeki yazı bloklarını bulur
# --------------------------------------------------------------------------
class Okuyucu:
    def __init__(self, min_guven):
        from rapidocr_onnxruntime import RapidOCR
        self.ocr = RapidOCR()
        self.min_guven = min_guven

    def bloklar(self, rgb_dizi):
        """[(x, y, gen, yuk, metin, satir_yuksekligi), ...] - paragraflara gruplanmış."""
        sonuc, _ = self.ocr(rgb_dizi)
        if not sonuc:
            return []
        satirlar = []
        for kutu, yazi, guven in sonuc:
            yazi = yazi.strip()
            if float(guven) < self.min_guven or not yazi:
                continue
            xs = [p[0] for p in kutu]
            ys = [p[1] for p in kutu]
            satirlar.append([min(xs), min(ys), max(xs), max(ys), yazi])
        satirlar.sort(key=lambda s: (s[1], s[0]))

        # Alt alta duran, yatayda örtüşen, benzer boydaki satırları paragraf yap
        paragraflar = []
        for x0, y0, x1, y1, yazi in satirlar:
            h = y1 - y0
            eklendi = False
            for p in reversed(paragraflar[-6:]):
                ph = p["satir_h"]
                dikey_bosluk = y0 - p["y1"]
                ortusme = min(x1, p["x1"]) - max(x0, p["x0"])
                if (-0.3 * h < dikey_bosluk < 0.45 * ph and ortusme > 0
                        and 0.6 < h / ph < 1.6):
                    p["x0"], p["x1"] = min(p["x0"], x0), max(p["x1"], x1)
                    p["y1"] = max(p["y1"], y1)
                    p["satirlar"].append(yazi)
                    eklendi = True
                    break
            if not eklendi:
                paragraflar.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1,
                                    "satir_h": h, "satirlar": [yazi]})
        return [
            (int(p["x0"]), int(p["y0"]), int(p["x1"] - p["x0"]), int(p["y1"] - p["y0"]),
             " ".join(p["satirlar"]), p["satir_h"])
            for p in paragraflar
        ]


# --------------------------------------------------------------------------
# Çeviri: toplu ve önbellekli
# --------------------------------------------------------------------------
class CeviriHatasi(Exception):
    pass


class _Saglayici:
    """Tek bir çeviri servisi. Hız sınırına takılınca bir süre dinlenir."""

    ad = ""

    def __init__(self, oturum):
        self.oturum = oturum
        self.bekle_bitis = 0.0
        self.ceza = 15

    def musait(self):
        return time.time() >= self.bekle_bitis

    def cezalandir(self, sure=None):
        self.bekle_bitis = time.time() + (sure if sure is not None else self.ceza)
        if sure is None:
            self.ceza = min(self.ceza * 2, 300)

    def basarili(self):
        self.ceza = 15

    def _kontrol(self, r):
        if r.status_code == 429 or r.status_code >= 500:
            self.cezalandir()
            raise CeviriHatasi(f"{self.ad}: {r.status_code}")
        if r.status_code != 200:
            self.cezalandir(60)
            raise CeviriHatasi(f"{self.ad}: {r.status_code}")

    def _istek(self, yontem, url, **kw):
        try:
            return getattr(self.oturum, yontem)(url, timeout=8, **kw)
        except Exception as e:
            self.cezalandir(5)
            raise CeviriHatasi(t("internet_hatasi", e=type(e).__name__))

    def cevir(self, metinler, kaynak, hedef):
        raise NotImplementedError


class GoogleGtx(_Saglayici):
    ad = "Google"
    URL = "https://translate.googleapis.com/translate_a/single"

    def _tek(self, metin, kaynak, hedef):
        r = self._istek("get", self.URL, params={
            "client": "gtx", "sl": kaynak, "tl": hedef, "dt": "t", "q": metin[:1800]})
        self._kontrol(r)
        try:
            return "".join(p[0] for p in r.json()[0] if p and p[0])
        except Exception:
            raise CeviriHatasi(t("yanit_okunamadi"))

    def cevir(self, metinler, kaynak, hedef):
        birlesik = self._tek("\n".join(metinler), kaynak, hedef)
        parcalar = [s.strip() for s in birlesik.split("\n")]
        if len(parcalar) == len(metinler):
            return parcalar
        if len(metinler) == 1:
            return [birlesik.strip()]
        # Satırlar karıştıysa en uzun birkaç metni tek tek çevir
        sonuc = [""] * len(metinler)
        for i in sorted(range(len(metinler)), key=lambda i: -len(metinler[i]))[:4]:
            sonuc[i] = self._tek(metinler[i], kaynak, hedef).strip()
        return sonuc


class Microsoft(_Saglayici):
    """Microsoft Translator (Edge tarayıcısının ücretsiz çeviri hizmeti)."""

    ad = "Microsoft"
    AUTH = "https://edge.microsoft.com/translate/auth"
    URL = "https://api.cognitive.microsofttranslator.com/translate"
    KODLAR = {"zh-CN": "zh-Hans", "zh": "zh-Hans"}

    def __init__(self, oturum):
        super().__init__(oturum)
        self.jeton = None
        self.jeton_zamani = 0.0

    def _jeton(self):
        if not self.jeton or time.time() - self.jeton_zamani > 480:
            r = self._istek("get", self.AUTH)
            self._kontrol(r)
            self.jeton = r.text.strip()
            self.jeton_zamani = time.time()
        return self.jeton

    def cevir(self, metinler, kaynak, hedef):
        params = {"api-version": "3.0", "to": self.KODLAR.get(hedef, hedef)}
        if kaynak and kaynak != "auto":
            params["from"] = self.KODLAR.get(kaynak, kaynak)
        govde = [{"Text": m[:4000]} for m in metinler]
        for deneme in range(2):
            r = self._istek("post", self.URL, params=params, json=govde,
                            headers={"Authorization": "Bearer " + self._jeton()})
            if r.status_code == 401 and deneme == 0:
                self.jeton = None      # jetonun süresi dolmuş, yenile
                continue
            break
        self._kontrol(r)
        try:
            return [o["translations"][0]["text"] for o in r.json()]
        except Exception:
            raise CeviriHatasi(t("yanit_okunamadi"))


class GoogleSozluk(_Saglayici):
    """Google'ın Chrome eklentisi için kullanılan ayrı adresi (ayrı bir hız sınırı vardır)."""

    ad = "Google 2"
    URL = "https://clients5.google.com/translate_a/t"

    def cevir(self, metinler, kaynak, hedef):
        params = [("client", "dict-chrome-ex"), ("sl", kaynak), ("tl", hedef)]
        params += [("q", m[:1800]) for m in metinler]
        if sum(len(m) for m in metinler) < 1500:
            r = self._istek("get", self.URL, params=params)
        else:
            r = self._istek("post", self.URL, data=params)
        self._kontrol(r)
        try:
            veri = r.json()
            if isinstance(veri, str):
                veri = [veri]
            sonuc = [o[0] if isinstance(o, list) else o for o in veri]
        except Exception:
            raise CeviriHatasi(t("yanit_okunamadi"))
        if len(sonuc) != len(metinler):
            raise CeviriHatasi(t("yanit_okunamadi"))
        return [str(s).strip() for s in sonuc]


class Lingva(_Saglayici):
    """Lingva Translate: açık kaynaklı Google çeviri arayüzü. Birden fazla gönüllü sunucusu denenir."""

    ad = "Lingva"
    SUNUCULAR = ["lingva.ml", "lingva.lunar.icu", "translate.plausibility.cloud", "lingva.garudalinux.org"]

    def __init__(self, oturum):
        super().__init__(oturum)
        self.sira = 0

    def cevir(self, metinler, kaynak, hedef):
        from urllib.parse import quote
        birlesik = "\n".join(m[:1500] for m in metinler)
        son_hata = None
        for _ in range(len(self.SUNUCULAR)):
            sunucu = self.SUNUCULAR[self.sira % len(self.SUNUCULAR)]
            url = f"https://{sunucu}/api/v1/{kaynak or 'auto'}/{hedef}/{quote(birlesik, safe='')}"
            try:
                r = self.oturum.get(url, timeout=8)
                if r.status_code == 200:
                    metin = r.json().get("translation", "")
                    parcalar = [s.strip() for s in metin.split("\n")]
                    if len(parcalar) == len(metinler):
                        return parcalar
                    if len(metinler) == 1:
                        return [metin.strip()]
                    raise CeviriHatasi(t("yanit_okunamadi"))
                son_hata = f"{self.ad} ({sunucu}): {r.status_code}"
            except CeviriHatasi:
                raise
            except Exception as e:
                son_hata = f"{self.ad} ({sunucu}): {type(e).__name__}"
            self.sira += 1          # bu sunucu çalışmadı, sıradakine geç
        self.cezalandir()
        raise CeviriHatasi(son_hata or self.ad)


class MyMemory(_Saglayici):
    """MyMemory: anahtarsız ücretsiz çeviri. 'mymemory_eposta' ayarı günlük kotayı artırır."""

    ad = "MyMemory"
    URL = "https://api.mymemory.translated.net/get"

    def __init__(self, oturum, eposta=""):
        super().__init__(oturum)
        self.eposta = eposta

    def cevir(self, metinler, kaynak, hedef):
        kaynak = "en" if not kaynak or kaynak == "auto" else kaynak
        sonuc = []
        for m in metinler:
            params = {"q": m[:480], "langpair": f"{kaynak}|{hedef}"}
            if self.eposta:
                params["de"] = self.eposta
            r = self._istek("get", self.URL, params=params)
            self._kontrol(r)
            try:
                veri = r.json()
            except Exception:
                raise CeviriHatasi(t("yanit_okunamadi"))
            if str(veri.get("responseStatus")) == "429" or "QUOTA" in str(veri.get("responseDetails", "")).upper():
                self.cezalandir(3600)       # günlük kota doldu
                raise CeviriHatasi(f"{self.ad}: kota")
            sonuc.append(html.unescape(veri.get("responseData", {}).get("translatedText", "")).strip())
        return sonuc


class DeepL(_Saglayici):
    """DeepL API (isteğe bağlı): ayarlar.json'a 'deepl_anahtar' yazılırsa ilk sırada kullanılır."""

    ad = "DeepL"

    def __init__(self, oturum, anahtar):
        super().__init__(oturum)
        self.anahtar = anahtar
        ucretsiz = anahtar.endswith(":fx")
        self.url = "https://api-free.deepl.com/v2/translate" if ucretsiz else "https://api.deepl.com/v2/translate"

    def cevir(self, metinler, kaynak, hedef):
        hedef_kod = {"en": "EN-US", "pt": "PT-PT", "zh-CN": "ZH"}.get(hedef, hedef.upper())
        veri = [("text", m[:4000]) for m in metinler] + [("target_lang", hedef_kod)]
        if kaynak and kaynak != "auto":
            veri.append(("source_lang", kaynak.split("-")[0].upper()))
        r = self._istek("post", self.url, data=veri,
                        headers={"Authorization": "DeepL-Auth-Key " + self.anahtar})
        if r.status_code == 456:            # aylık kota doldu
            self.cezalandir(3600)
            raise CeviriHatasi(f"{self.ad}: kota")
        self._kontrol(r)
        try:
            return [o["text"] for o in r.json()["translations"]]
        except Exception:
            raise CeviriHatasi(t("yanit_okunamadi"))


class LibreTranslate(_Saglayici):
    """LibreTranslate: tamamen açık kaynak. 'libretranslate_url' (ve gerekirse anahtar) ayarlanırsa kullanılır."""

    ad = "LibreTranslate"

    def __init__(self, oturum, url, anahtar=""):
        super().__init__(oturum)
        self.url = url.rstrip("/") + "/translate"
        self.anahtar = anahtar

    def cevir(self, metinler, kaynak, hedef):
        govde = {"q": [m[:2000] for m in metinler], "source": kaynak or "auto",
                 "target": {"zh-CN": "zh"}.get(hedef, hedef), "format": "text"}
        if self.anahtar:
            govde["api_key"] = self.anahtar
        r = self._istek("post", self.url, json=govde)
        self._kontrol(r)
        try:
            cevap = r.json()["translatedText"]
        except Exception:
            raise CeviriHatasi(t("yanit_okunamadi"))
        return cevap if isinstance(cevap, list) else [cevap]


class Cevirmen:
    """Birden fazla ücretsiz servisi sırayla dener: biri sınıra takılırsa hemen diğerine geçer.
    Toplu çeviri yapar, sonuçları önbellekte tutar."""

    MIN_ARALIK = 0.6          # iki istek arasında en az bu kadar saniye

    def __init__(self, kaynak, hedef, ayarlar=None):
        import requests
        self.oturum = requests.Session()
        self.oturum.headers["User-Agent"] = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0 Safari/537.36 Edg/131.0")
        self.kaynak = kaynak or "auto"
        self.hedef = hedef
        self.onbellek = {}
        self.son_istek = 0.0
        self.saglayicilar = self._servisleri_kur(ayarlar or {})
        self.aktif = ""

    def _servisleri_kur(self, a):
        """Ayarlardaki sıraya göre servisleri hazırlar. Anahtar isteyenler yalnızca anahtar varsa eklenir."""
        o = self.oturum
        hazir = {
            "google": lambda: GoogleGtx(o),
            "microsoft": lambda: Microsoft(o),
            "google2": lambda: GoogleSozluk(o),
            "lingva": lambda: Lingva(o),
            "mymemory": lambda: MyMemory(o, a.get("mymemory_eposta", "")),
            "deepl": lambda: DeepL(o, a["deepl_anahtar"]) if a.get("deepl_anahtar") else None,
            "libretranslate": lambda: (LibreTranslate(o, a["libretranslate_url"], a.get("libretranslate_anahtar", ""))
                                       if a.get("libretranslate_url") else None),
        }
        sira = a.get("ceviri_servisleri") or ["deepl", "google", "microsoft", "google2",
                                               "lingva", "mymemory", "libretranslate"]
        liste = []
        for ad in sira:
            kur = hazir.get(str(ad).lower())
            servis = kur() if kur else None
            if servis:
                liste.append(servis)
        return liste or [GoogleGtx(o), Microsoft(o)]

    def _servislerle_cevir(self, metinler):
        bekle = self.son_istek + self.MIN_ARALIK - time.time()
        if bekle > 0:
            time.sleep(bekle)
        hatalar = []
        for s in self.saglayicilar:
            if not s.musait():
                continue
            self.son_istek = time.time()
            try:
                sonuc = s.cevir(metinler, self.kaynak, self.hedef)
            except CeviriHatasi as e:
                hatalar.append(str(e))
                continue
            except Exception as e:
                s.cezalandir(30)
                hatalar.append(f"{s.ad}: {type(e).__name__}")
                continue
            s.basarili()
            self.aktif = s.ad
            return sonuc
        if not any(s.musait() for s in self.saglayicilar):
            kalan = int(max(0, min(s.bekle_bitis for s in self.saglayicilar) - time.time())) + 1
            raise CeviriHatasi(t("servis_mesgul", sn=kalan))
        raise CeviriHatasi(t("tum_servisler_hata", hata="; ".join(hatalar)))

    # ---- önbellek: OCR'ın küçük farklarını aynı metin say ----
    def _onbellekte_bul(self, metin):
        if metin in self.onbellek:
            return self.onbellek[metin]
        anahtarlar = list(self.onbellek)[-400:]
        yakin = difflib.get_close_matches(metin, anahtarlar, n=1, cutoff=0.9)
        if yakin:
            c = self.onbellek[yakin[0]]
            self.onbellek[metin] = c
            return c
        return None

    def toplu_cevir(self, metinler):
        sonuc = {m: self._onbellekte_bul(m) for m in dict.fromkeys(metinler)}
        eksik = [m for m, c in sonuc.items() if c is None]
        if eksik:
            for m, c in zip(eksik, self._servislerle_cevir(eksik)):
                sonuc[m] = self.onbellek[m] = c
        if len(self.onbellek) > 3000:
            self.onbellek.clear()
        return [sonuc.get(m) or "" for m in metinler]

    def baglanti_testi(self):
        cevap = self._servislerle_cevir(["Hello, how are you?"])[0]
        return f"{self.aktif}: {cevap}"


def hata_kaydet(metin):
    try:
        with open(os.path.join(VERI_KLASORU, "hata_kaydi.txt"),
                  "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + metin + "\n")
    except Exception:
        pass


# --------------------------------------------------------------------------
# Arka plan döngüsü: ekranı oku -> çevir -> kaplamaya gönder
# --------------------------------------------------------------------------
class Tarayici(threading.Thread):
    def __init__(self, ayarlar, cikti, haric_hwndler):
        super().__init__(daemon=True)
        self.ayarlar = ayarlar
        self.cikti = cikti
        self.haric = haric_hwndler
        self.calisiyor = threading.Event()
        self.calisiyor.set()
        self.dur = threading.Event()
        self.son_kucuk = None
        self.son_gonderilen = None
        self.gosterilen_ceviriler = set()   # kendi yazımızı tekrar okumayalım

    def sifirla(self):
        self.son_kucuk = None
        self.son_gonderilen = None

    def run(self):
        import mss
        import numpy as np

        time.sleep(3)   # açılışta imza birkaç saniye görünsün
        self.cikti.put(("durum", t("ocr_yukleniyor")))
        try:
            okuyucu = Okuyucu(self.ayarlar["min_guven"])
            cevirmen = Cevirmen(self.ayarlar["kaynak_dil"], self.ayarlar["hedef_dil"], self.ayarlar)
        except Exception as e:
            self.cikti.put(("hata", t("baslatilamadi", e=e)))
            return
        try:
            ornek = cevirmen.baglanti_testi()
            self.cikti.put(("durum", t("hazir", ornek=ornek)))
        except CeviriHatasi as e:
            hata_kaydet("Bağlantı testi: " + str(e))
            self.cikti.put(("hata", t("baglanti_yok", e=e)))

        with (getattr(mss, "MSS", None) or mss.mss)() as ekran:
            ana_ekran = ekran.monitors[1]
            son_alan = None
            while not self.dur.is_set():
                time.sleep(self.ayarlar["tarama_araligi_sn"])
                if not self.calisiyor.is_set():
                    continue
                try:
                    alan = None
                    if self.ayarlar["kaynak"] == "pencere":
                        alan = aktif_pencere_alani(self.haric) or son_alan
                    if not alan:
                        alan = (ana_ekran["left"], ana_ekran["top"],
                                ana_ekran["width"], ana_ekran["height"])
                    # F11 ile dil değiştiyse çevirmeni güncelle
                    if cevirmen.hedef != self.ayarlar["hedef_dil"]:
                        cevirmen.hedef = self.ayarlar["hedef_dil"]
                        cevirmen.onbellek.clear()
                        self.sifirla()
                    if alan != son_alan:
                        self.sifirla()
                    son_alan = alan
                    sol, ust, gen, yuk = alan

                    ham = ekran.grab({"left": sol, "top": ust, "width": gen, "height": yuk})
                    goruntu = np.frombuffer(ham.rgb, dtype=np.uint8).reshape(yuk, gen, 3)

                    # Altyazı modunda sadece alttaki altyazı bandını oku
                    altyazi_modu = self.ayarlar["okuma_modu"] == "altyazi"
                    kx = ky = 0
                    if altyazi_modu:
                        bs, bu, bsg, ba = self.ayarlar["altyazi_bandi"]
                        kx, ky = int(gen * bs), int(yuk * bu)
                        goruntu = goruntu[ky:int(yuk * ba), kx:int(gen * bsg)]
                    goruntu = np.ascontiguousarray(goruntu)

                    # Ekran neredeyse aynıysa tekrar okuma (işlemciyi yormaz)
                    kucuk = goruntu[::16, ::16].astype(np.int16)
                    if (self.son_kucuk is not None and kucuk.shape == self.son_kucuk.shape
                            and np.abs(kucuk - self.son_kucuk).mean() < self.ayarlar["degisim_esigi"]):
                        continue
                    self.son_kucuk = kucuk

                    bloklar = [
                        b for b in okuyucu.bloklar(goruntu)
                        if cevrilmeye_deger_mi(b[4], self.ayarlar["min_harf"], self.ayarlar["hedef_dil"])
                        and b[4] not in self.gosterilen_ceviriler
                        and (not altyazi_modu
                             or len(b[4].split()) >= self.ayarlar["altyazi_min_kelime"])
                    ]
                    try:
                        ceviriler = cevirmen.toplu_cevir([b[4] for b in bloklar]) if bloklar else []
                    except CeviriHatasi as e:
                        hata_kaydet(str(e))
                        self.cikti.put(("uyari", str(e)))
                        self.son_kucuk = None      # ekran değişmese de tekrar dene
                        time.sleep(1.0)
                        continue

                    sonuc = []
                    for (x, y, w, h, metin, satir_h), tr in zip(bloklar, ceviriler):
                        if not tr or tr.lower() == metin.lower():
                            continue
                        sonuc.append((sol + kx + x, ust + ky + y, w, h, tr, satir_h))
                        self.gosterilen_ceviriler.add(tr)
                    if len(self.gosterilen_ceviriler) > 2000:
                        self.gosterilen_ceviriler.clear()

                    # Değişiklik yoksa kaplamayı yeniden çizme (titreme olmasın)
                    imza = [(x // 12, y // 12, t) for x, y, _, _, t, _ in sonuc]
                    if imza == self.son_gonderilen:
                        continue
                    self.son_gonderilen = imza
                    self.cikti.put(("bloklar", (alan, sonuc)))
                except Exception as e:
                    import traceback
                    hata_kaydet(traceback.format_exc())
                    self.cikti.put(("hata", t("hata_ayrinti", e=e)))
                    time.sleep(1.5)


# --------------------------------------------------------------------------
# Kaplama: tüm ekranı örten, saydam, tıklamaları geçiren pencere
# --------------------------------------------------------------------------
class Kaplama:
    def __init__(self, kok, ayarlar):
        self.kok = kok
        self.ayarlar = ayarlar
        import mss
        with (getattr(mss, "MSS", None) or mss.mss)() as e:
            sanal = e.monitors[0]     # tüm monitörleri kapsayan alan
        self.ox, self.oy = sanal["left"], sanal["top"]
        kok.overrideredirect(True)
        kok.geometry(f'{sanal["width"]}x{sanal["height"]}+{self.ox}+{self.oy}')
        kok.attributes("-topmost", True)
        kok.attributes("-alpha", ayarlar["saydamlik"])
        kok.configure(bg=ANAHTAR_RENK)
        if WINDOWS:
            kok.attributes("-transparentcolor", ANAHTAR_RENK)
        self.tuval = tk.Canvas(kok, bg=ANAHTAR_RENK, highlightthickness=0)
        self.tuval.pack(fill="both", expand=True)
        self.gizli = False
        self.son_veri = None
        kok.update_idletasks()
        self.hwnd = self._pencereyi_ayarla()

    def _pencereyi_ayarla(self):
        if not WINDOWS:
            return None
        user32 = ctypes.windll.user32
        hwnd = user32.GetAncestor(self.kok.winfo_id(), 2) or self.kok.winfo_id()
        try:
            stil = user32.GetWindowLongW(hwnd, -20)
            # katmanlı + tıklamaları geçir + görev çubuğunda görünme + odak çalma
            user32.SetWindowLongW(hwnd, -20, stil | 0x80000 | 0x20 | 0x80 | 0x08000000)
        except Exception as e:
            print("Tıklama geçirgenliği ayarlanamadı:", e)
        try:
            # Kaplamayı ekran görüntüsünden hariç tut -> kendi çevirimizi tekrar okumayız
            user32.SetWindowDisplayAffinity(hwnd, 0x11)
        except Exception:
            pass
        return hwnd

    def ciz(self, veri):
        self.son_veri = veri
        self.tuval.delete("all")
        if self.gizli or not veri:
            return
        alan, bloklar = veri
        if not bloklar:
            return
        if self.ayarlar["gorunum"] == "altyazi":
            self._altyazi_ciz(alan, bloklar)
        else:
            altyazi = self.ayarlar["okuma_modu"] == "altyazi"
            for x, y, w, h, tr, satir_h in bloklar:
                if altyazi:
                    self._altyazi_kutusu(x - self.ox, y - self.oy, w, h, tr, satir_h)
                else:
                    self._kutu_ciz(x - self.ox, y - self.oy, w, h, tr, satir_h)

    def _kutu_ciz(self, x, y, w, h, metin, satir_h):
        boyut = max(11, min(40, int(satir_h * 0.72)))
        yazi = self.tuval.create_text(
            x + 3, y + 1, text=metin, anchor="nw",
            width=max(w + 40, boyut * 8), fill=self.ayarlar["yazi_rengi"],
            font=("Segoe UI", -boyut, "bold"),
        )
        x0, y0, x1, y1 = self.tuval.bbox(yazi)
        # orijinal yazıyı tamamen örtecek kadar büyük arka plan
        arka = self.tuval.create_rectangle(
            min(x0, x) - 4, min(y0, y) - 2, max(x1, x + w) + 4, max(y1, y + h) + 3,
            fill=self.ayarlar["arka_plan"], outline="#3A7BD5", width=1,
        )
        self.tuval.tag_lower(arka, yazi)

    def _altyazi_kutusu(self, x, y, w, h, metin, satir_h):
        """Film altyazısı gibi: siyah kutu, ortalanmış büyük beyaz yazı, orijinali örter."""
        boyut = max(16, min(48, int(satir_h * 0.9)))
        ekran_gen = self.kok.winfo_width() or self.kok.winfo_screenwidth()
        cx = x + w // 2
        yazi = self.tuval.create_text(
            cx, y, text=metin, anchor="n", justify="center",
            width=min(max(int(w * 1.25), boyut * 16), int(ekran_gen * 0.8)),
            fill=self.ayarlar["yazi_rengi"], font=("Segoe UI Semibold", -boyut),
        )
        x0, y0, x1, y1 = self.tuval.bbox(yazi)
        # yazıyı orijinal bloğun dikey ortasına hizala
        kaydir = (y + h // 2) - (y0 + y1) // 2
        if kaydir < 0:
            self.tuval.move(yazi, 0, kaydir)
            y0, y1 = y0 + kaydir, y1 + kaydir
        pad_x, pad_y = int(boyut * 1.1), int(boyut * 0.45)
        arka = self.tuval.create_rectangle(
            min(x0 - pad_x, x - 6), min(y0 - pad_y, y - 4),
            max(x1 + pad_x, x + w + 6), max(y1 + pad_y, y + h + 4),
            fill=self.ayarlar["arka_plan"], outline="",
        )
        self.tuval.tag_lower(arka, yazi)

    def _altyazi_ciz(self, alan, bloklar):
        sol, ust, gen, yuk = alan
        metin = "\n".join(b[4] for b in bloklar)
        boyut = self.ayarlar["altyazi_yazi_boyutu"]
        cx, alt = sol - self.ox + gen // 2, ust - self.oy + yuk - 40
        yazi = self.tuval.create_text(
            cx, alt, text=metin, anchor="s", justify="center", width=int(gen * 0.85),
            fill=self.ayarlar["yazi_rengi"], font=("Segoe UI", boyut, "bold"),
        )
        x0, y0, x1, y1 = self.tuval.bbox(yazi)
        arka = self.tuval.create_rectangle(x0 - 14, y0 - 8, x1 + 14, y1 + 8,
                                           fill=self.ayarlar["arka_plan"], outline="")
        self.tuval.tag_lower(arka, yazi)

    def durum_goster(self, metin):
        self.tuval.delete("durum")
        if not metin:
            return
        on_ek = "" if metin.startswith("Ekran Çevirmen") else t("on_ek")
        yazi = self.tuval.create_text(20, 20, text=on_ek + metin, anchor="nw",
                                      fill="#FFD54F", font=("Segoe UI", 13, "bold"),
                                      tags="durum")
        x0, y0, x1, y1 = self.tuval.bbox(yazi)
        arka = self.tuval.create_rectangle(x0 - 8, y0 - 5, x1 + 8, y1 + 5,
                                           fill="#202020", outline="", tags="durum")
        self.tuval.tag_lower(arka, yazi)

    def gizle_goster(self):
        self.gizli = not self.gizli
        self.ciz(self.son_veri)


# --------------------------------------------------------------------------
# Uygulama
# --------------------------------------------------------------------------
class KontrolPaneli:
    """Küçük kontrol penceresi: dil, mod, görünüm, düğmeler, kısayollar, imza."""

    ARKA = "#16181D"
    KART = "#20232A"
    YAZI = "#E8EAED"
    SOLUK = "#9AA0A6"
    VURGU = "#3A7BD5"

    def __init__(self, uyg, konum=None):
        self.uyg = uyg
        a = uyg.ayarlar
        self.p = p = tk.Toplevel(uyg.kok)
        p.title(f"Ekran Çevirmen v{SURUM}")
        if WINDOWS:
            try:
                p.iconbitmap(kaynak_yolu(os.path.join("assets", "icon.ico")))
            except Exception:
                pass
        p.configure(bg=self.ARKA)
        p.resizable(False, False)
        p.attributes("-topmost", True)
        p.protocol("WM_DELETE_WINDOW", lambda: uyg._komut("cik"))

        from tkinter import ttk
        stil = ttk.Style(p)
        try:
            stil.theme_use("clam")
        except Exception:
            pass
        stil.configure("Koyu.TCombobox", fieldbackground=self.KART, background=self.KART,
                       foreground=self.YAZI, arrowcolor=self.YAZI, bordercolor="#33373F",
                       selectbackground=self.KART, selectforeground=self.YAZI)
        stil.map("Koyu.TCombobox", fieldbackground=[("readonly", self.KART)],
                 foreground=[("readonly", self.YAZI)])
        p.option_add("*TCombobox*Listbox.background", self.KART)
        p.option_add("*TCombobox*Listbox.foreground", self.YAZI)
        p.option_add("*TCombobox*Listbox.selectBackground", self.VURGU)

        F = "Segoe UI"
        dis = tk.Frame(p, bg=self.ARKA, padx=16, pady=14)
        dis.pack(fill="both")

        # --- başlık ---
        tk.Label(dis, text="Ekran Çevirmen", bg=self.ARKA, fg=self.YAZI,
                 font=(F, 17, "bold")).grid(row=0, column=0, sticky="w")
        tk.Label(dis, text=f"v{SURUM}", bg=self.ARKA, fg=self.SOLUK,
                 font=(F, 10)).grid(row=0, column=1, sticky="e")

        # --- durum ---
        durum = tk.Frame(dis, bg=self.KART, padx=10, pady=7)
        durum.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 10))
        self.nokta = tk.Label(durum, text="●", bg=self.KART, fg="#FFB300", font=(F, 12))
        self.nokta.pack(side="left")
        self.durum_yazi = tk.Label(durum, text=t("baslatiliyor"), bg=self.KART, fg=self.YAZI,
                                   font=(F, 10), anchor="w", wraplength=290, justify="left")
        self.durum_yazi.pack(side="left", padx=(6, 0), fill="x")

        satir = 2

        def baslik(metin):
            nonlocal satir
            tk.Label(dis, text=metin, bg=self.ARKA, fg=self.SOLUK, font=(F, 9, "bold")
                     ).grid(row=satir, column=0, columnspan=2, sticky="w", pady=(6, 2))
            satir += 1

        # --- çeviri dili ---
        baslik(t("b_ceviri_dili"))
        self.dil_secim = tk.StringVar(value=dil_adi(a["hedef_dil"]))
        kutu = ttk.Combobox(dis, textvariable=self.dil_secim, state="readonly", width=30,
                            values=[dil_adi(k) for k in DIL_KODLARI],
                            style="Koyu.TCombobox", font=(F, 10))
        kutu.grid(row=satir, column=0, columnspan=2, sticky="ew")
        kutu.bind("<<ComboboxSelected>>", self._dil_secildi)
        satir += 1

        def secenekler(degisken, ikililer, komut):
            nonlocal satir
            cerceve = tk.Frame(dis, bg=self.ARKA)
            cerceve.grid(row=satir, column=0, columnspan=2, sticky="w")
            for deger, yazi in ikililer:
                tk.Radiobutton(cerceve, text=yazi, value=deger, variable=degisken,
                               command=komut, bg=self.ARKA, fg=self.YAZI,
                               selectcolor=self.KART, activebackground=self.ARKA,
                               activeforeground=self.YAZI, font=(F, 10),
                               highlightthickness=0).pack(side="left", padx=(0, 10))
            satir += 1

        baslik(t("b_ne"))
        self.mod = tk.StringVar(value=a["okuma_modu"])
        secenekler(self.mod, [("altyazi", t("r_altyazi")), ("hepsi", t("r_hepsi"))],
                   lambda: uyg._mod_ayarla(self.mod.get()))

        baslik(t("b_gorunum"))
        self.gorunum = tk.StringVar(value=a["gorunum"])
        secenekler(self.gorunum, [("yerinde", t("r_ust")), ("altyazi", t("r_alt"))],
                   lambda: uyg._gorunum_ayarla(self.gorunum.get()))

        baslik(t("b_arayuz_dili"))
        self.arayuz = tk.StringVar(value=a.get("arayuz_dili", "tr"))
        secenekler(self.arayuz, list(ARAYUZ_DILLERI.items()),
                   lambda: uyg._arayuz_dili_ayarla(self.arayuz.get()))

        baslik(t("b_saydamlik"))
        self.saydam = tk.Scale(dis, from_=40, to=100, orient="horizontal", showvalue=True,
                               bg=self.ARKA, fg=self.YAZI, troughcolor=self.KART,
                               highlightthickness=0, bd=0, sliderrelief="flat",
                               activebackground=self.VURGU, font=(F, 8),
                               command=lambda v: uyg._saydamlik_ayarla(int(v) / 100))
        self.saydam.set(int(a["saydamlik"] * 100))
        self.saydam.grid(row=satir, column=0, columnspan=2, sticky="ew")
        satir += 1

        # --- düğmeler ---
        dugmeler = tk.Frame(dis, bg=self.ARKA)
        dugmeler.grid(row=satir, column=0, columnspan=2, sticky="ew", pady=(10, 4))
        satir += 1

        def dugme(metin, komut, renk):
            return tk.Button(dugmeler, text=metin, command=komut, bg=renk, fg="white",
                             activebackground=renk, activeforeground="white", relief="flat",
                             font=(F, 10, "bold"), padx=10, pady=6, cursor="hand2", bd=0)
        self.duraklat_dugme = dugme(t("d_duraklat"), lambda: uyg._komut("duraklat"), self.VURGU)
        self.duraklat_dugme.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self.gizle_dugme = dugme(t("d_gizle"), lambda: uyg._komut("gizle"), "#3C4048")
        self.gizle_dugme.pack(side="left", expand=True, fill="x", padx=(4, 0))

        # --- son çeviri ---
        baslik(t("b_son"))
        self.son = tk.Label(dis, text="—", bg=self.KART, fg=self.YAZI, font=(F, 10),
                            wraplength=300, justify="left", anchor="nw", padx=8, pady=6,
                            height=3)
        self.son.grid(row=satir, column=0, columnspan=2, sticky="ew")
        satir += 1

        # --- kısayollar ---
        baslik(t("b_kisayol"))
        tuslar = [
            (a.get("dil_tusu", "f11").upper(), t("k_dil")),
            ("F8", t("k_mod")),
            ("F6", t("k_gorunum")),
            ("F7", t("k_gizle")),
            ("F9", t("k_duraklat")),
            ("F10", t("k_cik")),
        ]
        kisa = tk.Frame(dis, bg=self.ARKA)
        kisa.grid(row=satir, column=0, columnspan=2, sticky="w")
        satir += 1
        for i, (tus, aciklama) in enumerate(tuslar):
            tk.Label(kisa, text=tus, bg=self.KART, fg=self.YAZI, font=("Consolas", 9, "bold"),
                     width=9, pady=1).grid(row=i, column=0, sticky="w", pady=1)
            tk.Label(kisa, text=aciklama, bg=self.ARKA, fg=self.SOLUK, font=(F, 9)
                     ).grid(row=i, column=1, sticky="w", padx=(8, 0))

        # --- imza ---
        tk.Frame(dis, bg="#33373F", height=1).grid(row=satir, column=0, columnspan=2,
                                                   sticky="ew", pady=(12, 6))
        satir += 1
        tk.Label(dis, text=GELISTIRICI, bg=self.ARKA, fg=self.YAZI, font=(F, 10, "bold")
                 ).grid(row=satir, column=0, sticky="w")
        baglantilar = tk.Frame(dis, bg=self.ARKA)
        baglantilar.grid(row=satir, column=1, sticky="e")
        for yazi, adres in (("GitHub", GITHUB), ("LinkedIn", LINKEDIN)):
            link = tk.Label(baglantilar, text=yazi, bg=self.ARKA, fg="#6EA8FE",
                            font=(F, 9, "underline"), cursor="hand2")
            link.pack(side="left", padx=(10, 0))
            link.bind("<Button-1>", lambda e, u=adres: __import__("webbrowser").open(u))

        dis.columnconfigure(0, weight=1)
        p.update_idletasks()
        if konum:
            p.geometry(f"+{konum[0]}+{konum[1]}")
        else:  # sağ alt köşeye yerleştir
            g, y = p.winfo_reqwidth(), p.winfo_reqheight()
            p.geometry(f"+{p.winfo_screenwidth() - g - 30}+{max(20, p.winfo_screenheight() - y - 90)}")
        self.hwnd = self._ayarla()

    def _ayarla(self):
        if not WINDOWS:
            return None
        user32 = ctypes.windll.user32
        hwnd = user32.GetAncestor(self.p.winfo_id(), 2) or self.p.winfo_id()
        try:  # panel ekran görüntüsüne girmesin, kendi yazısını çevirmeyelim
            user32.SetWindowDisplayAffinity(hwnd, 0x11)
        except Exception:
            pass
        return hwnd

    def _dil_secildi(self, _):
        ad = self.dil_secim.get()
        for kod in DIL_KODLARI:
            if dil_adi(kod) == ad:
                self.uyg._dil_ayarla(kod)
                break

    def yenile(self):
        a = self.uyg.ayarlar
        self.dil_secim.set(dil_adi(a["hedef_dil"]))
        self.mod.set(a["okuma_modu"])
        self.gorunum.set(a["gorunum"])
        calisiyor = self.uyg.tarayici.calisiyor.is_set()
        self.duraklat_dugme.configure(text=t("d_duraklat") if calisiyor else t("d_devam"),
                                      bg=self.VURGU if calisiyor else "#2E9E5B",
                                      activebackground=self.VURGU if calisiyor else "#2E9E5B")
        self.gizle_dugme.configure(text=t("d_goster") if self.uyg.kaplama.gizli else t("d_gizle"))

    def durum(self, metin, tur="bilgi"):
        renk = {"bilgi": "#34C759", "uyari": "#FFB300", "hata": "#FF453A"}[tur]
        self.nokta.configure(fg=renk)
        self.durum_yazi.configure(text=metin)

    def son_ceviri(self, metin):
        if metin:
            self.son.configure(text=metin if len(metin) < 220 else metin[:217] + "...")


class Uygulama:
    def __init__(self):
        dpi_farkindaligini_ac()
        self.ayarlar = ayarlari_yukle()
        ARAYUZ["dil"] = self.ayarlar.get("arayuz_dili", "tr")
        self.kuyruk = queue.Queue()
        self.kok = tk.Tk()
        self.kok.title(f"Ekran Çevirmen v{SURUM} - {GELISTIRICI}")
        self.kaplama = Kaplama(self.kok, self.ayarlar)
        self.haric = haric = {h for h in (self.kaplama.hwnd,
                             ctypes.windll.kernel32.GetConsoleWindow() if WINDOWS else None) if h}
        self.tarayici = Tarayici(self.ayarlar, self.kuyruk, haric)
        self.panel = KontrolPaneli(self)
        if self.panel.hwnd:
            haric.add(self.panel.hwnd)
        self._durum_zamani = None
        self._kisayollari_kur()

    def _kisayollari_kur(self):
        try:
            import keyboard
        except ImportError:
            self.kuyruk.put(("hata", t("keyboard_yok")))
            return
        k = lambda komut: (lambda: self.kuyruk.put(("komut", komut)))
        try:
            keyboard.add_hotkey(self.ayarlar.get("dil_tusu", "f11"), k("dil"))
            keyboard.add_hotkey("f8", k("mod"))
            keyboard.add_hotkey("f6", k("gorunum"))
            keyboard.add_hotkey("f7", k("gizle"))
            keyboard.add_hotkey("f9", k("duraklat"))
            keyboard.add_hotkey("f10", k("cik"))
        except Exception as e:
            self.kuyruk.put(("hata", t("kisayol_kurulamadi", e=e)))

    def _durum(self, metin, kalici=False, tur=None):
        print(metin)
        if tur is None:
            tur = "bilgi"
        self.panel.durum(metin, tur)
        self.kaplama.durum_goster(metin)
        if self._durum_zamani:
            self.kok.after_cancel(self._durum_zamani)
            self._durum_zamani = None
        if not kalici:
            self._durum_zamani = self.kok.after(2500, lambda: self.kaplama.durum_goster(""))

    def _kuyrugu_isle(self):
        try:
            while True:
                tur, veri = self.kuyruk.get_nowait()
                if tur == "bloklar":
                    self.kaplama.ciz(veri)
                    if veri and veri[1]:
                        self.panel.son_ceviri("\n".join(b[4] for b in veri[1]))
                elif tur == "durum":
                    self._durum(veri, tur="uyari" if veri == t("ocr_yukleniyor") else "bilgi")
                elif tur == "uyari":
                    self._durum(veri, tur="uyari")
                elif tur == "hata":
                    self._durum(t("hata_on_ek") + veri, kalici=True, tur="hata")
                elif tur == "komut":
                    self._komut(veri)
        except queue.Empty:
            pass
        self.kok.after(30, self._kuyrugu_isle)

    # ---- ayar değiştiriciler (hem panel hem kısayollar kullanır) ----
    def _dil_ayarla(self, kod):
        self.ayarlar["hedef_dil"] = kod
        ayarlari_kaydet(self.ayarlar)
        self.kaplama.ciz(None)
        self._durum(t("ceviri_dili", ad=dil_adi(kod)))
        self.panel.yenile()

    def _mod_ayarla(self, mod):
        self.ayarlar["okuma_modu"] = mod
        ayarlari_kaydet(self.ayarlar)
        self.tarayici.sifirla()
        self.kaplama.ciz(None)
        self._durum(t("mod_altyazi") if mod == "altyazi" else t("mod_hepsi"))
        self.panel.yenile()

    def _gorunum_ayarla(self, gorunum):
        self.ayarlar["gorunum"] = gorunum
        ayarlari_kaydet(self.ayarlar)
        self.kaplama.ciz(self.kaplama.son_veri)
        self._durum(t("gorunum_alt") if gorunum == "altyazi" else t("gorunum_ust"))
        self.panel.yenile()

    def _arayuz_dili_ayarla(self, kod):
        """Paneli seçilen dilde yeniden kurar; konumu ve son çeviriyi korur."""
        if kod == ARAYUZ["dil"]:
            return
        ARAYUZ["dil"] = kod
        self.ayarlar["arayuz_dili"] = kod
        ayarlari_kaydet(self.ayarlar)
        eski = self.panel
        konum = (eski.p.winfo_x(), eski.p.winfo_y())
        son = eski.son.cget("text")
        if eski.hwnd:
            self.haric.discard(eski.hwnd)
        eski.p.destroy()
        self.panel = KontrolPaneli(self, konum)
        if self.panel.hwnd:
            self.haric.add(self.panel.hwnd)
        self.panel.son_ceviri(son if son != "—" else "")
        self.panel.yenile()
        self._durum(t("arayuz_degisti"))

    def _saydamlik_ayarla(self, deger):
        self.ayarlar["saydamlik"] = deger
        self.kok.attributes("-alpha", deger)

    def _komut(self, komut):
        if komut == "dil":
            liste = self.ayarlar.get("dil_listesi") or ["tr"]
            simdiki = self.ayarlar["hedef_dil"]
            sira = (liste.index(simdiki) + 1) % len(liste) if simdiki in liste else 0
            self._dil_ayarla(liste[sira])
        elif komut == "mod":
            self._mod_ayarla("hepsi" if self.ayarlar["okuma_modu"] == "altyazi" else "altyazi")
        elif komut == "gorunum":
            self._gorunum_ayarla("altyazi" if self.ayarlar["gorunum"] == "yerinde" else "yerinde")
        elif komut == "gizle":
            self.kaplama.gizle_goster()
            self.panel.yenile()
        elif komut == "duraklat":
            if self.tarayici.calisiyor.is_set():
                self.tarayici.calisiyor.clear()
                self.kaplama.ciz(None)
                self._durum(t("duraklatildi"), kalici=True, tur="uyari")
            else:
                self.tarayici.sifirla()
                self.tarayici.calisiyor.set()
                self._durum(t("calisiyor"))
            self.panel.yenile()
        elif komut == "cik":
            self.tarayici.dur.set()
            ayarlari_kaydet(self.ayarlar)
            self.kok.destroy()

    def calistir(self):
        print("=" * 64)
        print(f"  Ekran Çevirmen v{SURUM}")
        print(f"  Geliştirici: {GELISTIRICI}")
        print(f"  GitHub  : {GITHUB}")
        print(f"  LinkedIn: {LINKEDIN}")
        print("=" * 64)
        print(__doc__)
        self.kaplama.durum_goster(IMZA)
        self.tarayici.start()
        self.kok.after(30, self._kuyrugu_isle)
        self.kok.mainloop()


def kendini_test_et(cikti_yolu):
    """Derleme sonrası denetim: paketlenmiş .exe'de yazı tanıma modeli ve kütüphaneler var mı?"""
    satirlar = []
    try:
        import numpy as np
        import mss  # noqa: F401
        import requests  # noqa: F401
        from PIL import Image, ImageDraw
        okuyucu = Okuyucu(0.5)
        resim = Image.new("RGB", (640, 120), (0, 0, 0))
        ImageDraw.Draw(resim).text((20, 40), "HELLO WORLD TEST", fill=(255, 255, 255))
        okuyucu.bloklar(np.array(resim.resize((1280, 240))))
        satirlar.append("OCR modeli: OK")
        satirlar.append("Surum: " + SURUM)
        satirlar.append("SONUC: BASARILI")
        kod = 0
    except Exception:
        import traceback
        satirlar.append(traceback.format_exc())
        satirlar.append("SONUC: HATA")
        kod = 1
    with open(cikti_yolu, "w", encoding="utf-8") as f:
        f.write("\n".join(satirlar))
    return kod


def _yakalanmamis_hata(tur, deger, iz):
    import traceback
    hata_kaydet("Beklenmeyen hata:\n" + "".join(traceback.format_exception(tur, deger, iz)))


if __name__ == "__main__":
    if "--kendini-test-et" in sys.argv:
        sys.exit(kendini_test_et(sys.argv[-1]))
    sys.excepthook = _yakalanmamis_hata
    Uygulama().calistir()
