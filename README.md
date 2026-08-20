# WiFi Ethernet Analyzer

> 🇹🇷 [Türkçe sürüm için tıklayın](README-tr.md)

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
  <strong>LAN scan · ports · active connections</strong>
</p>

<p align="center">
  <a href="#-about-the-project">About</a> ·
  <a href="#-screenshots">Screenshots</a> ·
  <a href="#-features">Features</a> ·
  <a href="#-folder-structure">Structure</a> ·
  <a href="#-built-with">Built With</a> ·
  <a href="#-getting-started">Getting Started</a> ·
  <a href="#-usage">Usage</a>
</p>

---

## 📌 About The Project

Local network discovery, port scanner dialog, and active connection view. Use only on networks you own/are authorized to test.

---

## 🖼 Screenshots

> Preview is compact; **click to open full size**. Demo data only — IPs/MACs are masked.

### Main Window

<p align="center">
  <a href="screenshots/main.png" title="Enlarge">
    <img src="screenshots/main.png" width="640" alt="Main window" />
  </a>
</p>
<p align="center"><sub>🔍 Click to enlarge</sub></p>

### Port Scanner

<p align="center">
  <a href="screenshots/port-scanner.png" title="Enlarge">
    <img src="screenshots/port-scanner.png" width="640" alt="Port scanner" />
  </a>
</p>
<p align="center"><sub>🔍 Click to enlarge</sub></p>

### Active Connections

<p align="center">
  <a href="screenshots/connections.png" title="Enlarge">
    <img src="screenshots/connections.png" width="640" alt="Active connections" />
  </a>
</p>
<p align="center"><sub>🔍 Click to enlarge</sub></p>

---

- 📡 LAN scan
- 🔌 Port scan
- 📊 Active connections

- 📸 **Automatic `screenshots/` media folder** — On launch (or first save), the app creates a `screenshots/` directory in the working folder. Screenshots, captures, and exports are stored there in an organized way. No manual folder setup required.

---

## 🗂 Folder Structure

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

> `screenshots/` — media output (screenshots, captures, exports). README images are referenced from here.

---

## 🛠 Built With

- [Python](https://www.python.org/)
- [PyQt5](https://riverbankcomputing.com/software/pyqt/)

---

## 🚀 Getting Started

### Prerequisites

| Tool | Notes |
| --- | --- |
| Python ≥ 3.10 | |
| pip | from `requirements.txt` |

### Installation

```bash
git clone https://github.com/nightsamuraisec/wifi-ethernet-analyzer.git
cd wifi-ethernet-analyzer
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Environment Variables

Copy `.env.example` to `.env` when needed:

```env
# .env.example
SCREENSHOTS_DIR=screenshots
APP_DEBUG=false
```

---

## 📖 Usage

```bash
python main.py
```
Use the UI actions. Media-producing actions write into `screenshots/`.

### Saving into `screenshots/`

1. Start the app — `screenshots/` is created automatically if missing.
2. Trigger a capture / export / QR save action.
3. Check the files:

```bash
dir screenshots          # Windows
ls screenshots           # Linux / macOS
```

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE).

Issues and contributions are welcome via GitHub.

---

<p align="center"><sub>WiFi Ethernet Analyzer · · by <a href="https://github.com/nightsamuraisec">nightsamuraisec</a> · MIT
