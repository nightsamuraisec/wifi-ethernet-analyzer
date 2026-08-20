import sys
import socket
import subprocess
import platform
import re
import json
import os
import time
import threading
import ipaddress
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QProgressBar, QFrame, 
                             QAbstractItemView, QInputDialog, QMessageBox, QFileDialog, QDialog)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QColor, QFont

# --- SCREENSHOTS DIR AUTO ---
import os as _os_ss
_SCREENSHOTS_DIR = _os_ss.path.join(_os_ss.path.dirname(_os_ss.path.abspath(__file__)), "screenshots")
_os_ss.makedirs(_SCREENSHOTS_DIR, exist_ok=True)


# --- GLOBAL KARANLIK TEMA CSS (TÜM PENCERELER İÇİN) ---
DARK_THEME_CSS = """
    QMainWindow, QDialog, QMessageBox { background-color: #1a1a2e; }
    
    /* BEYAZ EKRAN SORUNUNUN KESİN ÇÖZÜMÜ */
    QDialog > QWidget { background-color: #1a1a2e; }
    
    QLabel { color: #a4b0be; font-family: 'Segoe UI', Arial; }
    
    QFrame#HeaderFrame { background-color: #16213e; }
    QFrame#StatusFrame { background-color: #16213e; }
    QFrame#InfoCard { background-color: #1f2b47; border: 1px solid #2f3b52; border-radius: 2px; }
    
    QPushButton { font-family: 'Segoe UI'; border-radius: 2px; padding: 6px 12px; font-size: 13px; border: 1px solid #2f3b52; background-color: #1f2b47; color: #a4b0be; }
    QPushButton:hover { background-color: #16213e; }
    
    QPushButton#BtnScan { background-color: #e94560; color: white; border: none; }
    QPushButton#BtnScan:hover { background-color: #ff6b81; }
    QPushButton#BtnWatch { background-color: #0f3460; color: white; border: none; }
    QPushButton#BtnActionKnown { color: #2ed573; }
    QPushButton#BtnActionUnmark { color: #ff4757; }
    QPushButton#BtnActionExport { color: #a4b0be; }
    
    QProgressBar { border: 1px solid #d1d5db; background-color: #1a1a2e; text-align: center; color: transparent; border-radius: 0px; padding: 1px; }
    QProgressBar::chunk { background-color: #e94560; }
    
    QTableWidget { background-color: #111827; color: #e5e7eb; border: 1px solid #d1d5db; gridline-color: transparent; outline: none; font-family: 'Segoe UI'; font-size: 13px; }
    QTableWidget::item { padding: 0px 5px; border-bottom: 0px; }
    QTableWidget::item:selected { background-color: rgba(255,255,255,0.1); }
    
    QHeaderView::section { background-color: #1f2937; color: #ffffff; font-weight: bold; padding: 6px 5px; border: none; border-bottom: 1px solid #d1d5db; border-right: 1px solid #2f3b52; text-align: left; font-size: 13px; }
"""

# --- 1. MAC ADRESİ ÜRETİCİ VERİTABANI ---
MAC_VENDORS = {
    "00:1E:C2": "Apple", "00:1F:F3": "Apple", "00:21:E9": "Apple", "00:23:12": "Apple",
    "00:25:00": "Apple", "04:0C:CE": "Apple", "04:15:52": "Apple", "10:DD:B1": "Apple", 
    "10:A5:D0": "Samsung", "14:49:E0": "Samsung", "1C:66:AA": "Samsung", "24:4B:81": "Samsung",
    "28:6C:07": "Xiaomi", "0C:1D:AF": "Xiaomi", "58:44:98": "Xiaomi", "64:CC:2E": "Xiaomi",
    "00:24:E4": "Huawei", "00:46:4B": "Huawei", "00:E0:FC": "Huawei", "04:F9:38": "Huawei",
    "00:18:01": "TP-Link", "00:1D:0F": "TP-Link", "00:23:CD": "TP-Link", "90:F6:52": "TP-Link",
    "00:1F:33": "Netgear", "00:1E:2A": "Netgear", "00:22:3F": "Netgear",
    "7C:B0:C2": "Intel", "00:1B:21": "Intel", "4C:34:88": "Intel", "8C:EC:4B": "Intel",
    "00:1D:D8": "Microsoft", "00:15:5D": "Microsoft Hyper-V",
    "20:47:47": "Dell", "00:14:22": "Dell", "3C:D9:2B": "HP", "00:1A:4B": "HP",
    "00:0C:6E": "ASUS", "00:11:D8": "ASUS", "00:1A:11": "Google", "3C:5A:B4": "Google",
    "00:13:A9": "Sony", "00:1C:62": "LG", "B8:27:EB": "Raspberry Pi", "DC:A6:32": "Raspberry Pi",
    "00:FC:8B": "Amazon", "00:17:88": "Philips Hue", "00:50:56": "VMware", "08:00:27": "VirtualBox",
    "00:05:5D": "D-Link", "00:E0:4C": "Realtek", "00:0D:4B": "Roku", "00:0E:58": "Sonos",
    "50:FF:20": "Keenetic", "FA:11:B4": "Keenetic"
}

def get_mac_vendor(mac: str) -> str:
    prefix = mac.upper().replace("-", ":")[:8]
    return MAC_VENDORS.get(prefix, "Bilinmeyen Cihaz")

# --- 2. AĞ TARAMA VE BİLGİ ALMA FONKSİYONLARI ---
def _run_cmd(cmd, timeout=10):
    kwargs = {"capture_output": True, "timeout": timeout}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            result = subprocess.run(cmd, **kwargs)
            for enc in ("utf-8", "cp857", "cp1254", "cp850", "latin-1"):
                try:
                    stdout = result.stdout.decode(enc) if isinstance(result.stdout, bytes) else result.stdout
                    stderr = result.stderr.decode(enc) if isinstance(result.stderr, bytes) else result.stderr
                    result.stdout, result.stderr = stdout, stderr
                    return result
                except (UnicodeDecodeError, AttributeError): continue
            return result
        except Exception: raise
    else:
        kwargs["text"] = True
        return subprocess.run(cmd, **kwargs)

def get_network_info():
    info = {"interface": "Bilinmiyor", "ip": "-", "subnet": "-", "gateway": "-", "active_adapters": []}
    primary_ip = None
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            primary_ip = s.getsockname()[0]
    except Exception: pass

    if sys.platform == "win32":
        try:
            result = _run_cmd(["ipconfig", "/all"], timeout=10)
            adapters = {}
            current_adapter = None
            
            for line in result.stdout.split('\n'):
                line_strip = line.strip()
                if not line_strip: continue
                if not line.startswith(" ") and line_strip.endswith(":"):
                    if "DNS" in line or "özgü" in line.lower():
                        current_adapter = None
                        continue
                    current_adapter = line_strip[:-1]
                    adapters[current_adapter] = {}
                    continue
                    
                if not current_adapter: continue
                line_lower = line.lower()
                
                if 'ipv4' in line_lower or 'ip address' in line_lower or 'ip adresi' in line_lower:
                    match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if match and 'ip' not in adapters[current_adapter]: adapters[current_adapter]['ip'] = match.group(1)
                elif 'subnet' in line_lower or 'alt a' in line_lower or 'maske' in line_lower:
                    match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if match and 'subnet' not in adapters[current_adapter]: adapters[current_adapter]['subnet'] = match.group(1)
                elif 'gateway' in line_lower or ('a' in line_lower and 'ge' in line_lower and 'idi' in line_lower) or 'varsay' in line_lower:
                    match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if match and 'gateway' not in adapters[current_adapter]: adapters[current_adapter]['gateway'] = match.group(1)
                elif 'physical' in line_lower or 'fiziksel' in line_lower:
                    match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}', line)
                    if match and 'mac' not in adapters[current_adapter]: adapters[current_adapter]['mac'] = match.group(0).upper().replace("-", ":")

            active_adapters = []
            for name, data in adapters.items():
                ip = data.get('ip', '')
                if ip and not ip.startswith('127.') and not ip.startswith('169.254.'):
                    if 'VMware' not in name and 'Virtual' not in name and 'WSL' not in name and 'Loopback' not in name:
                        active_adapters.append((name, data))
            
            info["active_adapters"] = active_adapters

            if active_adapters:
                iface_names = []
                ips = []
                gateways = set()
                for name, data in active_adapters:
                    if "Wi-Fi" in name or "Kablosuz" in name or "Wireless" in name:
                        if "Wi-Fi" not in iface_names: iface_names.append("Wi-Fi")
                    elif "Ethernet" in name:
                        if "Ethernet" not in iface_names: iface_names.append("Ethernet")
                    else:
                        if "Ağ" not in iface_names: iface_names.append("Ağ")
                    ips.append(data['ip'])
                    if data.get('gateway'): gateways.add(data['gateway'])

                info['interface'] = " + ".join(iface_names) if iface_names else "Bilinmiyor"
                info['ip'] = " / ".join(ips) if ips else "-"
                info['gateway'] = " / ".join(gateways) if gateways else "-"
        except Exception: pass
    return info

def ping_host(ip: str):
    try:
        if sys.platform == "win32":
            subprocess.run(["ping", "-n", "1", "-w", "100", str(ip)], capture_output=True, timeout=1, creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            subprocess.run(["ping", "-c", "1", "-W", "1", str(ip)], capture_output=True, timeout=1)
    except Exception: pass

def get_arp_table() -> list:
    devices = []
    try:
        if sys.platform == "win32":
            result = _run_cmd(["arp", "-a"], timeout=5)
            for line in result.stdout.split('\n'):
                line = line.strip()
                match = re.match(r'(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}', line)
                if match:
                    parts = line.split()
                    ip, mac = parts[0], parts[1].upper().replace("-", ":")
                    if mac != "FF:FF:FF:FF:FF:FF":
                        devices.append({"ip": ip, "mac": mac})
    except Exception: pass
    return devices

def resolve_hostname(ip: str) -> str:
    try: return socket.gethostbyaddr(ip)[0]
    except Exception: return ""

# --- 3. ANA AĞ TARAMA İŞ PARÇACIĞI ---
class ScannerThread(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(list, float)

    def __init__(self, network_info, known_devices_db):
        super().__init__()
        self.network_info = network_info
        self.known_devices_db = known_devices_db
        self.cancel_event = threading.Event()

    def stop(self):
        self.cancel_event.set()

    def run(self):
        start_time = time.time()
        active_adapters = self.network_info.get("active_adapters", [])
        
        if not active_adapters:
            self.finished.emit([], 0)
            return

        self.progress.emit(10, "Ağ taranıyor...")
        subnets_to_scan = set()
        for name, data in active_adapters:
            ip = data.get("ip")
            if ip: subnets_to_scan.add(".".join(ip.split(".")[:3]))

        hosts_to_ping = [f"{sub}.{i}" for sub in subnets_to_scan for i in range(1, 255)]
        total = len(hosts_to_ping)
        completed = 0
        lock = threading.Lock()

        def ping_and_count(host_ip):
            nonlocal completed
            if self.cancel_event.is_set(): return
            ping_host(host_ip)
            with lock:
                completed += 1
                if completed % 15 == 0:
                    pct = 10 + int((completed / total) * 60)
                    self.progress.emit(pct, f"Ağlar Taranıyor... {completed}/{total}")

        max_workers = min(300, total)
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(ping_and_count, host) for host in hosts_to_ping]
            for f in as_completed(futures):
                if self.cancel_event.is_set(): break

        if self.cancel_event.is_set(): return

        self.progress.emit(75, "ARP tablosu okunuyor...")
        time.sleep(0.2) 
        arp_devices = get_arp_table()
        devices = []
        
        my_ips = [data.get("ip") for name, data in active_adapters]
        gw_ips = [data.get("gateway") for name, data in active_adapters if data.get("gateway")]
        
        for name, data in active_adapters:
            if data.get("ip"):
                devices.append({
                    "ip": data["ip"], "mac": data.get("mac", "-"),
                    "hostname": socket.gethostname(),
                    "vendor": get_mac_vendor(data.get("mac", "-")) if data.get("mac") else "Bu Bilgisayar"
                })

        for gw_ip in gw_ips:
            if gw_ip and not any(d["ip"] == gw_ip for d in devices):
                gw_mac = next((d["mac"] for d in arp_devices if d["ip"] == gw_ip), "Bilinmiyor")
                devices.append({
                    "ip": gw_ip, "mac": gw_mac, 
                    "hostname": resolve_hostname(gw_ip), "vendor": get_mac_vendor(gw_mac)
                })

        self.progress.emit(85, "Cihaz kimlikleri çözümleniyor...")
        existing_ips = {d["ip"] for d in devices}
        other_devices = []
        for dev in arp_devices:
            dev_subnet = ".".join(dev["ip"].split(".")[:3])
            if dev["ip"] not in existing_ips and dev_subnet in subnets_to_scan:
                other_devices.append(dev)

        def resolve(dev):
            if self.cancel_event.is_set(): return
            dev["hostname"] = resolve_hostname(dev["ip"])
            dev["vendor"] = get_mac_vendor(dev["mac"])

        with ThreadPoolExecutor(max_workers=20) as executor:
            executor.map(resolve, other_devices)
            
        devices.extend(other_devices)
        elapsed = round(time.time() - start_time, 1)
        self.progress.emit(100, "Tarama tamamlandı!")
        self.finished.emit(devices, elapsed)


# --- 4. PORT TARAYICI PENCERESİ ---
class PortScannerThread(QThread):
    progress = pyqtSignal(int, str)
    port_found = pyqtSignal(int, str)
    finished = pyqtSignal()

    def __init__(self, target_ip):
        super().__init__()
        self.target_ip = target_ip
        self.ports = {
            21: "FTP (Dosya Transferi)", 22: "SSH (Uzaktan Bağlantı)",
            23: "Telnet (Güvensiz Bağlantı)", 25: "DNS",
            80: "HTTP (Web Servisi)", 110: "POP3 (Mail)",
            135: "RPC", 139: "NetBIOS", 
            443: "HTTPS (Güvenli Web)", 445: "SMB (Fidye Yazılımı Riski)",
            1433: "MSSQL (Veritabanı)", 3306: "MySQL (Veritabanı)",
            3389: "RDP (Uzak Masaüstü)", 8080: "HTTP-Proxy"
        }

    def run(self):
        total = len(self.ports)
        for i, (port, desc) in enumerate(self.ports.items()):
            self.progress.emit(int((i / total) * 100), f"Taranıyor: Port {port}...")
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(0.3)
                    if s.connect_ex((self.target_ip, port)) == 0:
                        self.port_found.emit(port, desc)
            except: pass
        self.progress.emit(100, "Tarama Tamamlandı.")
        self.finished.emit()

class PortScannerDialog(QDialog):
    def __init__(self, target_ip, parent=None):
        super().__init__(parent)
        self.target_ip = target_ip
        self.setWindowTitle(f"Port Tarayıcı: {target_ip}")
        self.resize(500, 400)
        
        # BEYAZ EKRAN SORUNUNU GİDERMEK İÇİN İÇERİĞE ÖZEL WIDGET EKLENDİ
        main_widget = QWidget(self)
        main_widget.setStyleSheet("background-color: #1a1a2e;")
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().addWidget(main_widget)
        
        self.lbl_title = QLabel(f"<b>{target_ip}</b> adresindeki açık portlar aranıyor...")
        self.lbl_title.setStyleSheet("color: #ffffff; font-size: 13px;")
        main_layout.addWidget(self.lbl_title)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Port Numarası", "Servis / Açıklama"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setFocusPolicy(Qt.NoFocus)
        main_layout.addWidget(self.table)

        self.prog_bar = QProgressBar()
        self.prog_bar.setFixedHeight(8)
        main_layout.addWidget(self.prog_bar)

        self.lbl_status = QLabel("Başlatılıyor...")
        self.lbl_status.setStyleSheet("color: #a4b0be; font-size: 11px;")
        main_layout.addWidget(self.lbl_status)

        self.scanner = PortScannerThread(self.target_ip)
        self.scanner.progress.connect(self.update_progress)
        self.scanner.port_found.connect(self.add_port)
        self.scanner.finished.connect(self.scan_done)
        self.scanner.start()

    def update_progress(self, val, txt):
        self.prog_bar.setValue(val)
        self.lbl_status.setText(txt)

    def add_port(self, port, desc):
        row = self.table.rowCount()
        self.table.insertRow(row)
        
        item1 = QTableWidgetItem(f"Port {port}")
        item2 = QTableWidgetItem(desc)
        
        if port in [23, 445, 3389]:
            bg = QColor("#3a1a1a")
            fg = QColor("#ff4757")
        else:
            bg = QColor("#1a3a2a")
            fg = QColor("#2ed573")
            
        for i, item in enumerate([item1, item2]):
            item.setBackground(bg)
            item.setForeground(fg)
            item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            self.table.setItem(row, i, item)

    def scan_done(self):
        if self.table.rowCount() == 0:
            self.lbl_status.setText("Bu cihazda yaygın bir açık port bulunamadı. (Güvenli)")
            self.lbl_status.setStyleSheet("color: #2ed573; font-size: 12px;")

# --- 5. AKTİF BAĞLANTILAR PENCERESİ ---
class ActiveConnectionsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Aktif Ağ Bağlantıları (Veri Çeken Uygulamalar)")
        self.resize(900, 600)

        main_widget = QWidget(self)
        main_widget.setStyleSheet("background-color: #1a1a2e;")
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().addWidget(main_widget)
        
        header_layout = QHBoxLayout()
        lbl_info = QLabel("Bilgisayarınızın arka planında internete veri gönderen/alan aktif bağlantılar:")
        lbl_info.setStyleSheet("color: #ffffff; font-size: 13px;")
        
        btn_refresh = QPushButton("⟳ Yenile")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.load_connections)
        
        header_layout.addWidget(lbl_info)
        header_layout.addStretch()
        header_layout.addWidget(btn_refresh)
        main_layout.addLayout(header_layout)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Protokol", "Yerel Adres", "Dış Adres (Hedef IP)", "Durum", "Program / PID"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setFocusPolicy(Qt.NoFocus)
        main_layout.addWidget(self.table)
        
        self.load_connections()

    def load_connections(self):
        self.table.setRowCount(0)
        if sys.platform != "win32":
            return

        pid_map = {}
        try:
            tasklist = _run_cmd(["tasklist", "/FO", "CSV", "/NH"], timeout=5)
            for line in tasklist.stdout.split('\n'):
                if '","' in line:
                    parts = line.split('","')
                    if len(parts) >= 2:
                        p_name = parts[0].strip('"')
                        p_pid = parts[1].strip('"')
                        pid_map[p_pid] = p_name
        except: pass

        try:
            netstat = _run_cmd(["netstat", "-ano"], timeout=10)
            lines = netstat.stdout.split('\n')
            
            for line in lines:
                parts = line.strip().split()
                if len(parts) >= 4 and parts[0] in ["TCP", "UDP"]:
                    proto = parts[0]
                    local_addr = parts[1]
                    foreign_addr = parts[2]
                    
                    if proto == "TCP":
                        state = parts[3]
                        pid = parts[4] if len(parts) >= 5 else ""
                    else:
                        state = "N/A"
                        pid = parts[3] if len(parts) >= 4 else ""

                    if "127.0.0.1" in foreign_addr or "0.0.0.0" in foreign_addr or "[::" in foreign_addr or "*:*" in foreign_addr:
                        continue
                        
                    if state != "ESTABLISHED" and proto == "TCP":
                        continue

                    program_name = pid_map.get(pid, "Bilinmiyor")
                    
                    row = self.table.rowCount()
                    self.table.insertRow(row)
                    
                    items = [
                        QTableWidgetItem(proto),
                        QTableWidgetItem(local_addr),
                        QTableWidgetItem(foreign_addr),
                        QTableWidgetItem(state),
                        QTableWidgetItem(f"{program_name} (PID: {pid})")
                    ]
                    
                    is_browser = any(b in program_name.lower() for b in ["chrome", "edge", "firefox", "brave", "opera", "discord", "spotify"])
                    if not is_browser and program_name != "Bilinmiyor" and "svchost" not in program_name.lower():
                        bg = QColor("#3a1a1a") 
                        fg = QColor("#ff4757")
                    else:
                        bg = QColor("#111827")
                        fg = QColor("#e5e7eb")
                        
                    for i, item in enumerate(items):
                        item.setBackground(bg)
                        item.setForeground(fg)
                        item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                        self.table.setItem(row, i, item)
        except Exception:
            pass

# --- 6. ANA ARAYÜZ (GUI) ---
class NetworkScannerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WiFi Ethernet Analyzer")
        self.resize(1100, 680)
        
        self.db_file = "bilinen_cihazlar.json"
        self.known_devices_db = self.load_database()
        self.network_info = {}
        self.is_watching = False
        self.watch_timer = QTimer()
        self.watch_timer.timeout.connect(self.start_scan)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0) 
        main_layout.setSpacing(10)

        header_frame = QFrame()
        header_frame.setObjectName("HeaderFrame")
        header_frame.setFixedHeight(70)
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        red_icon = QLabel("🔍")
        red_icon.setStyleSheet("color: #e94560; font-size: 28px; font-weight: bold; border: none; background: transparent; margin-right: 5px;")
        
        title_vbox = QVBoxLayout()
        title_label = QLabel("WiFi Ethernet Analyzer & Siber Monitör")
        title_label.setStyleSheet("color: #ffffff; font-size: 20px; font-weight: bold; border: none; background: transparent;")
        subtitle_label = QLabel("Ağınızdaki cihazları tespit edin, açık portları ve veri çeken uygulamaları görün.")
        subtitle_label.setStyleSheet("color: #747d8c; border: none; background: transparent; font-size: 12px;")
        title_vbox.addWidget(title_label)
        title_vbox.addWidget(subtitle_label)
        title_vbox.setSpacing(0)
        
        self.lbl_last_scan = QLabel("Son tarama: Bekleniyor")
        self.lbl_last_scan.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.lbl_last_scan.setStyleSheet("color: #747d8c; border: none; background: transparent; font-size: 12px;")
        
        header_layout.addWidget(red_icon)
        header_layout.addLayout(title_vbox)
        header_layout.addStretch()
        header_layout.addWidget(self.lbl_last_scan)
        main_layout.addWidget(header_frame)

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(15, 0, 15, 0)
        content_layout.setSpacing(10)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(10)
        self.lbl_interface = self.create_info_card(cards_layout, "📡 Arayüz", "-")
        self.lbl_my_ip = self.create_info_card(cards_layout, "🏠 IP Adresim", "-")
        self.lbl_gateway = self.create_info_card(cards_layout, "🌐 Ağ Geçidi", "-")
        self.lbl_total_dev = self.create_info_card(cards_layout, "📊 Toplam Cihaz", "0")
        
        unknown_frame = QFrame()
        unknown_frame.setObjectName("InfoCard")
        u_layout = QVBoxLayout(unknown_frame)
        u_layout.setContentsMargins(12, 6, 12, 6)
        lbl_title = QLabel("⚠️ Bilinmeyen")
        lbl_title.setStyleSheet("color: #747d8c; font-size: 11px; border: none; background: transparent;")
        self.lbl_unknown = QLabel("0")
        self.lbl_unknown.setStyleSheet("color: #ff4757; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        u_layout.addWidget(lbl_title)
        u_layout.addWidget(self.lbl_unknown)
        cards_layout.addWidget(unknown_frame)
        content_layout.addLayout(cards_layout)

        action_layout_v = QVBoxLayout()
        
        row1_layout = QHBoxLayout()
        self.btn_scan = QPushButton("🔍 Ağı Tara")
        self.btn_scan.setCursor(Qt.PointingHandCursor)
        self.btn_scan.setObjectName("BtnScan")
        self.btn_scan.clicked.connect(self.start_scan)
        
        self.btn_watch = QPushButton("👁 İzleme Modu")
        self.btn_watch.setCursor(Qt.PointingHandCursor)
        self.btn_watch.setObjectName("BtnWatch")
        self.btn_watch.clicked.connect(self.toggle_watch_mode)
        
        self.btn_netstat = QPushButton("🕵️ Aktif Bağlantılar")
        self.btn_netstat.setCursor(Qt.PointingHandCursor)
        self.btn_netstat.clicked.connect(self.open_active_connections)

        row1_layout.addWidget(self.btn_scan)
        row1_layout.addWidget(self.btn_watch)
        row1_layout.addStretch()
        row1_layout.addWidget(self.btn_netstat)
        action_layout_v.addLayout(row1_layout)

        row2_layout = QHBoxLayout()
        self.btn_port = QPushButton("🔌 Port Tara (Seçili Cihaz)")
        self.btn_port.setCursor(Qt.PointingHandCursor)
        self.btn_port.clicked.connect(self.open_port_scanner)

        self.btn_mark_known = QPushButton("✅ Bilinen Yap")
        self.btn_mark_known.setCursor(Qt.PointingHandCursor)
        self.btn_mark_known.setObjectName("BtnActionKnown")
        self.btn_mark_known.clicked.connect(self.mark_as_known)
        
        self.btn_unmark = QPushButton("❌ İşareti Kaldır")
        self.btn_unmark.setCursor(Qt.PointingHandCursor)
        self.btn_unmark.setObjectName("BtnActionUnmark")
        self.btn_unmark.clicked.connect(self.unmark_device)
        
        self.btn_export = QPushButton("📋 Dışa Aktar")
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.setObjectName("BtnActionExport")
        self.btn_export.clicked.connect(self.export_data)

        row2_layout.addWidget(self.btn_port)
        row2_layout.addStretch()
        row2_layout.addWidget(self.btn_mark_known)
        row2_layout.addWidget(self.btn_unmark)
        row2_layout.addWidget(self.btn_export)
        action_layout_v.addLayout(row2_layout)

        content_layout.addLayout(action_layout_v)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(14)
        self.progress_bar.setValue(0)
        content_layout.addWidget(self.progress_bar)
        
        self.lbl_progress_text = QLabel("Hazır.")
        self.lbl_progress_text.setStyleSheet("color: #747d8c; font-size: 11px;")
        content_layout.addWidget(self.lbl_progress_text)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Durum", "IP Adresi", "MAC Adresi", "Üretici", "Hostname", "Etiket"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.verticalHeader().setDefaultSectionSize(28) 
        
        for i in range(self.table.columnCount()):
            item = self.table.horizontalHeaderItem(i)
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.table.setColumnWidth(0, 140) 
        self.table.setColumnWidth(1, 130) 
        self.table.setColumnWidth(2, 160) 
        self.table.setColumnWidth(3, 140) 
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch) 
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        content_layout.addWidget(self.table)

        main_layout.addLayout(content_layout)

        status_frame = QFrame()
        status_frame.setObjectName("StatusFrame")
        status_frame.setFixedHeight(30)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(15, 0, 15, 0)
        
        self.lbl_status = QLabel("Hazır. Tarama başlatmak için 'Ağı Tara' butonuna tıklayın.")
        self.lbl_status.setStyleSheet("color: #a4b0be; font-size: 12px; background: transparent;")
        
        status_layout.addWidget(self.lbl_status)
        status_layout.addStretch()
        main_layout.addWidget(status_frame)

        self.scanner_thread = None
        QTimer.singleShot(100, self.init_network_info)

    def create_info_card(self, layout, title, value):
        frame = QFrame()
        frame.setObjectName("InfoCard")
        v_layout = QVBoxLayout(frame)
        v_layout.setContentsMargins(12, 6, 12, 6)
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: #747d8c; font-size: 11px; border: none; background: transparent;")
        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        v_layout.addWidget(lbl_title)
        v_layout.addWidget(lbl_value)
        layout.addWidget(frame)
        return lbl_value

    def init_network_info(self):
        self.network_info = get_network_info()
        self.lbl_interface.setText(self.network_info.get("interface", "Bulunamadı")[:20])
        self.lbl_my_ip.setText(self.network_info.get("ip", "Bulunamadı"))
        self.lbl_gateway.setText(self.network_info.get("gateway", "Bulunamadı"))

    def load_database(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f: return json.load(f)
            except: pass
        return {}

    def save_database(self):
        with open(self.db_file, 'w', encoding='utf-8') as f:
            json.dump(self.known_devices_db, f, indent=4, ensure_ascii=False)

    def mark_as_known(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Hata", "Lütfen tablodan bir cihaz seçin.")
            return
        row = selected[0].row()
        mac = self.table.item(row, 2).text()
        status = self.table.item(row, 0).text()
        if "Router" in status or "Bu Cihaz" in status or mac == "-": return
        label, ok = QInputDialog.getText(self, "Etiket", "Cihaz için bir etiket girin:")
        if ok and label:
            self.known_devices_db[mac] = label
            self.save_database()
            for i in range(self.table.rowCount()):
                if self.table.item(i, 2).text() == mac:
                    self.table.item(i, 0).setText("[+] Bilinen")
                    self.table.item(i, 5).setText(label)
                    for col in range(6):
                        self.table.item(i, col).setBackground(QColor("#1a3a2a"))
                        if col == 0: self.table.item(i, col).setForeground(QColor("#86efac"))
                    break

    def unmark_device(self):
        selected = self.table.selectedItems()
        if not selected: return
        row = selected[0].row()
        mac = self.table.item(row, 2).text()
        if mac in self.known_devices_db:
            del self.known_devices_db[mac]
            self.save_database()
            for i in range(self.table.rowCount()):
                if self.table.item(i, 2).text() == mac:
                    self.table.item(i, 0).setText("[!] BİLİNMEYEN")
                    self.table.item(i, 5).setText("")
                    for col in range(6):
                        self.table.item(i, col).setBackground(QColor("#3a1a1a"))
                        if col == 0: self.table.item(i, col).setForeground(QColor("#fca5a5"))
                    break

    def export_data(self):
        if self.table.rowCount() == 0: return
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getSaveFileName(self, "Dışa Aktar", f"Ag_Taramasi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", "Text Files (*.txt)", options=options)
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"--- WiFi Ağ Tarama Raporu ({datetime.now().strftime('%d.%m.%Y %H:%M:%S')}) ---\n\n")
                for row in range(self.table.rowCount()):
                    f.write(" | ".join([self.table.item(row, col).text() for col in range(self.table.columnCount())]) + "\n")
            QMessageBox.information(self, "Başarılı", "Rapor kaydedildi.")

    def toggle_watch_mode(self):
        if not self.is_watching:
            self.is_watching = True
            self.btn_watch.setText("⏹ İzlemeyi Durdur")
            self.watch_timer.start(15000)
            self.start_scan()
        else:
            self.is_watching = False
            self.btn_watch.setText("👁 İzleme Modu")
            self.watch_timer.stop()
            self.lbl_status.setText("İzleme durduruldu.")
            if self.scanner_thread and self.scanner_thread.isRunning():
                self.scanner_thread.stop()

    def start_scan(self):
        if self.scanner_thread and self.scanner_thread.isRunning(): 
            self.scanner_thread.stop()
            self.btn_scan.setText("🔍 Ağı Tara")
            return
        if not self.network_info.get("ip") or self.network_info.get("ip") == "-":
            self.init_network_info()
        self.btn_scan.setText("⏹ İptal Et")
        self.table.setRowCount(0)
        self.progress_bar.setValue(0)
        self.scanner_thread = ScannerThread(self.network_info, self.known_devices_db)
        self.scanner_thread.progress.connect(self.update_progress)
        self.scanner_thread.finished.connect(self.scan_finished)
        self.scanner_thread.start()

    def update_progress(self, val, text):
        self.progress_bar.setValue(val)
        self.lbl_progress_text.setText(text)

    def scan_finished(self, devices, elapsed_time):
        self.btn_scan.setText("🔍 Ağı Tara")
        self.progress_bar.setValue(100)
        self.lbl_progress_text.setText("Tarama tamamlandı!")
        now = datetime.now().strftime("%H:%M:%S")
        self.lbl_last_scan.setText(f"Son tarama: {now} ({elapsed_time}s)")
        
        active_adapters = self.network_info.get("active_adapters", [])
        my_ips = [data.get("ip") for name, data in active_adapters]
        gw_ips = [data.get("gateway") for name, data in active_adapters if data.get("gateway")]
        
        unknown_count = 0
        total_count = len(devices)

        def sort_key(d):
            ip = d.get("ip", "")
            mac = d.get("mac", "").upper()
            if ip in gw_ips: return 0
            if ip in my_ips: return 1
            if mac in self.known_devices_db: return 2
            return 3
        devices.sort(key=sort_key)

        for dev in devices:
            ip = dev.get("ip", "")
            mac = dev.get("mac", "").upper()
            hostname = dev.get("hostname", "")
            vendor = dev.get("vendor", "")
            
            if ip in gw_ips:
                status_display, label = "[+] Router/Modem", "Ağ Geçidi"
                bg, text = QColor("#1a1a3a"), QColor("#60a5fa")
            elif ip in my_ips:
                status_display, label = "[+] Bu Cihaz", "Ben"
                bg, text = QColor("#1a2a3a"), QColor("#93c5fd")
            elif mac in self.known_devices_db:
                status_display, label = "[+] Bilinen", self.known_devices_db[mac]
                bg, text = QColor("#1a3a2a"), QColor("#86efac")
            else:
                status_display, label = "[!] BİLİNMEYEN", ""
                bg, text = QColor("#3a1a1a"), QColor("#fca5a5")
                unknown_count += 1

            row = self.table.rowCount()
            self.table.insertRow(row)
            items = [QTableWidgetItem(status_display), QTableWidgetItem(ip), QTableWidgetItem(mac), QTableWidgetItem(vendor), QTableWidgetItem(hostname), QTableWidgetItem(label)]
            
            for col, item in enumerate(items):
                item.setBackground(bg)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 0 and "BİLİNMEYEN" not in status_display: item.setForeground(text)
                elif "BİLİNMEYEN" in status_display: item.setForeground(text)
                else: item.setForeground(QColor("#60a5fa") if "Router" in status_display or "Bu Cihaz" in status_display else QColor("#86efac"))
                self.table.setItem(row, col, item)

        self.lbl_total_dev.setText(str(total_count))
        self.lbl_unknown.setText(str(unknown_count))
        
        if unknown_count > 0:
            self.lbl_status.setText(f"⚠️ {unknown_count} bilinmeyen cihaz tespit edildi! Toplam {total_count} cihaz.")
            self.lbl_status.setStyleSheet("color: #ff4757; font-size: 12px; background: transparent;")
            self.lbl_unknown.setStyleSheet("color: #ff4757; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        else:
            self.lbl_status.setText(f"✅ Tarama tamamlandı. {total_count} cihaz bulundu, hepsi biliniyor.")
            self.lbl_status.setStyleSheet("color: #2ed573; font-size: 12px; background: transparent;")
            self.lbl_unknown.setStyleSheet("color: #2ed573; font-size: 16px; font-weight: bold; border: none; background: transparent;")

    def open_port_scanner(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Hata", "Lütfen port taraması yapmak için listeden bir cihaz seçin.")
            return
        row = selected[0].row()
        target_ip = self.table.item(row, 1).text()
        
        dialog = PortScannerDialog(target_ip, self)
        dialog.exec_()

    def open_active_connections(self):
        dialog = ActiveConnectionsDialog(self)
        dialog.exec_()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    app.setStyleSheet(DARK_THEME_CSS)
    font = QFont("Segoe UI Emoji", 9)
    app.setFont(font)
    
    window = NetworkScannerApp()
    window.show()
    sys.exit(app.exec_())