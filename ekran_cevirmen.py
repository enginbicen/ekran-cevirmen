# -*- coding: utf-8 -*-
# ==========================================================================
#  Ekran Çevirmen
#  Geliştirici : Engin BİÇEN
#  GitHub      : https://github.com/enginbicen
#  Üçüncü taraf lisansları ve teşekkürler: LISANSLAR.txt
# ==========================================================================
"""
Ekran Çevirmen v6 - Ekrandaki yabancı yazıları otomatik ve anlık olarak Türkçeye çevirir.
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
import json
import os
import queue
import re
import sys
import threading
import time
import tkinter as tk

SURUM = "6.0"
GELISTIRICI = "Engin BİÇEN"
GITHUB = "https://github.com/enginbicen"
IMZA = f"Ekran Çevirmen v{SURUM}  ·  {GELISTIRICI}  ·  github.com/enginbicen"

AYAR_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ayarlar.json")

VARSAYILAN_AYARLAR = {
    "hedef_dil": "tr",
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

DIL_ADLARI = {
    "tr": "Türkçe", "en": "İngilizce", "de": "Almanca", "fr": "Fransızca",
    "es": "İspanyolca", "it": "İtalyanca", "pt": "Portekizce", "ru": "Rusça",
    "az": "Azerice", "nl": "Felemenkçe", "pl": "Lehçe", "uk": "Ukraynaca",
    "ja": "Japonca", "ko": "Korece", "zh-CN": "Çince", "ar": "Arapça",
}

ANAHTAR_RENK = "#010203"          # kaplama penceresinde saydam olan renk


# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------
def ayarlari_yukle():
    ayarlar = dict(VARSAYILAN_AYARLAR)
    if os.path.exists(AYAR_DOSYASI):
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


class Cevirmen:
    """Google Translate (translate.googleapis.com) ile toplu, hız sınırlı, önbellekli çeviri."""

    URL = "https://translate.googleapis.com/translate_a/single"
    MIN_ARALIK = 0.7          # iki istek arasında en az bu kadar saniye

    def __init__(self, kaynak, hedef):
        import requests
        self.oturum = requests.Session()
        self.oturum.headers["User-Agent"] = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
        self.kaynak = kaynak or "auto"
        self.hedef = hedef
        self.onbellek = {}
        self.son_istek = 0.0
        self.bekle_bitis = 0.0
        self.ceza = 10

    # ---- tek bir HTTP isteği ----
    def _istek(self, metin):
        simdi = time.time()
        if simdi < self.bekle_bitis:
            raise CeviriHatasi(
                f"Çeviri servisi meşgul, {int(self.bekle_bitis - simdi)} sn sonra tekrar denenecek")
        bekle = self.son_istek + self.MIN_ARALIK - simdi
        if bekle > 0:
            time.sleep(bekle)
        self.son_istek = time.time()
        try:
            r = self.oturum.get(self.URL, timeout=8, params={
                "client": "gtx", "sl": self.kaynak, "tl": self.hedef, "dt": "t",
                "q": metin[:1800]})
        except Exception as e:
            raise CeviriHatasi(f"İnternet bağlantı hatası: {type(e).__name__}")
        if r.status_code == 429 or r.status_code >= 500:
            self.bekle_bitis = time.time() + self.ceza
            self.ceza = min(self.ceza * 2, 120)
            raise CeviriHatasi(f"Çeviri sunucusu hata verdi ({r.status_code}), {self.ceza // 2} sn bekleniyor")
        if r.status_code != 200:
            raise CeviriHatasi(f"Çeviri sunucusu beklenmeyen yanıt: {r.status_code}")
        self.ceza = 10
        try:
            veri = r.json()
            return "".join(p[0] for p in veri[0] if p and p[0])
        except Exception:
            raise CeviriHatasi("Çeviri yanıtı okunamadı")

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
            # Hepsini tek istekte gönder: her blok bir satır
            parcalar = [s.strip() for s in self._istek("\n".join(eksik)).split("\n")]
            if len(parcalar) == len(eksik):
                for m, c in zip(eksik, parcalar):
                    sonuc[m] = self.onbellek[m] = c
            else:  # satırlar karıştıysa en önemli birkaçını tek tek çevir
                for m in sorted(eksik, key=len, reverse=True)[:4]:
                    sonuc[m] = self.onbellek[m] = self._istek(m).strip()
        if len(self.onbellek) > 3000:
            self.onbellek.clear()
        return [sonuc.get(m) or "" for m in metinler]

    def baglanti_testi(self):
        return self._istek("Hello, how are you?")


def hata_kaydet(metin):
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hata_kaydi.txt"),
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
        self.cikti.put(("durum", "OCR modeli yükleniyor..."))
        try:
            okuyucu = Okuyucu(self.ayarlar["min_guven"])
            cevirmen = Cevirmen(self.ayarlar["kaynak_dil"], self.ayarlar["hedef_dil"])
        except Exception as e:
            self.cikti.put(("hata", f"Başlatılamadı: {e}"))
            return
        try:
            ornek = cevirmen.baglanti_testi()
            self.cikti.put(("durum", f"Hazır - çeviri bağlantısı çalışıyor ({ornek})"))
        except CeviriHatasi as e:
            hata_kaydet("Bağlantı testi: " + str(e))
            self.cikti.put(("durum", f"Çeviri bağlantısı kurulamadı: {e}"))

        with mss.mss() as ekran:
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
                        self.cikti.put(("durum", str(e)))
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
                    self.cikti.put(("durum", f"Hata: {e} (ayrıntı: hata_kaydi.txt)"))
                    time.sleep(1.5)


# --------------------------------------------------------------------------
# Kaplama: tüm ekranı örten, saydam, tıklamaları geçiren pencere
# --------------------------------------------------------------------------
class Kaplama:
    def __init__(self, kok, ayarlar):
        self.kok = kok
        self.ayarlar = ayarlar
        import mss
        with mss.mss() as e:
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
        on_ek = "" if metin.startswith("Ekran Çevirmen") else "Ekran Çevirmen: "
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

    def __init__(self, uyg):
        self.uyg = uyg
        a = uyg.ayarlar
        self.p = p = tk.Toplevel(uyg.kok)
        p.title(f"Ekran Çevirmen v{SURUM}")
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
        self.durum_yazi = tk.Label(durum, text="Başlatılıyor...", bg=self.KART, fg=self.YAZI,
                                   font=(F, 10), anchor="w", wraplength=290, justify="left")
        self.durum_yazi.pack(side="left", padx=(6, 0), fill="x")

        satir = 2

        def baslik(metin):
            nonlocal satir
            tk.Label(dis, text=metin, bg=self.ARKA, fg=self.SOLUK, font=(F, 9, "bold")
                     ).grid(row=satir, column=0, columnspan=2, sticky="w", pady=(6, 2))
            satir += 1

        # --- çeviri dili ---
        baslik("ÇEVİRİ DİLİ")
        self.dil_kodlari = list(DIL_ADLARI)
        self.dil_secim = tk.StringVar(value=DIL_ADLARI.get(a["hedef_dil"], a["hedef_dil"]))
        kutu = ttk.Combobox(dis, textvariable=self.dil_secim, state="readonly", width=30,
                            values=[DIL_ADLARI[k] for k in self.dil_kodlari],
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

        baslik("NE ÇEVRİLSİN?")
        self.mod = tk.StringVar(value=a["okuma_modu"])
        secenekler(self.mod, [("altyazi", "Sadece altyazılar"), ("hepsi", "Bütün yazılar")],
                   lambda: uyg._mod_ayarla(self.mod.get()))

        baslik("ÇEVİRİ NASIL GÖRÜNSÜN?")
        self.gorunum = tk.StringVar(value=a["gorunum"])
        secenekler(self.gorunum, [("yerinde", "Yazının üstünde"), ("altyazi", "Alt bantta")],
                   lambda: uyg._gorunum_ayarla(self.gorunum.get()))

        baslik("SAYDAMLIK")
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
        self.duraklat_dugme = dugme("⏸ Duraklat", lambda: uyg._komut("duraklat"), self.VURGU)
        self.duraklat_dugme.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self.gizle_dugme = dugme("Gizle", lambda: uyg._komut("gizle"), "#3C4048")
        self.gizle_dugme.pack(side="left", expand=True, fill="x", padx=(4, 0))

        # --- son çeviri ---
        baslik("SON ÇEVİRİ")
        self.son = tk.Label(dis, text="—", bg=self.KART, fg=self.YAZI, font=(F, 10),
                            wraplength=300, justify="left", anchor="nw", padx=8, pady=6,
                            height=3)
        self.son.grid(row=satir, column=0, columnspan=2, sticky="ew")
        satir += 1

        # --- kısayollar ---
        baslik("KISAYOL TUŞLARI (oyun içinde de çalışır)")
        tuslar = [
            (a.get("dil_tusu", "f11").upper(), "Çeviri dilini değiştir"),
            ("F8", "Altyazılar / bütün yazılar"),
            ("F6", "Yazının üstünde / alt bant"),
            ("F7", "Çevirileri gizle / göster"),
            ("F9", "Duraklat / devam et"),
            ("F10", "Programı kapat"),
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
        link = tk.Label(dis, text="github.com/enginbicen", bg=self.ARKA, fg="#6EA8FE",
                        font=(F, 9, "underline"), cursor="hand2")
        link.grid(row=satir, column=1, sticky="e")
        link.bind("<Button-1>", lambda e: __import__("webbrowser").open(GITHUB))

        dis.columnconfigure(0, weight=1)
        p.update_idletasks()
        # sağ alt köşeye yerleştir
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
        for kod, isim in DIL_ADLARI.items():
            if isim == ad:
                self.uyg._dil_ayarla(kod)
                break

    def yenile(self):
        a = self.uyg.ayarlar
        self.dil_secim.set(DIL_ADLARI.get(a["hedef_dil"], a["hedef_dil"]))
        self.mod.set(a["okuma_modu"])
        self.gorunum.set(a["gorunum"])
        calisiyor = self.uyg.tarayici.calisiyor.is_set()
        self.duraklat_dugme.configure(text="⏸ Duraklat" if calisiyor else "▶ Devam et",
                                      bg=self.VURGU if calisiyor else "#2E9E5B",
                                      activebackground=self.VURGU if calisiyor else "#2E9E5B")
        self.gizle_dugme.configure(text="Göster" if self.uyg.kaplama.gizli else "Gizle")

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
        self.kuyruk = queue.Queue()
        self.kok = tk.Tk()
        self.kok.title(f"Ekran Çevirmen v{SURUM} - {GELISTIRICI}")
        self.kaplama = Kaplama(self.kok, self.ayarlar)
        haric = {h for h in (self.kaplama.hwnd,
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
            self.kuyruk.put(("hata", "'keyboard' paketi yok: pip install keyboard"))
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
            self.kuyruk.put(("hata", f"Kısayollar kurulamadı (yönetici olarak açın): {e}"))

    def _durum(self, metin, kalici=False, tur=None):
        print(metin)
        if tur is None:
            dusuk = metin.lower()
            tur = ("hata" if ("hata" in dusuk or "kurulamadı" in dusuk) else
                   "uyari" if ("meşgul" in dusuk or "duraklat" in dusuk or "yükleniyor" in dusuk)
                   else "bilgi")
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
                    self._durum(veri)
                elif tur == "hata":
                    self._durum("HATA - " + veri, kalici=True, tur="hata")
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
        self._durum(f"Çeviri dili: {DIL_ADLARI.get(kod, kod)}")
        self.panel.yenile()

    def _mod_ayarla(self, mod):
        self.ayarlar["okuma_modu"] = mod
        ayarlari_kaydet(self.ayarlar)
        self.tarayici.sifirla()
        self.kaplama.ciz(None)
        self._durum("Mod: " + ("sadece altyazılar" if mod == "altyazi" else "ekrandaki bütün yazılar"))
        self.panel.yenile()

    def _gorunum_ayarla(self, gorunum):
        self.ayarlar["gorunum"] = gorunum
        ayarlari_kaydet(self.ayarlar)
        self.kaplama.ciz(self.kaplama.son_veri)
        self._durum("Görünüm: " + ("alt bant" if gorunum == "altyazi" else "yazının üstünde"))
        self.panel.yenile()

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
                self._durum("Duraklatıldı (F9 ile devam)", kalici=True, tur="uyari")
            else:
                self.tarayici.sifirla()
                self.tarayici.calisiyor.set()
                self._durum("Çalışıyor")
            self.panel.yenile()
        elif komut == "cik":
            self.tarayici.dur.set()
            ayarlari_kaydet(self.ayarlar)
            self.kok.destroy()

    def calistir(self):
        print("=" * 64)
        print(f"  Ekran Çevirmen v{SURUM}")
        print(f"  Geliştirici: {GELISTIRICI}  |  {GITHUB}")
        print("=" * 64)
        print(__doc__)
        self.kaplama.durum_goster(IMZA)
        self.tarayici.start()
        self.kok.after(30, self._kuyrugu_isle)
        self.kok.mainloop()


if __name__ == "__main__":
    Uygulama().calistir()
