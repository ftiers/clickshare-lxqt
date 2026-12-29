"""Interface graphique native LXQt (PyQt6) pour projeter vers un Barco ClickShare."""

from __future__ import annotations

import sys
from typing import Dict, List, Optional

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtCore import qVersion
from PyQt6.QtGui import QAction, QActionGroup, QFont, QIcon, QKeySequence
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
from .i18n import (
    SUPPORTED_LANGUAGES,
    detect_os_language,
    get_language_setting,
    get_manual_html,
    init_language,
    set_language,
    tr,
)


class ManualDialog(QDialog):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("dlg_manual_title", app=__app_name__))
        self.resize(680, 520)
        layout = QVBoxLayout(self)

        browser = QTextBrowser(self)
        browser.setOpenExternalLinks(True)
        browser.setHtml(get_manual_html(__app_name__, __repo_url__))
        layout.addWidget(browser, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=self)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class AboutDialog(QDialog):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("dlg_about_title", app=__app_name__))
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
        desc_lbl = QLabel(tr("about_desc"))
        desc_lbl.setWordWrap(True)
        title_col.addWidget(name_lbl)
        title_col.addWidget(desc_lbl)
        top.addLayout(title_col, 1)
        layout.addLayout(top)

        form = QFormLayout()
        form.setVerticalSpacing(6)
        form.addRow(tr("about_version"), QLabel(__version__))
        form.addRow(tr("about_build"), QLabel(f"<code>{build['commit']}</code> ({build['build_date']})"))
        form.addRow(tr("about_author"), QLabel(__author__))

        repo_lbl = QLabel(f'<a href="{__repo_url__}">{__repo_url__}</a>')
        repo_lbl.setOpenExternalLinks(True)
        repo_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        form.addRow(tr("about_repo"), repo_lbl)

        form.addRow(tr("about_license"), QLabel(__license__))
        form.addRow(tr("about_runtime"), QLabel(f"Python {build['python']}  |  Qt {qVersion()}"))
        form.addRow(tr("about_system"), QLabel(build["system"]))
        form.addRow(tr("about_session"), QLabel(build["desktop"]))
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
        self.setMinimumSize(720, 560)
        icon = QIcon.fromTheme("clickshare-lxqt")
        if icon.isNull():
            icon = QIcon.fromTheme("video-display")
        if not icon.isNull():
            self.setWindowIcon(icon)

        self._worker: Optional[ScanWorker] = None
        self._devices: List[ClickShareDevice] = []
        self._last_usb: Optional[tuple[bool, str]] = None
        self._lang_actions: Dict[str, QAction] = {}
        self._build_menus()
        self._build_ui()
        self._retranslate_ui()
        self.start_scan()

    def _build_menus(self) -> None:
        menu_bar = self.menuBar()

        self.file_menu = menu_bar.addMenu("")
        self.act_refresh = QAction(QIcon.fromTheme("view-refresh"), "", self)
        self.act_refresh.setShortcut(QKeySequence("F5"))
        self.act_refresh.triggered.connect(self.start_scan)
        self.file_menu.addAction(self.act_refresh)
        self.file_menu.addSeparator()
        self.act_quit = QAction(QIcon.fromTheme("application-exit"), "", self)
        self.act_quit.setShortcut(QKeySequence("Ctrl+Q"))
        self.act_quit.triggered.connect(self.close)
        self.file_menu.addAction(self.act_quit)

        self.lang_menu = menu_bar.addMenu("")
        self.lang_group = QActionGroup(self)
        self.lang_group.setExclusive(True)

        self.act_lang_auto = QAction("", self)
        self.act_lang_auto.setCheckable(True)
        self.act_lang_auto.triggered.connect(lambda: self._change_language("auto"))
        self.lang_group.addAction(self.act_lang_auto)
        self.lang_menu.addAction(self.act_lang_auto)
        self._lang_actions["auto"] = self.act_lang_auto

        self.lang_menu.addSeparator()
        for code, native_name in SUPPORTED_LANGUAGES:
            act = QAction(f"{native_name} ({code})", self)
            act.setCheckable(True)
            act.triggered.connect(lambda _checked=False, c=code: self._change_language(c))
            self.lang_group.addAction(act)
            self.lang_menu.addAction(act)
            self._lang_actions[code] = act

        current_setting = get_language_setting()
        if current_setting in self._lang_actions:
            self._lang_actions[current_setting].setChecked(True)
        else:
            self.act_lang_auto.setChecked(True)

        self.help_menu = menu_bar.addMenu("")
        self.act_manual = QAction(QIcon.fromTheme("help-contents"), "", self)
        self.act_manual.setShortcut(QKeySequence("F1"))
        self.act_manual.triggered.connect(self._show_manual)
        self.help_menu.addAction(self.act_manual)
        self.help_menu.addSeparator()
        self.act_about = QAction(QIcon.fromTheme("help-about"), "", self)
        self.act_about.triggered.connect(self._show_about)
        self.help_menu.addAction(self.act_about)

    def _change_language(self, setting: str) -> None:
        set_language(setting)
        self._retranslate_ui()
        self.status_bar.showMessage(tr("status_ready"))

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
        self.title_label = QLabel()
        f = QFont()
        f.setPointSize(14)
        f.setBold(True)
        self.title_label.setFont(f)
        self.subtitle_label = QLabel()
        self.subtitle_label.setStyleSheet("opacity: 0.8;")
        title_box.addWidget(self.title_label)
        title_box.addWidget(self.subtitle_label)
        header_row.addLayout(title_box, 1)

        self.btn_refresh = QPushButton()
        self.btn_refresh.setIcon(QIcon.fromTheme("view-refresh"))
        self.btn_refresh.clicked.connect(self.start_scan)
        header_row.addWidget(self.btn_refresh)
        root.addLayout(header_row)

        # État matériel / outils
        self.usb_label = QLabel()
        self.usb_label.setWordWrap(True)
        self.tools_label = QLabel()
        self.tools_label.setStyleSheet("font-size: 11px; opacity: 0.8;")
        root.addWidget(self.usb_label)
        root.addWidget(self.tools_label)

        # Liste des boîtiers détectés
        self.list_group = QGroupBox()
        list_layout = QVBoxLayout(self.list_group)
        self.device_list = QListWidget()
        self.device_list.setAlternatingRowColors(True)
        self.device_list.currentRowChanged.connect(self._on_selection_changed)
        list_layout.addWidget(self.device_list)

        # Saisie IP manuelle (réseaux entreprise où mDNS est bloqué)
        manual_row = QHBoxLayout()
        self.manual_ip_label = QLabel()
        manual_row.addWidget(self.manual_ip_label)
        self.ip_input = QLineEdit()
        self.ip_input.textChanged.connect(lambda _: self._update_buttons(self._selected_device()))
        manual_row.addWidget(self.ip_input, 1)
        self.btn_add_ip = QPushButton()
        self.btn_add_ip.clicked.connect(self._add_manual_ip)
        manual_row.addWidget(self.btn_add_ip)
        list_layout.addLayout(manual_row)
        root.addWidget(self.list_group, 1)

        # Détails sélection
        self.detail_label = QLabel()
        self.detail_label.setWordWrap(True)
        root.addWidget(self.detail_label)

        # Boutons d'action
        self.actions_group = QGroupBox()
        actions_layout = QVBoxLayout(self.actions_group)

        row1 = QHBoxLayout()
        self.btn_cast = QPushButton()
        self.btn_cast.setIcon(QIcon.fromTheme("google-chrome"))
        self.btn_cast.setMinimumHeight(36)
        self.btn_cast.clicked.connect(self._on_google_cast)
        row1.addWidget(self.btn_cast)

        self.btn_miracast = QPushButton()
        self.btn_miracast.setIcon(QIcon.fromTheme("network-wireless"))
        self.btn_miracast.setMinimumHeight(36)
        self.btn_miracast.clicked.connect(self._on_miracast)
        row1.addWidget(self.btn_miracast)
        actions_layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.btn_web = QPushButton()
        self.btn_web.setIcon(QIcon.fromTheme("applications-internet"))
        self.btn_web.clicked.connect(self._on_open_web)
        row2.addWidget(self.btn_web)

        self.btn_wifi = QPushButton()
        self.btn_wifi.setIcon(QIcon.fromTheme("network-wireless-signal-good"))
        self.btn_wifi.clicked.connect(self._on_connect_wifi)
        self.btn_wifi.setEnabled(False)
        row2.addWidget(self.btn_wifi)

        self.btn_wl_present = QPushButton()
        self.btn_wl_present.setIcon(QIcon.fromTheme("video-display"))
        self.btn_wl_present.clicked.connect(self._on_wl_present)
        row2.addWidget(self.btn_wl_present)
        actions_layout.addLayout(row2)

        root.addWidget(self.actions_group)

        # Note de compatibilité
        self.note_label = QLabel()
        self.note_label.setWordWrap(True)
        self.note_label.setStyleSheet("font-size: 11px; opacity: 0.75;")
        root.addWidget(self.note_label)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(tr("status_ready"))

    def _update_tools_label(self) -> None:
        tools_ok = []
        for tool, label in (
            ("avahi-browse", "mDNS"),
            ("google-chrome", "Chrome"),
            ("gnome-network-displays", "Miracast"),
            ("wl-present", "wl-present"),
        ):
            mark = tr("tool_ok") if tool_available(tool) else tr("tool_missing")
            tools_ok.append(f"{label} : {mark}")
        self.tools_label.setText(tr("tools_prefix", items="  |  ".join(tools_ok)))

    def _update_usb_label(self) -> None:
        if self._last_usb is None:
            self.usb_label.setText(tr("usb_checking"))
            return
        usb_found, usb_msg = self._last_usb
        if usb_found:
            self.usb_label.setText(tr("usb_found", msg=usb_msg))
        else:
            self.usb_label.setText(tr("usb_status", msg=usb_msg))

    def _retranslate_ui(self) -> None:
        self.setWindowTitle(tr("window_title"))

        self.file_menu.setTitle(tr("menu_file"))
        self.act_refresh.setText(tr("menu_refresh"))
        self.act_quit.setText(tr("menu_quit"))

        self.lang_menu.setTitle(tr("menu_language"))
        os_lang = detect_os_language()
        self.act_lang_auto.setText(tr("menu_language_auto", lang=os_lang.upper()))

        self.help_menu.setTitle(tr("menu_help"))
        self.act_manual.setText(tr("menu_manual"))
        self.act_about.setText(tr("menu_about"))

        self.title_label.setText(tr("header_title"))
        self.subtitle_label.setText(tr("header_subtitle"))
        self.btn_refresh.setText(tr("btn_refresh"))

        self._update_usb_label()
        self._update_tools_label()

        self.list_group.setTitle(tr("group_devices"))
        self.manual_ip_label.setText(tr("lbl_manual_ip"))
        self.ip_input.setPlaceholderText(tr("placeholder_manual_ip"))
        self.btn_add_ip.setText(tr("btn_use_ip"))

        self.actions_group.setTitle(tr("group_modes"))
        self.btn_cast.setText(tr("btn_cast"))
        self.btn_miracast.setText(tr("btn_miracast"))
        self.btn_web.setText(tr("btn_web"))
        self.btn_wifi.setText(tr("btn_wifi"))
        self.btn_wl_present.setText(tr("btn_wl_present"))

        self.note_label.setText(tr("note_tip"))

        if not self._devices and self.device_list.count() == 1:
            item = self.device_list.item(0)
            if item is not None and item.data(Qt.ItemDataRole.UserRole) is None:
                item.setText(tr("no_devices"))

        self._update_buttons(self._selected_device())

    def start_scan(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        self.btn_refresh.setEnabled(False)
        self.status_bar.showMessage(tr("status_scanning"))
        self._worker = ScanWorker(self)
        self._worker.finished_scan.connect(self._on_scan_finished)
        self._worker.start()

    def _on_scan_finished(self, devices: List[ClickShareDevice], usb_found: bool, usb_msg: str) -> None:
        self.btn_refresh.setEnabled(True)
        self._last_usb = (usb_found, usb_msg)
        self._update_usb_label()

        self._devices = devices
        self.device_list.clear()

        if not devices:
            placeholder = QListWidgetItem(tr("no_devices"))
            placeholder.setFlags(Qt.ItemFlag.NoItemFlags)
            self.device_list.addItem(placeholder)
            self.status_bar.showMessage(tr("status_scan_none"))
            self._update_buttons(None)
            return

        for dev in devices:
            target = dev.ip or dev.ssid or "—"
            text = f"{dev.name}  [{dev.series}]  —  {target}  ({dev.display_protocols})"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, dev)
            self.device_list.addItem(item)

        self.device_list.setCurrentRow(0)
        self.status_bar.showMessage(tr("status_scan_count", count=len(devices)))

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
            self.detail_label.setText(tr("detail_default"))
            self.btn_wifi.setEnabled(False)
            self.btn_web.setEnabled(bool(self.ip_input.text().strip()))
            return

        info_parts = [f"<b>{dev.name}</b> — {dev.series}"]
        if dev.ip:
            info_parts.append(tr("detail_ip", ip=dev.ip))
        if dev.ssid:
            info_parts.append(tr("detail_wifi", ssid=dev.ssid))
        if dev.protocols:
            info_parts.append(tr("detail_protocols", protocols=dev.display_protocols))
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
            model=tr("manual_model"),
            series="ClickShare",
            protocols={"Google Cast", "Web"},
            source="manual",
            details=tr("manual_added_detail"),
        )
        self._devices.insert(0, dev)
        item = QListWidgetItem(f"{dev.name}  [{dev.series}]  —  {dev.ip}  ({dev.display_protocols})")
        item.setData(Qt.ItemDataRole.UserRole, dev)
        self.device_list.insertItem(0, item)
        self.device_list.setCurrentRow(0)
        self.status_bar.showMessage(tr("status_manual_added", ip=ip))

    def _show_result(self, ok: bool, msg: str, title: str = __app_name__) -> None:
        self.status_bar.showMessage(msg)
        if not ok:
            QMessageBox.warning(self, title, msg)

    def _on_google_cast(self) -> None:
        dev = self._selected_device()
        ip = (dev.ip if dev else "") or self.ip_input.text().strip()
        ok, msg = launch_google_cast_chrome(ip)
        self._show_result(ok, msg, tr("dlg_cast_title"))
        if ok:
            QMessageBox.information(self, tr("dlg_cast_title"), msg)

    def _on_miracast(self) -> None:
        ok, msg = launch_miracast()
        self._show_result(ok, msg, tr("dlg_miracast_title"))

    def _on_wl_present(self) -> None:
        ok, msg = launch_wl_present()
        self._show_result(ok, msg, tr("dlg_wl_title"))

    def _on_open_web(self) -> None:
        dev = self._selected_device()
        ip = (dev.ip if dev else "") or self.ip_input.text().strip()
        ok, msg = open_web_interface(ip, https=False)
        self._show_result(ok, msg, tr("dlg_web_title"))

    def _on_connect_wifi(self) -> None:
        dev = self._selected_device()
        if dev is None or not dev.ssid:
            return
        ok, msg = connect_clickshare_wifi(dev.ssid)
        self._show_result(ok, msg, tr("dlg_wifi_title"))

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(5000)
        super().closeEvent(event)


def main() -> int:
    init_language()
    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setDesktopFileName("clickshare-lxqt")
    icon = QIcon.fromTheme("clickshare-lxqt")
    if not icon.isNull():
        app.setWindowIcon(icon)
    win = ClickShareWindow()
    win.show()
    return app.exec()
