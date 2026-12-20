<div align="center">

**🌍 Language:** [🇹🇷 Türkçe](README.md) · 🇬🇧 **English**

<img src="assets/banner.en.png" alt="Ekran Çevirmen - translates foreign subtitles in games, movies and videos in real time" width="100%">

# Ekran Çevirmen · Screen Translator

### Play games that were never translated into your language. Watch videos that have no subtitles you can read.

**A free, open-source Windows tool that reads foreign-language subtitles in games, movies and videos straight from your screen and translates them instantly.**

[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6?logo=windows&logoColor=white)](#installation)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/version-6.4-blueviolet)](#)
[![Interface](https://img.shields.io/badge/interface-English%20%7C%20T%C3%BCrk%C3%A7e-E30A17)](#control-panel)

### [⬇️ Download EkranCevirmen.exe](https://github.com/enginbicen/ekran-cevirmen/releases/latest/download/EkranCevirmen.exe)

[What can it do?](#what-can-it-do) · [Installation](#installation) · [Usage](#usage) · [FAQ](#faq)

</div>

---

## Who is it for?

Is your favourite game missing your language? Is the movie, series or YouTube video you are watching only subtitled in a language you don't speak? Tired of waiting months for a fan translation patch?

**That is exactly why Ekran Çevirmen exists.** The moment a foreign-language subtitle appears on screen, it reads it, translates it, and draws the translation right on top of the original, just like a real movie subtitle. It never touches the game or video files and installs no patches. It works with almost anything that shows its subtitles on screen.

- 🎮 **Gamers:** follow the story, dialogue and quests in games with no translation for your language
- 🎬 **Movie and series fans:** films, series and documentaries without subtitles in your language
- 📺 **YouTube and stream viewers:** subtitled foreign videos, gameplay videos and VODs
- 🌍 **Language learners:** keep the interface in your language and practise by translating into another one
- 🕹️ **Retro and emulator players:** understand menus and dialogue in old Chinese or English titles

## What can it do?

### 🎯 Finds subtitles by itself, nothing to select
Ekran Çevirmen watches the window in front (a game, a video player or a browser) and keeps an eye on the subtitle band at the bottom of the screen. When a new line appears, it reads and translates it. No regions to select, no setup, no keys to press: start the program, start your game, done.

### 🎬 Real movie-subtitle look
The translation appears in an opaque black box with large, centred white text. The box **sits exactly on top of the original subtitle and covers it**, so two subtitles never overlap on screen. The text size adapts automatically to the size of the game's own subtitles.

### 🧠 Smart reading
- **Joins subtitles split over two lines** into one sentence, so the translation makes sense.
- **Skips HUD text** such as money, ammo counters and scores.
- Does not re-translate text that is already in the target language.
- Text recognition (OCR) runs with AI **entirely on your PC, offline**. It even reads outlined and shadowed game fonts.

### 📋 Two modes
| Mode | What it translates | When to use it |
|------|--------------------|----------------|
| **Subtitles only** (default) | Spoken dialogue subtitles at the bottom of the screen | Playing games, watching movies and videos |
| **All text** | Menus, quest text, settings, everything on screen | Understanding a game's menus and interface |

Translations can be shown **over the original text** or together in a **bar at the bottom** of the screen.

### 🌍 Translates into 16 languages
Turkish, English, German, French, Spanish, Italian, Portuguese, Russian, Azerbaijani, Dutch, Polish, Ukrainian, Japanese, Korean, Chinese and Arabic. On first launch it picks your Windows language automatically. Press **F11** in-game to switch languages instantly.

### 🎛️ Control panel
A small window in the corner of the screen lets you manage everything:
- Translation language, mode and display style
- Opacity
- Pause / resume, hide / show translations
- **Last translation** box: re-read a line you missed
- A list of all hotkeys
- **Interface language:** English or Türkçe

### 🔁 7 translation services, no interruptions
It never depends on a single service. If one says "too many requests" or fails, the program instantly moves to the next:
**Google**, **Microsoft Translator**, **Google (second endpoint)**, open-source **Lingva Translate**, **MyMemory**, plus optionally **DeepL** (with your own free API key, best quality) and open-source **LibreTranslate** (your own server).

### 🛡️ Doesn't get in your way
- The translation overlay is **click-through**, so you keep full control of your game.
- Translations and the panel are **hidden from screenshots and stream capture** (Windows 10 2004 and later).
- It does not touch game files and is not a cheat or a mod. It only reads the screen.
- When the screen doesn't change, it doesn't re-read it, so the CPU isn't wasted.

### ⌨️ Hotkeys that work in-game
| Key | Action |
|-----|--------|
| **F11** | Change translation language |
| **F8**  | Subtitles only ↔ all text |
| **F6**  | Over the text ↔ bottom bar |
| **F7**  | Hide / show translations |
| **F9**  | Pause / resume |
| **F10** | Quit |

## How does it work?

```mermaid
flowchart LR
    A["🖥️ Game / Movie / Video"] --> B["📸 The subtitle band is captured"]
    B --> C["🔍 AI text recognition<br/>(offline, on your PC)"]
    C --> D["🌍 Translation"]
    D --> E["🎬 Translated subtitle<br/>over the original"]
```

## Why Ekran Çevirmen?

| | Fan translation patch | Phone camera translation | **Ekran Çevirmen** |
|---|:---:|:---:|:---:|
| Works in every game and video | ❌ Only where a patch exists | ✅ | ✅ |
| Usable right away | ❌ You wait for the patch | ✅ | ✅ |
| On screen while you play | ✅ | ❌ You have to hold your phone | ✅ |
| Leaves game files untouched | ❌ | ✅ | ✅ |
| Safe for online modes | ❌ Often causes problems | ✅ | ✅ |
| Free | Usually | Usually | ✅ |
| Translation quality | ⭐ Best (human translation) | Machine translation | Machine translation |

> If a game has a good fan translation for your language, use it: human translation is always better. Ekran Çevirmen is there for **everything that doesn't have one**.

## Installation

**No Python needed.**

1. Download **[EkranCevirmen.exe](https://github.com/enginbicen/ekran-cevirmen/releases/latest/download/EkranCevirmen.exe)** and put it in any folder.
2. Double-click it. If it asks for administrator rights, click **Yes** (needed for the hotkeys to work in games).
3. Start your game or video. Subtitles are translated automatically.

> ⚠️ **If "Windows protected your PC" appears:** click **More info** → **Run anyway**. Windows shows this because the program is open source and not digitally signed. The full source code is in this repository.

The first launch can take a few seconds while the text recognition model loads. Settings (`ayarlar.json`) and the error log are saved next to the `.exe`.

<details>
<summary>For developers: run from source with Python</summary>

1. Install [Python 3.10+](https://www.python.org/downloads/) (tick "Add python.exe to PATH").
2. **Code** → **Download ZIP**, then extract.
3. Double-click `baslat.bat`. It installs the packages on first launch.

On every update, [GitHub Actions](.github/workflows/windows-exe.yml) builds the `.exe`, self-tests it and publishes it to [Releases](https://github.com/enginbicen/ekran-cevirmen/releases).
</details>

## Usage

1. Start the program with `baslat.bat`. The control panel appears in the bottom right, and the top left shows that the translation service is connected.
2. Start your game or video. **Make sure the game's own subtitles are turned on.**
3. Run the game in **Borderless window** (Borderless / Windowed Fullscreen) mode.
4. As subtitles appear, their translation shows up on top of them automatically.

## FAQ

<details>
<summary><b>Which games and programs does it work with?</b></summary>

Almost any game, video player (VLC, MPC, Windows Media Player) or browser (YouTube, Twitch and similar) whose subtitles appear as text on screen. It also works with emulators.
</details>

<details>
<summary><b>Does it work with Netflix, Disney+ or Prime Video?</b></summary>

Usually not. These services show protected content as black in screenshots, so the program can't read the subtitles. It works fine with YouTube and video files on your computer.
</details>

<details>
<summary><b>How fast is the translation?</b></summary>

The translation usually appears about 1 second after the subtitle. It depends on your PC's speed and your internet connection.
</details>

<details>
<summary><b>Can I get banned? Is it a cheat?</b></summary>

The program never touches the game's memory or files. It only reads screenshots and draws a window on top, the same technique screen recorders and streaming tools use. Still, check the rules of competitive online games yourself.
</details>

<details>
<summary><b>Does it work on consoles (Xbox, PlayStation)?</b></summary>

No, it only runs on Windows PCs.
</details>

<details>
<summary><b>Subtitles appear higher on the screen and aren't detected.</b></summary>

Lower the second number of `altyazi_bandi` in `ayarlar.json` (e.g. `0.50` instead of `0.60`), or switch to **All text** mode in the control panel.
</details>

<details>
<summary><b>Can it read Japanese, Korean or Russian games?</b></summary>

The current text recognition model reads Latin-script languages (English, Spanish, French, German, etc.) and Chinese. Japanese, Korean and Cyrillic support is planned. Translating *into* those languages already works.
</details>

<details>
<summary><b>No translation appears and it says "server error".</b></summary>

Check your internet connection. Free services may answer "too many requests" (429) when busy; the program then switches to the next service automatically. If all are busy at once, it waits briefly and retries. For a rock-solid setup, add a free DeepL key to `ayarlar.json`. If the problem persists, share the `hata_kaydi.txt` file from the program folder in [Issues](../../issues).
</details>

## Settings

Most settings are changed from the control panel. Advanced settings live in `ayarlar.json` (created after the first exit):

| Setting | Description |
|---------|-------------|
| `dil_listesi` | Languages F11 cycles through, e.g. `["en", "tr"]` |
| `dil_tusu` | Language hotkey (default `f11`; use `ctrl+f11` if it clashes with your browser's full screen) |
| `altyazi_bandi` | Region where subtitles are searched: `[left, top, right, bottom]`, as 0–1 ratios |
| `kaynak` | `pencere` (active window) or `ekran` (whole main screen) |
| `tarama_araligi_sn` | How often the screen is read, in seconds |
| `min_guven` | Text recognition confidence threshold (0–1) |
| `ceviri_servisleri` | Order in which services are tried, e.g. `["deepl", "microsoft", "google"]` |
| `deepl_anahtar` | Optional [DeepL API](https://www.deepl.com/pro-api) key (free plan: 500,000 characters/month). Used first when set |
| `mymemory_eposta` | Optional: raises MyMemory's free daily quota |
| `libretranslate_url` / `libretranslate_anahtar` | Optional: your own or a known [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate) server |

## Known limitations

- Runs on Windows only (Windows 10 2004+ or Windows 11 recommended).
- Translation needs an internet connection. Machine translation can get names or idioms wrong.
- It can't help when subtitles are turned off or dialogue is voice-only, because there is no text to read.
- In exclusive fullscreen mode, translations may end up behind the game.
- The interface is available in English and Turkish.

## Roadmap

- [x] One-click `.exe` build (no Python needed)
- [x] [Android version](https://github.com/enginbicen/ekran-cevirmen-android)
- [ ] Japanese, Korean and Russian text recognition
- [ ] Offline translation option
- [ ] Ready-made subtitle regions per game
- [ ] Transcribing and translating spoken dialogue
- [ ] More interface languages

Have an idea? Open an [Issue](../../issues).

## 🌐 Help translate

Want Ekran Çevirmen in your language? Translating the interface and this page is a great first contribution. Open an [Issue](../../issues) saying which language you'd like to take on. All the interface texts live in one place in `ekran_cevirmen.py` (the `METINLER` table), so adding a language means copying the `"en"` block and translating it.

## Support the project

If the program helps you, press the **⭐ Star** button at the top right of this page. It helps more people find it. And share it with your gaming and movie-loving friends! 🙌

## Special thanks

This program is made possible by these open-source projects:

- [RapidOCR](https://github.com/RapidAI/RapidOCR) and [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR): text recognition and models
- [ONNX Runtime](https://github.com/microsoft/onnxruntime): running the AI models
- [OpenCV](https://github.com/opencv/opencv-python): image processing
- [python-mss](https://github.com/BoboTiG/python-mss): fast screen capture
- [Pillow](https://python-pillow.org), [NumPy](https://numpy.org), [Shapely](https://github.com/shapely/shapely), [pyclipper](https://github.com/fonttools/pyclipper), [PyYAML](https://pyyaml.org), [six](https://github.com/benjaminp/six)
- [requests](https://github.com/psf/requests): internet connection
- [keyboard](https://github.com/boppreh/keyboard): hotkeys that work in-game
- [Python](https://www.python.org) and Tkinter
- Translation services: Google Translate, Microsoft Translator, [Lingva Translate](https://github.com/thedaviddelta/lingva-translate), [MyMemory](https://mymemory.translated.net), [DeepL](https://www.deepl.com), [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate)

See [LISANSLAR.txt](LISANSLAR.txt) for third-party licenses.

## License

Released under the [MIT License](LICENSE).

Copyright © 2026 **Engin BİÇEN** · [GitHub](https://github.com/enginbicen) · [LinkedIn](https://www.linkedin.com/in/enginbicen/)

## Developer

**Engin BİÇEN**

- GitHub: [github.com/enginbicen](https://github.com/enginbicen)
- LinkedIn: [linkedin.com/in/enginbicen](https://www.linkedin.com/in/enginbicen/)

<sub>Keywords: game translator, real-time screen translator, subtitle translator, live OCR translation, translate game text, translate untranslated games, fan translation alternative, movie subtitle translation, YouTube subtitle translation, translation overlay, screen OCR translator, Windows</sub>
