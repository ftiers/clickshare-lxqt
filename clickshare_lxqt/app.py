"""Interface graphique native LXQt (PyQt6) pour projeter vers un Barco ClickShare."""

from __future__ import annotations

import sys
from typing import List, Optional

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtCore import qVersion
from PyQt6.QtGui import QAction, QFont, QIcon, QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from . import __app_name__, __author__, __license__, __repo_url__, __version__, get_build_info

from .actions import (
    connect_clickshare_wifi,
    launch_google_cast_chrome,
    launch_miracast,
    launch_wl_present,
    open_web_interface,
    tool_available,
)
from .discovery import ClickShareDevice, scan_all


MANUAL_HTML = f"""
<h2>Manuel d'utilisation — {__app_name__}</h2>
<p>Cette application permet de découvrir et de projeter votre écran Linux vers un boîtier <b>Barco ClickShare</b> (séries C, CX, CB, CSE et CS) en s'appuyant sur les protocoles standards pris en charge sous Linux.</p>

<h3>1. Découverte des boîtiers</h3>
<ul>
  <li>Au lancement (et via <b>Actualiser</b> / <code>F5</code>), l'application recherche automatiquement :
    <ul>
      <li>les services <b>mDNS / Avahi</b> (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),</li>
      <li>les réseaux Wi-Fi <code>ClickShare-*</code> à proximité (via <code>nmcli</code>),</li>
      <li>un éventuel <b>bouton USB ClickShare</b> branché (via <code>lsusb</code>).</li>
    </ul>
  </li>
  <li><b>IP manuelle :</b> sur un réseau d'entreprise qui bloque le multicast mDNS, saisissez l'IP affichée sur l'écran de la salle puis cliquez sur <b>Utiliser cette IP</b>.</li>
</ul>

<h3>2. Modes de projection</h3>
<ul>
  <li><b>Google Cast (Chrome) — recommandé :</b> ouvre Google Chrome. Cliquez sur <b>⋮ → Caster, enregistrer et partager → Caster…</b>, choisissez <b>Source : Caster l'écran</b>, puis sélectionnez le boîtier ClickShare.</li>
  <li><b>Miracast (Wi-Fi Direct) :</b> lance <code>gnome-network-displays</code>. Sélectionnez l'écran sans fil de la salle dans la liste.</li>
  <li><b>Interface Web du boîtier :</b> ouvre <code>http://&lt;ip&gt;</code> dans votre navigateur par défaut.</li>
  <li><b>Wi-Fi ClickShare :</b> se connecte au point d'accès <code>ClickShare-*</code> sélectionné (utile pour les séries CS / CSE).</li>
  <li><b>Recopie Wayland (<code>wl-present</code>) :</b> duplique un écran ou une zone vers un moniteur/projecteur secondaire sous <code>labwc</code> / wlroots.</li>
</ul>

<h3>3. Compatibilité par série</h3>
<table border="1" cellspacing="0" cellpadding="4">
  <tr><th>Série</th><th>Google Cast</th><th>Miracast</th><th>Wi-Fi / Web</th></tr>
  <tr><td><b>C-5 / C-10</b></td><td>Oui</td><td>Oui</td><td>Oui</td></tr>
  <tr><td><b>CX-20 / CX-30 / CX-50</b></td><td>Oui</td><td>Oui</td><td>Oui</td></tr>
  <tr><td><b>CB Core / CB Pro</b></td><td>Oui</td><td>Oui</td><td>Oui</td></tr>
  <tr><td><b>CSE-200 / CSE-800</b></td><td>Selon firmware</td><td>Selon config</td><td>Oui</td></tr>
  <tr><td><b>CS-100</b></td><td>Non</td><td>Non</td><td>Découverte / Web</td></tr>
</table>

<h3>4. Limites connues</h3>
<ul>
  <li>Le protocole natif Barco ClickShare et l'appairage du bouton USB sont <b>propriétaires et chiffrés</b>.</li>
  <li>Google Cast et Miracast doivent être activés sur le boîtier par l'administrateur IT.</li>
  <li>En cas d'erreur de certificat Web, essayez <code>https://&lt;ip&gt;</code> dans votre navigateur.</li>
</ul>

<p>Documentation complète : <a href="{__repo_url__}">{__repo_url__}</a></p>
"""


class ManualDialog(QDialog):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Manuel d'utilisation — {__app_name__}")
        self.resize(680, 520)
        layout = QVBoxLayout(self)

        browser = QTextBrowser(self)
        browser.setOpenExternalLinks(True)
        browser.setHtml(MANUAL_HTML)
        layout.addWidget(browser, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=self)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class AboutDialog(QDialog):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"À propos de {__app_name__}")
        self.setMinimumWidth(460)
        build = get_build_info()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 14)
        layout.setSpacing(12)

        top = QHBoxLayout()
        icon_label = QLabel()
        icon = QIcon.fromTheme("clickshare-lxqt")
        if not icon.isNull():
            icon_label.setPixmap(icon.pixmap(64, 64))
        top.addWidget(icon_label)

        title_col = QVBoxLayout()
        name_lbl = QLabel(__app_name__)
        f = QFont()
        f.setPointSize(14)
        f.setBold(True)
        name_lbl.setFont(f)
        desc_lbl = QLabel("Client natif LXQt (PyQt6) pour la projection vers Barco ClickShare.")
        desc_lbl.setWordWrap(True)
        title_col.addWidget(name_lbl)
        title_col.addWidget(desc_lbl)
        top.addLayout(title_col, 1)
        layout.addLayout(top)

        form = QFormLayout()
        form.setVerticalSpacing(6)
        form.addRow("<b>Version :</b>", QLabel(__version__))
        form.addRow("<b>Build / Commit :</b>", QLabel(f"<code>{build['commit']}</code> ({build['build_date']})"))
        form.addRow("<b>Développeur :</b>", QLabel(__author__))

        repo_lbl = QLabel(f'<a href="{__repo_url__}">{__repo_url__}</a>')
        repo_lbl.setOpenExternalLinks(True)
        repo_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        form.addRow("<b>Dépôt Git :</b>", repo_lbl)

        form.addRow("<b>Licence :</b>", QLabel(__license__))
        form.addRow("<b>Python / Qt :</b>", QLabel(f"Python {build['python']}  |  Qt {qVersion()}"))
        form.addRow("<b>Système :</b>", QLabel(build["system"]))
        form.addRow("<b>Session :</b>", QLabel(build["desktop"]))
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=self)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class ScanWorker(QThread):
    """Thread de scan réseau/Wi-Fi/USB pour garder l'interface fluide."""

    finished_scan = pyqtSignal(list, bool, str)

    def run(self) -> None:
        devices, (usb_found, usb_msg) = scan_all(include_wifi=True)
        self.finished_scan.emit(devices, usb_found, usb_msg)


class ClickShareWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ClickShare LXQt — Projection sans fil")
        self.setMinimumSize(720, 560)
        icon = QIcon.fromTheme("clickshare-lxqt")
        if icon.isNull():
            icon = QIcon.fromTheme("video-display")
        if not icon.isNull():
            self.setWindowIcon(icon)

        self._worker: Optional[ScanWorker] = None
        self._devices: List[ClickShareDevice] = []
        self._build_menus()
        self._build_ui()
        self.start_scan()

    def _build_menus(self) -> None:
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("&Fichier")
        act_refresh = QAction(QIcon.fromTheme("view-refresh"), "&Actualiser", self)
        act_refresh.setShortcut(QKeySequence("F5"))
        act_refresh.triggered.connect(self.start_scan)
        file_menu.addAction(act_refresh)
        file_menu.addSeparator()
        act_quit = QAction(QIcon.fromTheme("application-exit"), "&Quitter", self)
        act_quit.setShortcut(QKeySequence("Ctrl+Q"))
        act_quit.triggered.connect(self.close)
        file_menu.addAction(act_quit)

        help_menu = menu_bar.addMenu("&Aide")
        act_manual = QAction(QIcon.fromTheme("help-contents"), "&Manuel d'utilisation…", self)
        act_manual.setShortcut(QKeySequence("F1"))
        act_manual.triggered.connect(self._show_manual)
        help_menu.addAction(act_manual)
        help_menu.addSeparator()
        act_about = QAction(QIcon.fromTheme("help-about"), "À &propos…", self)
        act_about.triggered.connect(self._show_about)
        help_menu.addAction(act_about)

    def _show_manual(self) -> None:
        ManualDialog(self).exec()

    def _show_about(self) -> None:
        AboutDialog(self).exec()

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(14, 14, 14, 10)
        root.setSpacing(10)

        # En-tête
        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Projection Barco ClickShare")
        f = QFont()
        f.setPointSize(14)
        f.setBold(True)
        title.setFont(f)
        subtitle = QLabel(
            "Compatible séries C / CX / CB / CSE / CS via Google Cast, Miracast, Wi-Fi & interface Web"
        )
        subtitle.setStyleSheet("opacity: 0.8;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header_row.addLayout(title_box, 1)

        self.btn_refresh = QPushButton("Actualiser")
        self.btn_refresh.setIcon(QIcon.fromTheme("view-refresh"))
        self.btn_refresh.clicked.connect(self.start_scan)
        header_row.addWidget(self.btn_refresh)
        root.addLayout(header_row)

        # État matériel / outils
        self.usb_label = QLabel("USB ClickShare : vérification…")
        self.usb_label.setWordWrap(True)
        tools_ok = []
        for tool, label in (
            ("avahi-browse", "mDNS"),
            ("google-chrome", "Chrome"),
            ("gnome-network-displays", "Miracast"),
            ("wl-present", "wl-present"),
        ):
            mark = "OK" if tool_available(tool) else "absent"
            tools_ok.append(f"{label} : {mark}")
        self.tools_label = QLabel("Outils — " + "  |  ".join(tools_ok))
        self.tools_label.setStyleSheet("font-size: 11px; opacity: 0.8;")
        root.addWidget(self.usb_label)
        root.addWidget(self.tools_label)

        # Liste des boîtiers détectés
        list_group = QGroupBox("Boîtiers ClickShare / Récepteurs détectés")
        list_layout = QVBoxLayout(list_group)
        self.device_list = QListWidget()
        self.device_list.setAlternatingRowColors(True)
        self.device_list.currentRowChanged.connect(self._on_selection_changed)
        list_layout.addWidget(self.device_list)

        # Saisie IP manuelle (réseaux entreprise où mDNS est bloqué)
        manual_row = QHBoxLayout()
        manual_row.addWidget(QLabel("IP manuelle :"))
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("ex. 192.168.10.25 (si mDNS est bloqué)")
        self.ip_input.textChanged.connect(lambda _: self._update_buttons(self._selected_device()))
        manual_row.addWidget(self.ip_input, 1)
        self.btn_add_ip = QPushButton("Utiliser cette IP")
        self.btn_add_ip.clicked.connect(self._add_manual_ip)
        manual_row.addWidget(self.btn_add_ip)
        list_layout.addLayout(manual_row)
        root.addWidget(list_group, 1)

        # Détails sélection
        self.detail_label = QLabel("Sélectionnez un boîtier ou saisissez son adresse IP.")
        self.detail_label.setWordWrap(True)
        root.addWidget(self.detail_label)

        # Boutons d'action
        actions_group = QGroupBox("Modes de projection")
        actions_layout = QVBoxLayout(actions_group)

        row1 = QHBoxLayout()
        self.btn_cast = QPushButton("Projeter via Google Cast (Chrome)")
        self.btn_cast.setIcon(QIcon.fromTheme("google-chrome"))
        self.btn_cast.setMinimumHeight(36)
        self.btn_cast.clicked.connect(self._on_google_cast)
        row1.addWidget(self.btn_cast)

        self.btn_miracast = QPushButton("Projeter via Miracast (Wi-Fi Direct)")
        self.btn_miracast.setIcon(QIcon.fromTheme("network-wireless"))
        self.btn_miracast.setMinimumHeight(36)
        self.btn_miracast.clicked.connect(self._on_miracast)
        row1.addWidget(self.btn_miracast)
        actions_layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.btn_web = QPushButton("Ouvrir l'interface Web du boîtier")
        self.btn_web.setIcon(QIcon.fromTheme("applications-internet"))
        self.btn_web.clicked.connect(self._on_open_web)
        row2.addWidget(self.btn_web)

        self.btn_wifi = QPushButton("Se connecter au Wi-Fi ClickShare")
        self.btn_wifi.setIcon(QIcon.fromTheme("network-wireless-signal-good"))
        self.btn_wifi.clicked.connect(self._on_connect_wifi)
        self.btn_wifi.setEnabled(False)
        row2.addWidget(self.btn_wifi)

        self.btn_wl_present = QPushButton("Recopie Wayland (wl-present)")
        self.btn_wl_present.setIcon(QIcon.fromTheme("video-display"))
        self.btn_wl_present.clicked.connect(self._on_wl_present)
        row2.addWidget(self.btn_wl_present)
        actions_layout.addLayout(row2)

        root.addWidget(actions_group)

        # Note de compatibilité
        note = QLabel(
            "Astuce : le protocole natif Barco étant propriétaire et chiffré, "
            "Google Cast (Chrome) est la méthode recommandée pour C / CX / CB / CSE, "
            "et Miracast / Wi-Fi pour les boîtiers compatibles Wi-Fi Direct (dont CS / CSE)."
        )
        note.setWordWrap(True)
        note.setStyleSheet("font-size: 11px; opacity: 0.75;")
        root.addWidget(note)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Prêt")

    def start_scan(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        self.btn_refresh.setEnabled(False)
        self.status_bar.showMessage("Recherche des boîtiers ClickShare (mDNS, Wi-Fi, USB)…")
        self._worker = ScanWorker(self)
        self._worker.finished_scan.connect(self._on_scan_finished)
        self._worker.start()

    def _on_scan_finished(self, devices: List[ClickShareDevice], usb_found: bool, usb_msg: str) -> None:
        self.btn_refresh.setEnabled(True)
        if usb_found:
            self.usb_label.setText(f"Bouton ClickShare USB détecté : {usb_msg}")
        else:
            self.usb_label.setText(f"USB ClickShare : {usb_msg}")

        self._devices = devices
        self.device_list.clear()

        if not devices:
            placeholder = QListWidgetItem(
                "Aucun boîtier détecté automatiquement. Utilisez l'IP manuelle, Chrome Cast ou Miracast."
            )
            placeholder.setFlags(Qt.ItemFlag.NoItemFlags)
            self.device_list.addItem(placeholder)
            self.status_bar.showMessage("Scan terminé : aucun boîtier détecté.")
            self._update_buttons(None)
            return

        for dev in devices:
            target = dev.ip or dev.ssid or "—"
            text = f"{dev.name}  [{dev.series}]  —  {target}  ({dev.display_protocols})"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, dev)
            self.device_list.addItem(item)

        self.device_list.setCurrentRow(0)
        self.status_bar.showMessage(f"Scan terminé : {len(devices)} appareil(s) détecté(s).")

    def _selected_device(self) -> Optional[ClickShareDevice]:
        item = self.device_list.currentItem()
        if item is None:
            return None
        dev = item.data(Qt.ItemDataRole.UserRole)
        return dev if isinstance(dev, ClickShareDevice) else None

    def _on_selection_changed(self, row: int) -> None:
        dev = self._selected_device()
        self._update_buttons(dev)

    def _update_buttons(self, dev: Optional[ClickShareDevice]) -> None:
        if dev is None:
            self.detail_label.setText("Sélectionnez un boîtier ou saisissez son adresse IP.")
            self.btn_wifi.setEnabled(False)
            self.btn_web.setEnabled(bool(self.ip_input.text().strip()))
            return

        info_parts = [f"<b>{dev.name}</b> — {dev.series}"]
        if dev.ip:
            info_parts.append(f"IP : {dev.ip}")
        if dev.ssid:
            info_parts.append(f"Wi-Fi : {dev.ssid}")
        if dev.protocols:
            info_parts.append(f"Protocoles : {dev.display_protocols}")
        if dev.details:
            info_parts.append(dev.details)
        self.detail_label.setText("  |  ".join(info_parts))
        self.btn_wifi.setEnabled(bool(dev.ssid))
        self.btn_web.setEnabled(bool(dev.ip or self.ip_input.text().strip()))

    def _add_manual_ip(self) -> None:
        ip = self.ip_input.text().strip()
        if not ip:
            return
        dev = ClickShareDevice(
            name=f"ClickShare ({ip})",
            ip=ip,
            model="Manuel",
            series="ClickShare",
            protocols={"Google Cast", "Web"},
            source="manual",
            details="Ajouté manuellement",
        )
        self._devices.insert(0, dev)
        item = QListWidgetItem(f"{dev.name}  [{dev.series}]  —  {dev.ip}  ({dev.display_protocols})")
        item.setData(Qt.ItemDataRole.UserRole, dev)
        self.device_list.insertItem(0, item)
        self.device_list.setCurrentRow(0)
        self.status_bar.showMessage(f"Boîtier manuel ajouté : {ip}")

    def _show_result(self, ok: bool, msg: str, title: str = "ClickShare LXQt") -> None:
        self.status_bar.showMessage(msg)
        if not ok:
            QMessageBox.warning(self, title, msg)

    def _on_google_cast(self) -> None:
        dev = self._selected_device()
        ip = (dev.ip if dev else "") or self.ip_input.text().strip()
        ok, msg = launch_google_cast_chrome(ip)
        self._show_result(ok, msg, "Google Cast (Chrome)")
        if ok:
            QMessageBox.information(self, "Google Cast (Chrome)", msg)

    def _on_miracast(self) -> None:
        ok, msg = launch_miracast()
        self._show_result(ok, msg, "Miracast")

    def _on_wl_present(self) -> None:
        ok, msg = launch_wl_present()
        self._show_result(ok, msg, "wl-present")

    def _on_open_web(self) -> None:
        dev = self._selected_device()
        ip = (dev.ip if dev else "") or self.ip_input.text().strip()
        ok, msg = open_web_interface(ip, https=False)
        self._show_result(ok, msg, "Interface Web")

    def _on_connect_wifi(self) -> None:
        dev = self._selected_device()
        if dev is None or not dev.ssid:
            return
        ok, msg = connect_clickshare_wifi(dev.ssid)
        self._show_result(ok, msg, "Connexion Wi-Fi ClickShare")

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(5000)
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("ClickShare LXQt")
    app.setDesktopFileName("clickshare-lxqt")
    icon = QIcon.fromTheme("clickshare-lxqt")
    if not icon.isNull():
        app.setWindowIcon(icon)
    win = ClickShareWindow()
    win.show()
    return app.exec()
