"""Capture README screenshots for wifi-ethernet-analyzer (PyQt5).

Uses demo data only. All IP/MAC/port values are fully masked for README.
"""
from __future__ import annotations

import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS = os.path.join(ROOT, "screenshots")
DOCS_SHOTS = os.path.join(ROOT, "docs", "screenshots")
os.makedirs(SCREENSHOTS, exist_ok=True)
os.makedirs(DOCS_SHOTS, exist_ok=True)

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import main as main_mod  # noqa: E402
from PyQt5.QtCore import Qt  # noqa: E402
from PyQt5.QtGui import QColor  # noqa: E402
from PyQt5.QtWidgets import QApplication, QTableWidgetItem  # noqa: E402
from main import ActiveConnectionsDialog, NetworkScannerApp, PortScannerDialog  # noqa: E402

MASK_IP = "***.***.***.**"
MASK_IP_PORT = "***.***.***.***:*****"
MASK_MAC = "**:**:**:**:**:**"
MASK_TARGET = "***.***.***.***:*****"


class DemoConnectionsDialog(ActiveConnectionsDialog):
    """Skip netstat — never load real connection data."""

    def load_connections(self) -> None:
        return


def _block_real_network_data() -> None:
    main_mod.get_network_info = lambda: {
        "interface": "Wi-Fi + Ethernet",
        "ip": MASK_IP,
        "subnet": "-",
        "gateway": MASK_IP,
        "active_adapters": [],
    }

    def _noop_start(self) -> None:
        return

    main_mod.PortScannerThread.start = _noop_start  # type: ignore[method-assign]


def wait_ms(ms: int = 300) -> None:
    end = time.perf_counter() + ms / 1000.0
    while time.perf_counter() < end:
        QApplication.processEvents()


def grab(widget, filename: str) -> None:
    widget.repaint()
    wait_ms(450)
    path = os.path.join(SCREENSHOTS, filename)
    pix = widget.grab()
    if not pix.save(path):
        raise RuntimeError(f"Failed to save {path}")
    pix.save(os.path.join(DOCS_SHOTS, filename))
    print(f"OK  {filename} ({pix.width()}x{pix.height()})")


def _add_row(table, cells, bg: QColor, fg: QColor | None = None) -> None:
    row = table.rowCount()
    table.insertRow(row)
    for col, text in enumerate(cells):
        item = QTableWidgetItem(text)
        item.setBackground(bg)
        item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        if fg is not None:
            item.setForeground(fg)
        table.setItem(row, col, item)


def populate_demo_main(window: NetworkScannerApp) -> None:
    window.lbl_interface.setText("Wi-Fi + Ethernet")
    window.lbl_my_ip.setText(MASK_IP)
    window.lbl_gateway.setText(MASK_IP)
    window.lbl_total_dev.setText("4")
    window.lbl_unknown.setText("1")
    window.lbl_last_scan.setText("Son tarama: 14:30:00 (2.1s)")
    window.lbl_status.setText("⚠️ 1 bilinmeyen cihaz tespit edildi! Toplam 4 cihaz.")
    window.lbl_status.setStyleSheet("color: #ff4757; font-size: 12px; background: transparent;")
    window.progress_bar.setValue(100)
    window.lbl_progress_text.setText("Tarama tamamlandı!")

    window.table.setRowCount(0)
    rows = [
        ("[+] Router/Modem", MASK_IP, MASK_MAC, "TP-Link", "gateway-demo", "Ağ Geçidi",
         QColor("#1a1a3a"), QColor("#60a5fa")),
        ("[+] Bu Cihaz", MASK_IP, MASK_MAC, "Intel", "pc-demo", "Ben",
         QColor("#1a2a3a"), QColor("#93c5fd")),
        ("[+] Bilinen", MASK_IP, MASK_MAC, "Samsung", "phone-demo", "Telefon",
         QColor("#1a3a2a"), QColor("#86efac")),
        ("[!] BİLİNMEYEN", MASK_IP, MASK_MAC, "Bilinmeyen Cihaz", "", "",
         QColor("#3a1a1a"), QColor("#fca5a5")),
    ]
    for cells in rows:
        _add_row(window.table, list(cells[:-2]), cells[-2], cells[-1])


def populate_demo_port_scanner(dialog: PortScannerDialog) -> None:
    dialog.setWindowTitle(f"Port Tarayıcı: {MASK_IP}")
    dialog.lbl_title.setText(f"<b>{MASK_IP}</b> adresindeki açık portlar aranıyor...")
    dialog.prog_bar.setValue(100)
    dialog.lbl_status.setText("Tarama Tamamlandı.")
    dialog.table.setRowCount(0)
    for p, desc in [("Port 80", "HTTP (Web Servisi)"), ("Port 443", "HTTPS (Güvenli Web)")]:
        _add_row(dialog.table, [p, desc], QColor("#1a3a2a"), QColor("#2ed573"))


def populate_demo_connections(dialog: ActiveConnectionsDialog) -> None:
    dialog.table.setRowCount(0)
    rows = [
        ("TCP", MASK_IP_PORT, MASK_TARGET, "ESTABLISHED", "browser.exe (PID: ****)"),
        ("TCP", MASK_IP_PORT, MASK_TARGET, "ESTABLISHED", "app-demo.exe (PID: ****)"),
        ("UDP", MASK_IP_PORT, MASK_TARGET, "N/A", "svchost.exe (PID: ****)"),
    ]
    for cells in rows:
        _add_row(dialog.table, list(cells), QColor("#111827"), QColor("#e5e7eb"))


def main() -> None:
    _block_real_network_data()
    app = QApplication(sys.argv)
    window = NetworkScannerApp()
    window.show()
    wait_ms(500)
    populate_demo_main(window)
    grab(window, "main.png")

    port_dialog = PortScannerDialog(MASK_IP, window)
    port_dialog.show()
    wait_ms(200)
    populate_demo_port_scanner(port_dialog)
    grab(port_dialog, "port-scanner.png")
    port_dialog.close()

    conn_dialog = DemoConnectionsDialog(window)
    conn_dialog.show()
    populate_demo_connections(conn_dialog)
    grab(conn_dialog, "connections.png")
    conn_dialog.close()

    app.quit()


if __name__ == "__main__":
    main()
