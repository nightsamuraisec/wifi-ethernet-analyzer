# WiFi Ethernet Analyzer

> 🇬🇧 [Click here for English version](README.md)

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue?style=for-the-badge" alt="Version" />
  <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="License" />
  <img src="https://img.shields.io/badge/author-nightsamuraisec-111827?style=for-the-badge" alt="Author" />
  <img src="https://img.shields.io/badge/status-ready-success?style=for-the-badge" alt="Status" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="python" />
  <img src="https://img.shields.io/badge/PyQt5-GUI-41CD52?style=flat-square&logo=qt&logoColor=white" alt="pyqt5" />
  <img src="https://img.shields.io/badge/Windows-10%2F11-0078D6?style=flat-square&logo=windows&logoColor=white" alt="windows" />
</p>

<p align="center">
  <strong>LAN tarama · port · aktif bağlantılar</strong>
</p>

<p align="center">
  <a href="#-proje-hakkında-about-the-project">Hakkında</a> ·
  <a href="#-ekran-görüntüleri-screenshots">Ekran Görüntüleri</a> ·
  <a href="#-özellikler-features">Özellikler</a> ·
  <a href="#-dosya-ağacı-folder-structure">Dosya Ağacı</a> ·
  <a href="#-kullanılan-teknolojiler-built-with">Teknolojiler</a> ·
  <a href="#-başlarken-getting-started">Başlarken</a> ·
  <a href="#-kullanım-usage">Kullanım</a>
</p>

---

## 📌 Proje Hakkında (About The Project)

Yerel ağ keşfi, port tarayıcı ve aktif bağlantı görünümü. Yalnızca sahip olduğun / yetkili olduğun ağlarda kullan.

---

## 🖼 Ekran Görüntüleri (Screenshots)

> Önizleme küçük; **tıklayınca tam boy açılır**. Görsellerde demo/sansürlü veri kullanılır (gerçek IP/MAC yok).

### Ana Pencere

<p align="center">
  <a href="screenshots/main.png" title="Büyüt">
    <img src="screenshots/main.png" width="640" alt="Ana pencere" />
  </a>
</p>
<p align="center"><sub>🔍 Tıkla büyüt</sub></p>

### Port Tarayıcı

<p align="center">
  <a href="screenshots/port-scanner.png" title="Büyüt">
    <img src="screenshots/port-scanner.png" width="640" alt="Port tarayıcı" />
  </a>
</p>
<p align="center"><sub>🔍 Tıkla büyüt</sub></p>

### Aktif Bağlantılar

<p align="center">
  <a href="screenshots/connections.png" title="Büyüt">
    <img src="screenshots/connections.png" width="640" alt="Aktif bağlantılar" />
  </a>
</p>
<p align="center"><sub>🔍 Tıkla büyüt</sub></p>

---

## ✨ Özellikler (Features)

- 📡 LAN tarama
- 🔌 Port tara
- 📊 Aktif bağlantılar

- 📸 **Otomatik `screenshots/` medya klasörü** — Uygulama açılışında (veya ilk kayıtta) çalışma dizininde `screenshots/` klasörünü otomatik oluşturur. Ekran görüntüleri, yakalamalar ve dışa aktarımlar buraya düzenli kaydedilir. Manuel klasör oluşturmana gerek yoktur.

---

## 🗂 Dosya Ağacı (Folder Structure)

```text
wifi-ethernet-analyzer/
├── main.py
├── requirements.txt
├── tools/
│   └── capture-screenshots.py
├── screenshots/
│   ├── main.png
│   ├── port-scanner.png
│   └── connections.png
├── .env.example
├── LICENSE
├── README.md
└── README-tr.md
```

> `screenshots/` — medya çıktıları (ekran görüntüsü, kayıt, export). README görselleri buradan referanslanır.

---

## 🛠 Kullanılan Teknolojiler (Built With)

- [Python](https://www.python.org/)
- [PyQt5](https://riverbankcomputing.com/software/pyqt/)

---

## 🚀 Başlarken (Getting Started)

### Ön şartlar (Prerequisites)

| Araç | Not |
| --- | --- |
| Python ≥ 3.10 | |
| pip | `requirements.txt` |

### Kurulum (Installation)

```bash
git clone https://github.com/nightsamuraisec/wifi-ethernet-analyzer.git
cd wifi-ethernet-analyzer
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Çevre Değişkenleri (Environment Variables)

Gerektiğinde `.env.example` dosyasını `.env` olarak kopyala:

```env
# .env.example
SCREENSHOTS_DIR=screenshots
APP_DEBUG=false
```

---

## 📖 Kullanım (Usage)

```bash
python main.py
```
Arayüzden işlemi yap. Medya üreten aksiyonlar `screenshots/` altına yazar.

### `screenshots/` klasörüne kayıt

1. Uygulamayı başlat — `screenshots/` yoksa otomatik oluşur.
2. Yakala / dışa aktar / QR kaydet gibi bir işlemi tetikle.
3. Dosyaları kontrol et:

```bash
dir screenshots          # Windows
ls screenshots           # Linux / macOS
```

---

## 📄 Lisans (License)

Bu proje **MIT License** ile lisanslanmıştır. Ayrıntılar: [`LICENSE`](LICENSE).

Katkı ve sorun bildirimleri GitHub Issues üzerinden yapılabilir. Geliştirici: **nightsamuraisec**.

---

<p align="center"><sub>WiFi Ethernet Analyzer · · by <a href="https://github.com/nightsamuraisec">nightsamuraisec</a> · MIT
