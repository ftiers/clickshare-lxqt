"""Internationalisation (i18n) pour ClickShare LXQt.

Détecte automatiquement la langue du système (OS) par défaut, avec possibilité
de choisir une langue manuellement depuis le menu (persisté dans ~/.config).
"""

from __future__ import annotations

import json
import locale
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple


CONFIG_DIR = Path.home() / ".config" / "clickshare-lxqt"
CONFIG_FILE = CONFIG_DIR / "config.json"

SUPPORTED_LANGUAGES: List[Tuple[str, str]] = [
    ("fr", "Français"),
    ("en", "English"),
    ("es", "Español"),
    ("de", "Deutsch"),
    ("it", "Italiano"),
    ("nl", "Nederlands"),
    ("pt", "Português"),
]

SUPPORTED_CODES = {code for code, _ in SUPPORTED_LANGUAGES}
FALLBACK_LANGUAGE = "en"

_current_setting: str = "auto"  # "auto" or one of SUPPORTED_CODES
_active_language: str = FALLBACK_LANGUAGE


def _normalize_locale(raw: str) -> Optional[str]:
    """Extrait le code langue ISO 639-1 (2 lettres) s'il est supporté."""
    if not raw:
        return None
    low = raw.strip().lower()
    if low in ("c", "posix"):
        return None
    for sep in (".", "@", "_", "-", ":"):
        if sep in low:
            low = low.split(sep, 1)[0]
    if low in SUPPORTED_CODES:
        return low
    return None


def detect_os_language() -> str:
    """Détecte la langue de l'OS à partir de l'environnement et de Qt/locale."""
    # 1. Variables d'environnement POSIX standard
    saw_explicit_env = False
    for var in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        val = os.environ.get(var, "")
        if not val:
            continue
        low = val.strip().lower()
        if low in ("c", "posix"):
            continue
        saw_explicit_env = True
        # LANGUAGE peut contenir une liste séparée par ':' (ex. "fr:en")
        for part in val.split(":"):
            code = _normalize_locale(part)
            if code:
                return code

    # Si une locale explicite était définie mais non supportée, fallback propre vers en
    if saw_explicit_env:
        return FALLBACK_LANGUAGE

    # 2. Locale Python
    try:
        loc = locale.getlocale()[0]
        if loc:
            code = _normalize_locale(loc)
            if code:
                return code
    except Exception:
        pass

    # 3. Locale Qt si PyQt6 est disponible
    try:
        from PyQt6.QtCore import QLocale

        code = _normalize_locale(QLocale.system().name())
        if code:
            return code
    except Exception:
        pass

    return FALLBACK_LANGUAGE


def _load_saved_setting() -> str:
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            lang = str(data.get("language", "auto")).strip().lower()
            if lang == "auto" or lang in SUPPORTED_CODES:
                return lang
    except Exception:
        pass
    return "auto"


def _save_setting(setting: str) -> None:
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        data = {}
        if CONFIG_FILE.exists():
            try:
                data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            except Exception:
                data = {}
        data["language"] = setting
        CONFIG_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except Exception:
        pass


def init_language() -> str:
    """Initialise la langue active depuis la configuration ou l'OS."""
    global _current_setting, _active_language
    _current_setting = _load_saved_setting()
    if _current_setting == "auto":
        _active_language = detect_os_language()
    else:
        _active_language = _current_setting
    return _active_language


def get_language() -> str:
    """Retourne le code de la langue effectivement active."""
    return _active_language


def get_language_setting() -> str:
    """Retourne la préférence sauvegardée ('auto' ou code langue)."""
    return _current_setting


def set_language(setting: str) -> str:
    """Change la langue ('auto' ou code supporté) et la sauvegarde."""
    global _current_setting, _active_language
    norm = setting.strip().lower()
    if norm != "auto" and norm not in SUPPORTED_CODES:
        norm = "auto"
    _current_setting = norm
    _active_language = detect_os_language() if norm == "auto" else norm
    _save_setting(norm)
    return _active_language


def tr(key: str, **kwargs: object) -> str:
    """Retourne la chaîne traduite pour la langue active."""
    table = TRANSLATIONS.get(_active_language) or TRANSLATIONS[FALLBACK_LANGUAGE]
    text = table.get(key)
    if text is None:
        text = TRANSLATIONS[FALLBACK_LANGUAGE].get(key)
    if text is None:
        text = TRANSLATIONS["fr"].get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def get_manual_html(app_name: str, repo_url: str) -> str:
    """Retourne le manuel d'utilisation HTML dans la langue active."""
    return (
        f"<h2>{tr('manual_h2', app=app_name)}</h2>"
        f"<p>{tr('manual_intro')}</p>"
        f"<h3>{tr('manual_s1_title')}</h3>"
        f"<ul>"
        f"  <li>{tr('manual_s1_scan')}"
        f"    <ul>"
        f"      <li>{tr('manual_s1_mdns')}</li>"
        f"      <li>{tr('manual_s1_wifi')}</li>"
        f"      <li>{tr('manual_s1_usb')}</li>"
        f"    </ul>"
        f"  </li>"
        f"  <li>{tr('manual_s1_manual_ip')}</li>"
        f"</ul>"
        f"<h3>{tr('manual_s2_title')}</h3>"
        f"<ul>"
        f"  <li>{tr('manual_s2_cast')}</li>"
        f"  <li>{tr('manual_s2_miracast')}</li>"
        f"  <li>{tr('manual_s2_web')}</li>"
        f"  <li>{tr('manual_s2_wifi')}</li>"
        f"  <li>{tr('manual_s2_wl')}</li>"
        f"</ul>"
        f"<h3>{tr('manual_s3_title')}</h3>"
        f"<table border=\"1\" cellspacing=\"0\" cellpadding=\"4\">"
        f"  <tr><th>{tr('manual_tbl_series')}</th><th>Google Cast</th><th>Miracast</th><th>Wi-Fi / Web</th></tr>"
        f"  <tr><td><b>C-5 / C-10</b></td><td>{tr('yes')}</td><td>{tr('yes')}</td><td>{tr('yes')}</td></tr>"
        f"  <tr><td><b>CX-20 / CX-30 / CX-50</b></td><td>{tr('yes')}</td><td>{tr('yes')}</td><td>{tr('yes')}</td></tr>"
        f"  <tr><td><b>CB Core / CB Pro</b></td><td>{tr('yes')}</td><td>{tr('yes')}</td><td>{tr('yes')}</td></tr>"
        f"  <tr><td><b>CSE-200 / CSE-800</b></td><td>{tr('compat_fw')}</td><td>{tr('compat_cfg')}</td><td>{tr('yes')}</td></tr>"
        f"  <tr><td><b>CS-100</b></td><td>{tr('no')}</td><td>{tr('no')}</td><td>{tr('compat_web_only')}</td></tr>"
        f"</table>"
        f"<h3>{tr('manual_s4_title')}</h3>"
        f"<ul>"
        f"  <li>{tr('manual_s4_prop')}</li>"
        f"  <li>{tr('manual_s4_it')}</li>"
        f"  <li>{tr('manual_s4_ssl')}</li>"
        f"</ul>"
        f"<p>{tr('manual_docs')} <a href=\"{repo_url}\">{repo_url}</a></p>"
    )


TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "fr": {
        "window_title": "ClickShare LXQt — Projection sans fil",
        "menu_file": "&Fichier",
        "menu_refresh": "&Actualiser",
        "menu_quit": "&Quitter",
        "menu_language": "&Langue",
        "menu_language_auto": "Langue du système ({lang})",
        "menu_help": "&Aide",
        "menu_manual": "&Manuel d'utilisation…",
        "menu_about": "À &propos…",
        "header_title": "Projection Barco ClickShare",
        "header_subtitle": "Compatible séries C / CX / CB / CSE / CS via Google Cast, Miracast, Wi-Fi & interface Web",
        "btn_refresh": "Actualiser",
        "usb_checking": "USB ClickShare : vérification…",
        "usb_found": "Bouton ClickShare USB détecté : {msg}",
        "usb_status": "USB ClickShare : {msg}",
        "usb_unavailable": "lsusb indisponible",
        "usb_error": "Erreur lors de la vérification USB",
        "usb_none": "Aucun bouton ClickShare USB détecté",
        "tools_prefix": "Outils — {items}",
        "tool_ok": "OK",
        "tool_missing": "absent",
        "group_devices": "Boîtiers ClickShare / Récepteurs détectés",
        "no_devices": "Aucun boîtier détecté automatiquement. Utilisez l'IP manuelle, Chrome Cast ou Miracast.",
        "lbl_manual_ip": "IP manuelle :",
        "placeholder_manual_ip": "ex. 192.168.10.25 (si mDNS est bloqué)",
        "btn_use_ip": "Utiliser cette IP",
        "detail_default": "Sélectionnez un boîtier ou saisissez son adresse IP.",
        "detail_ip": "IP : {ip}",
        "detail_wifi": "Wi-Fi : {ssid}",
        "detail_protocols": "Protocoles : {protocols}",
        "group_modes": "Modes de projection",
        "btn_cast": "Projeter via Google Cast (Chrome)",
        "btn_miracast": "Projeter via Miracast (Wi-Fi Direct)",
        "btn_web": "Ouvrir l'interface Web du boîtier",
        "btn_wifi": "Se connecter au Wi-Fi ClickShare",
        "btn_wl_present": "Recopie Wayland (wl-present)",
        "note_tip": (
            "Astuce : le protocole natif Barco étant propriétaire et chiffré, "
            "Google Cast (Chrome) est la méthode recommandée pour C / CX / CB / CSE, "
            "et Miracast / Wi-Fi pour les boîtiers compatibles Wi-Fi Direct (dont CS / CSE)."
        ),
        "status_ready": "Prêt",
        "status_scanning": "Recherche des boîtiers ClickShare (mDNS, Wi-Fi, USB)…",
        "status_scan_none": "Scan terminé : aucun boîtier détecté.",
        "status_scan_count": "Scan terminé : {count} appareil(s) détecté(s).",
        "status_manual_added": "Boîtier manuel ajouté : {ip}",
        "manual_model": "Manuel",
        "manual_added_detail": "Ajouté manuellement",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Interface Web",
        "dlg_wifi_title": "Connexion Wi-Fi ClickShare",
        "dlg_manual_title": "Manuel d'utilisation — {app}",
        "dlg_about_title": "À propos de {app}",
        "about_desc": "Client natif LXQt (PyQt6) pour la projection vers Barco ClickShare.",
        "about_version": "<b>Version :</b>",
        "about_build": "<b>Build / Commit :</b>",
        "about_author": "<b>Développeur :</b>",
        "about_repo": "<b>Dépôt Git :</b>",
        "about_license": "<b>Licence :</b>",
        "about_runtime": "<b>Python / Qt :</b>",
        "about_system": "<b>Système :</b>",
        "about_session": "<b>Session :</b>",
        "unknown": "inconnu",
        "unknown_f": "inconnue",
        # Actions
        "err_no_chrome": "Google Chrome / Chromium introuvable.",
        "err_launch_chrome": "Impossible de lancer Chrome : {exc}",
        "ok_chrome": (
            "Chrome ouvert : cliquez sur ⋮ → « Caster, enregistrer et partager » → « Caster… » "
            "puis choisissez l'écran ClickShare (Source : « Caster l'écran »)."
        ),
        "err_no_miracast": "gnome-network-displays n'est pas installé.",
        "err_launch_miracast": "Impossible de lancer gnome-network-displays : {exc}",
        "ok_miracast": "gnome-network-displays lancé — sélectionnez le boîtier ClickShare dans la liste Miracast.",
        "err_no_wl": "wl-present n'est pas installé.",
        "err_launch_wl": "Impossible de lancer wl-present : {exc}",
        "ok_wl": "wl-present lancé : cliquez sur l'écran à dupliquer.",
        "err_no_ip": "Aucune adresse IP renseignée.",
        "err_open_web": "Impossible d'ouvrir {url} : {exc}",
        "ok_open_web": "Ouverture de {url} dans le navigateur.",
        "err_no_nmcli": "nmcli n'est pas installé.",
        "err_wifi_timeout": "Délai dépassé lors de la connexion à « {ssid} ».",
        "err_wifi_nmcli": "Erreur nmcli : {exc}",
        "ok_wifi": "Connecté au Wi-Fi « {ssid} ».",
        "err_wifi_refused": "Connexion refusée.",
        "err_wifi_failed": "Échec de connexion à « {ssid} » : {msg}",
        # Discovery
        "model_unknown": "Inconnu",
        "model_cast_receiver": "Récepteur Cast",
        "model_wifi_ap": "Point d'accès ClickShare",
        "series_cb": "Série CB (Bar)",
        "series_cx": "Série CX (Conférence)",
        "series_c": "Série C (Présentation)",
        "series_cse": "Série CSE (Enterprise)",
        "series_cs": "Série CS (Classique)",
        "series_cast": "Appareil Cast / Écran",
        "wifi_signal": "Signal {signal}% — Sécurité : {security}",
        "wifi_open": "ouverte",
        # Manual HTML
        "manual_h2": "Manuel d'utilisation — {app}",
        "manual_intro": (
            "Cette application permet de découvrir et de projeter votre écran Linux vers un boîtier "
            "<b>Barco ClickShare</b> (séries C, CX, CB, CSE et CS) en s'appuyant sur les protocoles "
            "standards pris en charge sous Linux."
        ),
        "manual_s1_title": "1. Découverte des boîtiers",
        "manual_s1_scan": "Au lancement (et via <b>Actualiser</b> / <code>F5</code>), l'application recherche automatiquement :",
        "manual_s1_mdns": "les services <b>mDNS / Avahi</b> (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "les réseaux Wi-Fi <code>ClickShare-*</code> à proximité (via <code>nmcli</code>),",
        "manual_s1_usb": "un éventuel <b>bouton USB ClickShare</b> branché (via <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>IP manuelle :</b> sur un réseau d'entreprise qui bloque le multicast mDNS, saisissez l'IP affichée sur l'écran de la salle puis cliquez sur <b>Utiliser cette IP</b>.",
        "manual_s2_title": "2. Modes de projection",
        "manual_s2_cast": "<b>Google Cast (Chrome) — recommandé :</b> ouvre Google Chrome. Cliquez sur <b>⋮ → Caster, enregistrer et partager → Caster…</b>, choisissez <b>Source : Caster l'écran</b>, puis sélectionnez le boîtier ClickShare.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct) :</b> lance <code>gnome-network-displays</code>. Sélectionnez l'écran sans fil de la salle dans la liste.",
        "manual_s2_web": "<b>Interface Web du boîtier :</b> ouvre <code>http://&lt;ip&gt;</code> dans votre navigateur par défaut.",
        "manual_s2_wifi": "<b>Wi-Fi ClickShare :</b> se connecte au point d'accès <code>ClickShare-*</code> sélectionné (utile pour les séries CS / CSE).",
        "manual_s2_wl": "<b>Recopie Wayland (<code>wl-present</code>) :</b> duplique un écran ou une zone vers un moniteur/projecteur secondaire sous <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Compatibilité par série",
        "manual_tbl_series": "Série",
        "yes": "Oui",
        "no": "Non",
        "compat_fw": "Selon firmware",
        "compat_cfg": "Selon config",
        "compat_web_only": "Découverte / Web",
        "manual_s4_title": "4. Limites connues",
        "manual_s4_prop": "Le protocole natif Barco ClickShare et l'appairage du bouton USB sont <b>propriétaires et chiffrés</b>.",
        "manual_s4_it": "Google Cast et Miracast doivent être activés sur le boîtier par l'administrateur IT.",
        "manual_s4_ssl": "En cas d'erreur de certificat Web, essayez <code>https://&lt;ip&gt;</code> dans votre navigateur.",
        "manual_docs": "Documentation complète :",
    },
    "en": {
        "window_title": "ClickShare LXQt — Wireless Projection",
        "menu_file": "&File",
        "menu_refresh": "&Refresh",
        "menu_quit": "&Quit",
        "menu_language": "&Language",
        "menu_language_auto": "System language ({lang})",
        "menu_help": "&Help",
        "menu_manual": "User &Manual…",
        "menu_about": "&About…",
        "header_title": "Barco ClickShare Projection",
        "header_subtitle": "Compatible with C / CX / CB / CSE / CS series via Google Cast, Miracast, Wi-Fi & Web UI",
        "btn_refresh": "Refresh",
        "usb_checking": "ClickShare USB: checking…",
        "usb_found": "ClickShare USB button detected: {msg}",
        "usb_status": "ClickShare USB: {msg}",
        "usb_unavailable": "lsusb unavailable",
        "usb_error": "Error while checking USB",
        "usb_none": "No ClickShare USB button detected",
        "tools_prefix": "Tools — {items}",
        "tool_ok": "OK",
        "tool_missing": "missing",
        "group_devices": "Detected ClickShare Base Units / Receivers",
        "no_devices": "No device detected automatically. Use manual IP, Chrome Cast, or Miracast.",
        "lbl_manual_ip": "Manual IP:",
        "placeholder_manual_ip": "e.g. 192.168.10.25 (if mDNS is blocked)",
        "btn_use_ip": "Use this IP",
        "detail_default": "Select a base unit or enter its IP address.",
        "detail_ip": "IP: {ip}",
        "detail_wifi": "Wi-Fi: {ssid}",
        "detail_protocols": "Protocols: {protocols}",
        "group_modes": "Projection Modes",
        "btn_cast": "Cast via Google Cast (Chrome)",
        "btn_miracast": "Cast via Miracast (Wi-Fi Direct)",
        "btn_web": "Open Base Unit Web Interface",
        "btn_wifi": "Connect to ClickShare Wi-Fi",
        "btn_wl_present": "Wayland Mirror (wl-present)",
        "note_tip": (
            "Tip: Because Barco's native protocol is proprietary and encrypted, "
            "Google Cast (Chrome) is recommended for C / CX / CB / CSE, "
            "and Miracast / Wi-Fi for Wi-Fi Direct capable units (including CS / CSE)."
        ),
        "status_ready": "Ready",
        "status_scanning": "Scanning for ClickShare devices (mDNS, Wi-Fi, USB)…",
        "status_scan_none": "Scan finished: no device detected.",
        "status_scan_count": "Scan finished: {count} device(s) detected.",
        "status_manual_added": "Manual device added: {ip}",
        "manual_model": "Manual",
        "manual_added_detail": "Added manually",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Web Interface",
        "dlg_wifi_title": "ClickShare Wi-Fi Connection",
        "dlg_manual_title": "User Manual — {app}",
        "dlg_about_title": "About {app}",
        "about_desc": "Native LXQt (PyQt6) client for projecting to Barco ClickShare.",
        "about_version": "<b>Version:</b>",
        "about_build": "<b>Build / Commit:</b>",
        "about_author": "<b>Developer:</b>",
        "about_repo": "<b>Git Repository:</b>",
        "about_license": "<b>License:</b>",
        "about_runtime": "<b>Python / Qt:</b>",
        "about_system": "<b>System:</b>",
        "about_session": "<b>Session:</b>",
        "unknown": "unknown",
        "unknown_f": "unknown",
        # Actions
        "err_no_chrome": "Google Chrome / Chromium not found.",
        "err_launch_chrome": "Unable to launch Chrome: {exc}",
        "ok_chrome": (
            "Chrome opened: click ⋮ → “Cast, save, and share” → “Cast…” "
            "then choose the ClickShare screen (Source: “Cast screen”)."
        ),
        "err_no_miracast": "gnome-network-displays is not installed.",
        "err_launch_miracast": "Unable to launch gnome-network-displays: {exc}",
        "ok_miracast": "gnome-network-displays launched — select the ClickShare unit in the Miracast list.",
        "err_no_wl": "wl-present is not installed.",
        "err_launch_wl": "Unable to launch wl-present: {exc}",
        "ok_wl": "wl-present launched: click the output to mirror.",
        "err_no_ip": "No IP address provided.",
        "err_open_web": "Unable to open {url}: {exc}",
        "ok_open_web": "Opening {url} in your browser.",
        "err_no_nmcli": "nmcli is not installed.",
        "err_wifi_timeout": "Connection timed out for “{ssid}”.",
        "err_wifi_nmcli": "nmcli error: {exc}",
        "ok_wifi": "Connected to Wi-Fi “{ssid}”.",
        "err_wifi_refused": "Connection refused.",
        "err_wifi_failed": "Failed to connect to “{ssid}”: {msg}",
        # Discovery
        "model_unknown": "Unknown",
        "model_cast_receiver": "Cast Receiver",
        "model_wifi_ap": "ClickShare Access Point",
        "series_cb": "CB Series (Bar)",
        "series_cx": "CX Series (Conference)",
        "series_c": "C Series (Presentation)",
        "series_cse": "CSE Series (Enterprise)",
        "series_cs": "CS Series (Classic)",
        "series_cast": "Cast / Display Device",
        "wifi_signal": "Signal {signal}% — Security: {security}",
        "wifi_open": "open",
        # Manual HTML
        "manual_h2": "User Manual — {app}",
        "manual_intro": (
            "This application discovers and casts your Linux screen to a <b>Barco ClickShare</b> "
            "base unit (C, CX, CB, CSE, and CS series) using standard protocols supported on Linux."
        ),
        "manual_s1_title": "1. Device Discovery",
        "manual_s1_scan": "On startup (and via <b>Refresh</b> / <code>F5</code>), the app automatically scans for:",
        "manual_s1_mdns": "<b>mDNS / Avahi</b> services (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "nearby <code>ClickShare-*</code> Wi-Fi networks (via <code>nmcli</code>),",
        "manual_s1_usb": "a plugged-in <b>ClickShare USB button</b> (via <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>Manual IP:</b> on corporate networks blocking mDNS multicast, enter the IP shown on the room display and click <b>Use this IP</b>.",
        "manual_s2_title": "2. Projection Modes",
        "manual_s2_cast": "<b>Google Cast (Chrome) — recommended:</b> opens Google Chrome. Click <b>⋮ → Cast, save, and share → Cast…</b>, pick <b>Source: Cast screen</b>, then select the ClickShare unit.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct):</b> launches <code>gnome-network-displays</code>. Select the room wireless display from the list.",
        "manual_s2_web": "<b>Base Unit Web Interface:</b> opens <code>http://&lt;ip&gt;</code> in your default browser.",
        "manual_s2_wifi": "<b>ClickShare Wi-Fi:</b> connects to the selected <code>ClickShare-*</code> access point (useful for CS / CSE series).",
        "manual_s2_wl": "<b>Wayland Mirror (<code>wl-present</code>):</b> mirrors an output or region to a secondary monitor/projector under <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Series Compatibility",
        "manual_tbl_series": "Series",
        "yes": "Yes",
        "no": "No",
        "compat_fw": "Firmware-dependent",
        "compat_cfg": "Config-dependent",
        "compat_web_only": "Discovery / Web",
        "manual_s4_title": "4. Known Limitations",
        "manual_s4_prop": "Barco's native ClickShare protocol and USB button pairing are <b>proprietary and encrypted</b>.",
        "manual_s4_it": "Google Cast and Miracast must be enabled on the base unit by your IT administrator.",
        "manual_s4_ssl": "If you get a Web certificate error, try <code>https://&lt;ip&gt;</code> in your browser.",
        "manual_docs": "Full documentation:",
    },
    "es": {
        "window_title": "ClickShare LXQt — Proyección inalámbrica",
        "menu_file": "&Archivo",
        "menu_refresh": "&Actualizar",
        "menu_quit": "&Salir",
        "menu_language": "&Idioma",
        "menu_language_auto": "Idioma del sistema ({lang})",
        "menu_help": "A&yuda",
        "menu_manual": "&Manual de usuario…",
        "menu_about": "&Acerca de…",
        "header_title": "Proyección Barco ClickShare",
        "header_subtitle": "Compatible con series C / CX / CB / CSE / CS mediante Google Cast, Miracast, Wi-Fi e interfaz Web",
        "btn_refresh": "Actualizar",
        "usb_checking": "USB ClickShare: comprobando…",
        "usb_found": "Botón USB ClickShare detectado: {msg}",
        "usb_status": "USB ClickShare: {msg}",
        "usb_unavailable": "lsusb no disponible",
        "usb_error": "Error al comprobar USB",
        "usb_none": "Ningún botón USB ClickShare detectado",
        "tools_prefix": "Herramientas — {items}",
        "tool_ok": "OK",
        "tool_missing": "ausente",
        "group_devices": "Unidades ClickShare / Receptores detectados",
        "no_devices": "No se detectó ningún dispositivo automáticamente. Use IP manual, Chrome Cast o Miracast.",
        "lbl_manual_ip": "IP manual:",
        "placeholder_manual_ip": "p. ej. 192.168.10.25 (si mDNS está bloqueado)",
        "btn_use_ip": "Usar esta IP",
        "detail_default": "Seleccione un dispositivo o introduzca su dirección IP.",
        "detail_ip": "IP: {ip}",
        "detail_wifi": "Wi-Fi: {ssid}",
        "detail_protocols": "Protocolos: {protocols}",
        "group_modes": "Modos de proyección",
        "btn_cast": "Proyectar vía Google Cast (Chrome)",
        "btn_miracast": "Proyectar vía Miracast (Wi-Fi Direct)",
        "btn_web": "Abrir interfaz Web del equipo",
        "btn_wifi": "Conectar al Wi-Fi ClickShare",
        "btn_wl_present": "Espejo Wayland (wl-present)",
        "note_tip": (
            "Consejo: el protocolo nativo de Barco es propietario y cifrado; "
            "Google Cast (Chrome) es el método recomendado para C / CX / CB / CSE, "
            "y Miracast / Wi-Fi para equipos compatibles con Wi-Fi Direct (incluidos CS / CSE)."
        ),
        "status_ready": "Listo",
        "status_scanning": "Buscando equipos ClickShare (mDNS, Wi-Fi, USB)…",
        "status_scan_none": "Escaneo finalizado: no se detectó ningún equipo.",
        "status_scan_count": "Escaneo finalizado: {count} dispositivo(s) detectado(s).",
        "status_manual_added": "Equipo manual añadido: {ip}",
        "manual_model": "Manual",
        "manual_added_detail": "Añadido manualmente",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Interfaz Web",
        "dlg_wifi_title": "Conexión Wi-Fi ClickShare",
        "dlg_manual_title": "Manual de usuario — {app}",
        "dlg_about_title": "Acerca de {app}",
        "about_desc": "Cliente nativo LXQt (PyQt6) para proyectar en Barco ClickShare.",
        "about_version": "<b>Versión:</b>",
        "about_build": "<b>Build / Commit:</b>",
        "about_author": "<b>Desarrollador:</b>",
        "about_repo": "<b>Repositorio Git:</b>",
        "about_license": "<b>Licencia:</b>",
        "about_runtime": "<b>Python / Qt:</b>",
        "about_system": "<b>Sistema:</b>",
        "about_session": "<b>Sesión:</b>",
        "unknown": "desconocido",
        "unknown_f": "desconocida",
        "err_no_chrome": "No se encontró Google Chrome / Chromium.",
        "err_launch_chrome": "No se pudo iniciar Chrome: {exc}",
        "ok_chrome": (
            "Chrome abierto: haga clic en ⋮ → «Enviar, guardar y compartir» → «Enviar…» "
            "y seleccione la pantalla ClickShare (Fuente: «Enviar pantalla»)."
        ),
        "err_no_miracast": "gnome-network-displays no está instalado.",
        "err_launch_miracast": "No se pudo iniciar gnome-network-displays: {exc}",
        "ok_miracast": "gnome-network-displays iniciado — seleccione el equipo ClickShare en la lista Miracast.",
        "err_no_wl": "wl-present no está instalado.",
        "err_launch_wl": "No se pudo iniciar wl-present: {exc}",
        "ok_wl": "wl-present iniciado: haga clic en la pantalla a duplicar.",
        "err_no_ip": "No se introdujo ninguna dirección IP.",
        "err_open_web": "No se pudo abrir {url}: {exc}",
        "ok_open_web": "Abriendo {url} en el navegador.",
        "err_no_nmcli": "nmcli no está instalado.",
        "err_wifi_timeout": "Tiempo de espera agotado al conectar a «{ssid}».",
        "err_wifi_nmcli": "Error de nmcli: {exc}",
        "ok_wifi": "Conectado al Wi-Fi «{ssid}».",
        "err_wifi_refused": "Conexión rechazada.",
        "err_wifi_failed": "Error al conectar a «{ssid}»: {msg}",
        "model_unknown": "Desconocido",
        "model_cast_receiver": "Receptor Cast",
        "model_wifi_ap": "Punto de acceso ClickShare",
        "series_cb": "Serie CB (Bar)",
        "series_cx": "Serie CX (Conferencia)",
        "series_c": "Serie C (Presentación)",
        "series_cse": "Serie CSE (Enterprise)",
        "series_cs": "Serie CS (Clásica)",
        "series_cast": "Dispositivo Cast / Pantalla",
        "wifi_signal": "Señal {signal}% — Seguridad: {security}",
        "wifi_open": "abierta",
        "manual_h2": "Manual de usuario — {app}",
        "manual_intro": (
            "Esta aplicación permite descubrir y proyectar su pantalla Linux en un equipo "
            "<b>Barco ClickShare</b> (series C, CX, CB, CSE y CS) mediante protocolos estándar en Linux."
        ),
        "manual_s1_title": "1. Descubrimiento de equipos",
        "manual_s1_scan": "Al iniciar (y con <b>Actualizar</b> / <code>F5</code>), la aplicación busca automáticamente:",
        "manual_s1_mdns": "servicios <b>mDNS / Avahi</b> (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "redes Wi-Fi <code>ClickShare-*</code> cercanas (mediante <code>nmcli</code>),",
        "manual_s1_usb": "un posible <b>botón USB ClickShare</b> conectado (mediante <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>IP manual:</b> en redes corporativas que bloquean mDNS, introduzca la IP de la sala y pulse <b>Usar esta IP</b>.",
        "manual_s2_title": "2. Modos de proyección",
        "manual_s2_cast": "<b>Google Cast (Chrome) — recomendado:</b> abre Google Chrome. Haga clic en <b>⋮ → Enviar, guardar y compartir → Enviar…</b>, elija <b>Fuente: Enviar pantalla</b> y seleccione el equipo ClickShare.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct):</b> inicia <code>gnome-network-displays</code>. Seleccione la pantalla inalámbrica de la sala.",
        "manual_s2_web": "<b>Interfaz Web:</b> abre <code>http://&lt;ip&gt;</code> en el navegador predeterminado.",
        "manual_s2_wifi": "<b>Wi-Fi ClickShare:</b> conecta al punto de acceso <code>ClickShare-*</code> seleccionado (útil para CS / CSE).",
        "manual_s2_wl": "<b>Espejo Wayland (<code>wl-present</code>):</b> duplica una pantalla o zona en un monitor secundario bajo <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Compatibilidad por serie",
        "manual_tbl_series": "Serie",
        "yes": "Sí",
        "no": "No",
        "compat_fw": "Según firmware",
        "compat_cfg": "Según config.",
        "compat_web_only": "Descubrimiento / Web",
        "manual_s4_title": "4. Limitaciones conocidas",
        "manual_s4_prop": "El protocolo nativo Barco ClickShare y el emparejamiento del botón USB son <b>propietarios y cifrados</b>.",
        "manual_s4_it": "Google Cast y Miracast deben estar activados por el administrador de TI.",
        "manual_s4_ssl": "Si hay un error de certificado Web, pruebe <code>https://&lt;ip&gt;</code> en su navegador.",
        "manual_docs": "Documentación completa:",
    },
    "de": {
        "window_title": "ClickShare LXQt — Kabellose Projektion",
        "menu_file": "&Datei",
        "menu_refresh": "&Aktualisieren",
        "menu_quit": "&Beenden",
        "menu_language": "&Sprache",
        "menu_language_auto": "Systemsprache ({lang})",
        "menu_help": "&Hilfe",
        "menu_manual": "&Benutzerhandbuch…",
        "menu_about": "&Über…",
        "header_title": "Barco ClickShare Projektion",
        "header_subtitle": "Kompatibel mit C / CX / CB / CSE / CS über Google Cast, Miracast, WLAN & Web-UI",
        "btn_refresh": "Aktualisieren",
        "usb_checking": "ClickShare-USB: wird geprüft…",
        "usb_found": "ClickShare-USB-Button erkannt: {msg}",
        "usb_status": "ClickShare-USB: {msg}",
        "usb_unavailable": "lsusb nicht verfügbar",
        "usb_error": "Fehler bei der USB-Prüfung",
        "usb_none": "Kein ClickShare-USB-Button erkannt",
        "tools_prefix": "Werkzeuge — {items}",
        "tool_ok": "OK",
        "tool_missing": "fehlt",
        "group_devices": "Erkannte ClickShare-Geräte / Empfänger",
        "no_devices": "Kein Gerät automatisch erkannt. Nutzen Sie manuelle IP, Chrome Cast oder Miracast.",
        "lbl_manual_ip": "Manuelle IP:",
        "placeholder_manual_ip": "z. B. 192.168.10.25 (wenn mDNS blockiert ist)",
        "btn_use_ip": "Diese IP nutzen",
        "detail_default": "Wählen Sie ein Gerät aus oder geben Sie seine IP-Adresse ein.",
        "detail_ip": "IP: {ip}",
        "detail_wifi": "WLAN: {ssid}",
        "detail_protocols": "Protokolle: {protocols}",
        "group_modes": "Projektionsmodi",
        "btn_cast": "Über Google Cast (Chrome) teilen",
        "btn_miracast": "Über Miracast (Wi-Fi Direct) teilen",
        "btn_web": "Weboberfläche des Geräts öffnen",
        "btn_wifi": "Mit ClickShare-WLAN verbinden",
        "btn_wl_present": "Wayland-Spiegelung (wl-present)",
        "note_tip": (
            "Hinweis: Da Barcos natives Protokoll proprietär und verschlüsselt ist, "
            "wird Google Cast (Chrome) für C / CX / CB / CSE empfohlen "
            "und Miracast / WLAN für Wi-Fi-Direct-fähige Geräte (inkl. CS / CSE)."
        ),
        "status_ready": "Bereit",
        "status_scanning": "Suche nach ClickShare-Geräten (mDNS, WLAN, USB)…",
        "status_scan_none": "Suche beendet: kein Gerät erkannt.",
        "status_scan_count": "Suche beendet: {count} Gerät(e) erkannt.",
        "status_manual_added": "Manuelles Gerät hinzugefügt: {ip}",
        "manual_model": "Manuell",
        "manual_added_detail": "Manuell hinzugefügt",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Weboberfläche",
        "dlg_wifi_title": "ClickShare-WLAN-Verbindung",
        "dlg_manual_title": "Benutzerhandbuch — {app}",
        "dlg_about_title": "Über {app}",
        "about_desc": "Nativer LXQt-Client (PyQt6) für die Projektion auf Barco ClickShare.",
        "about_version": "<b>Version:</b>",
        "about_build": "<b>Build / Commit:</b>",
        "about_author": "<b>Entwickler:</b>",
        "about_repo": "<b>Git-Repository:</b>",
        "about_license": "<b>Lizenz:</b>",
        "about_runtime": "<b>Python / Qt:</b>",
        "about_system": "<b>System:</b>",
        "about_session": "<b>Sitzung:</b>",
        "unknown": "unbekannt",
        "unknown_f": "unbekannt",
        "err_no_chrome": "Google Chrome / Chromium nicht gefunden.",
        "err_launch_chrome": "Chrome konnte nicht gestartet werden: {exc}",
        "ok_chrome": (
            "Chrome geöffnet: klicken Sie auf ⋮ → „Streamen, speichern und teilen“ → „Streamen…“ "
            "und wählen Sie den ClickShare-Bildschirm (Quelle: „Bildschirm streamen“)."
        ),
        "err_no_miracast": "gnome-network-displays ist nicht installiert.",
        "err_launch_miracast": "gnome-network-displays konnte nicht gestartet werden: {exc}",
        "ok_miracast": "gnome-network-displays gestartet — wählen Sie das ClickShare-Gerät in der Miracast-Liste.",
        "err_no_wl": "wl-present ist nicht installiert.",
        "err_launch_wl": "wl-present konnte nicht gestartet werden: {exc}",
        "ok_wl": "wl-present gestartet: klicken Sie auf den zu spiegelnden Bildschirm.",
        "err_no_ip": "Keine IP-Adresse angegeben.",
        "err_open_web": "{url} konnte nicht geöffnet werden: {exc}",
        "ok_open_web": "Öffne {url} im Browser.",
        "err_no_nmcli": "nmcli ist nicht installiert.",
        "err_wifi_timeout": "Zeitüberschreitung beim Verbinden mit „{ssid}“.",
        "err_wifi_nmcli": "nmcli-Fehler: {exc}",
        "ok_wifi": "Mit WLAN „{ssid}“ verbunden.",
        "err_wifi_refused": "Verbindung abgelehnt.",
        "err_wifi_failed": "Verbindung zu „{ssid}“ fehlgeschlagen: {msg}",
        "model_unknown": "Unbekannt",
        "model_cast_receiver": "Cast-Empfänger",
        "model_wifi_ap": "ClickShare-Zugangspunkt",
        "series_cb": "CB-Serie (Bar)",
        "series_cx": "CX-Serie (Konferenz)",
        "series_c": "C-Serie (Präsentation)",
        "series_cse": "CSE-Serie (Enterprise)",
        "series_cs": "CS-Serie (Klassik)",
        "series_cast": "Cast- / Anzeigegerät",
        "wifi_signal": "Signal {signal}% — Sicherheit: {security}",
        "wifi_open": "offen",
        "manual_h2": "Benutzerhandbuch — {app}",
        "manual_intro": (
            "Diese Anwendung erkennt und überträgt Ihren Linux-Bildschirm an eine <b>Barco ClickShare</b>-Basiseinheit "
            "(Serien C, CX, CB, CSE und CS) über unter Linux unterstützte Standardprotokolle."
        ),
        "manual_s1_title": "1. Geräteerkennung",
        "manual_s1_scan": "Beim Start (und über <b>Aktualisieren</b> / <code>F5</code>) sucht die App automatisch nach:",
        "manual_s1_mdns": "<b>mDNS / Avahi</b>-Diensten (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "nahegelegenen <code>ClickShare-*</code>-WLAN-Netzwerken (via <code>nmcli</code>),",
        "manual_s1_usb": "einem angeschlossenen <b>ClickShare-USB-Button</b> (via <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>Manuelle IP:</b> In Firmennetzen, die mDNS blockieren, geben Sie die IP des Raums ein und klicken auf <b>Diese IP nutzen</b>.",
        "manual_s2_title": "2. Projektionsmodi",
        "manual_s2_cast": "<b>Google Cast (Chrome) — empfohlen:</b> öffnet Google Chrome. Klicken Sie auf <b>⋮ → Streamen, speichern und teilen → Streamen…</b>, wählen Sie <b>Quelle: Bildschirm streamen</b> und dann das ClickShare-Gerät.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct):</b> startet <code>gnome-network-displays</code>. Wählen Sie das kabellose Display des Raums.",
        "manual_s2_web": "<b>Weboberfläche:</b> öffnet <code>http://&lt;ip&gt;</code> im Standardbrowser.",
        "manual_s2_wifi": "<b>ClickShare-WLAN:</b> verbindet sich mit dem gewählten <code>ClickShare-*</code>-Zugangspunkt (für CS / CSE).",
        "manual_s2_wl": "<b>Wayland-Spiegelung (<code>wl-present</code>):</b> spiegelt einen Bildschirm oder Bereich unter <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Kompatibilität nach Serie",
        "manual_tbl_series": "Serie",
        "yes": "Ja",
        "no": "Nein",
        "compat_fw": "Je nach Firmware",
        "compat_cfg": "Je nach Konfig.",
        "compat_web_only": "Erkennung / Web",
        "manual_s4_title": "4. Bekannte Einschränkungen",
        "manual_s4_prop": "Das native Barco-ClickShare-Protokoll und die USB-Button-Kopplung sind <b>proprietär und verschlüsselt</b>.",
        "manual_s4_it": "Google Cast und Miracast müssen vom IT-Administrator aktiviert werden.",
        "manual_s4_ssl": "Bei Zertifikatsfehlern versuchen Sie <code>https://&lt;ip&gt;</code> im Browser.",
        "manual_docs": "Vollständige Dokumentation:",
    },
    "it": {
        "window_title": "ClickShare LXQt — Proiezione wireless",
        "menu_file": "&File",
        "menu_refresh": "&Aggiorna",
        "menu_quit": "&Esci",
        "menu_language": "&Lingua",
        "menu_language_auto": "Lingua di sistema ({lang})",
        "menu_help": "&Aiuto",
        "menu_manual": "&Manuale utente…",
        "menu_about": "&Informazioni…",
        "header_title": "Proiezione Barco ClickShare",
        "header_subtitle": "Compatibile con serie C / CX / CB / CSE / CS tramite Google Cast, Miracast, Wi-Fi e Web UI",
        "btn_refresh": "Aggiorna",
        "usb_checking": "USB ClickShare: verifica…",
        "usb_found": "Pulsante USB ClickShare rilevato: {msg}",
        "usb_status": "USB ClickShare: {msg}",
        "usb_unavailable": "lsusb non disponibile",
        "usb_error": "Errore durante la verifica USB",
        "usb_none": "Nessun pulsante USB ClickShare rilevato",
        "tools_prefix": "Strumenti — {items}",
        "tool_ok": "OK",
        "tool_missing": "assente",
        "group_devices": "Unità ClickShare / Ricevitori rilevati",
        "no_devices": "Nessun dispositivo rilevato automaticamente. Usa IP manuale, Chrome Cast o Miracast.",
        "lbl_manual_ip": "IP manuale:",
        "placeholder_manual_ip": "es. 192.168.10.25 (se mDNS è bloccato)",
        "btn_use_ip": "Usa questo IP",
        "detail_default": "Seleziona un'unità o inserisci il suo indirizzo IP.",
        "detail_ip": "IP: {ip}",
        "detail_wifi": "Wi-Fi: {ssid}",
        "detail_protocols": "Protocolli: {protocols}",
        "group_modes": "Modalità di proiezione",
        "btn_cast": "Trasmetti via Google Cast (Chrome)",
        "btn_miracast": "Trasmetti via Miracast (Wi-Fi Direct)",
        "btn_web": "Apri interfaccia Web del dispositivo",
        "btn_wifi": "Connetti al Wi-Fi ClickShare",
        "btn_wl_present": "Mirror Wayland (wl-present)",
        "note_tip": (
            "Suggerimento: poiché il protocollo nativo Barco è proprietario e crittografato, "
            "Google Cast (Chrome) è consigliato per C / CX / CB / CSE, "
            "e Miracast / Wi-Fi per i dispositivi compatibili con Wi-Fi Direct (inclusi CS / CSE)."
        ),
        "status_ready": "Pronto",
        "status_scanning": "Ricerca dispositivi ClickShare (mDNS, Wi-Fi, USB)…",
        "status_scan_none": "Scansione terminata: nessun dispositivo rilevato.",
        "status_scan_count": "Scansione terminata: {count} dispositivo/i rilevato/i.",
        "status_manual_added": "Dispositivo manuale aggiunto: {ip}",
        "manual_model": "Manuale",
        "manual_added_detail": "Aggiunto manualmente",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Interfaccia Web",
        "dlg_wifi_title": "Connessione Wi-Fi ClickShare",
        "dlg_manual_title": "Manuale utente — {app}",
        "dlg_about_title": "Informazioni su {app}",
        "about_desc": "Client nativo LXQt (PyQt6) per la proiezione su Barco ClickShare.",
        "about_version": "<b>Versione:</b>",
        "about_build": "<b>Build / Commit:</b>",
        "about_author": "<b>Sviluppatore:</b>",
        "about_repo": "<b>Repository Git:</b>",
        "about_license": "<b>Licenza:</b>",
        "about_runtime": "<b>Python / Qt:</b>",
        "about_system": "<b>Sistema:</b>",
        "about_session": "<b>Sessione:</b>",
        "unknown": "sconosciuto",
        "unknown_f": "sconosciuta",
        "err_no_chrome": "Google Chrome / Chromium non trovato.",
        "err_launch_chrome": "Impossibile avviare Chrome: {exc}",
        "ok_chrome": (
            "Chrome aperto: fai clic su ⋮ → «Trasmetti, salva e condividi» → «Trasmetti…» "
            "e seleziona lo schermo ClickShare (Sorgente: «Trasmetti schermo»)."
        ),
        "err_no_miracast": "gnome-network-displays non è installato.",
        "err_launch_miracast": "Impossibile avviare gnome-network-displays: {exc}",
        "ok_miracast": "gnome-network-displays avviato — seleziona l'unità ClickShare nell'elenco Miracast.",
        "err_no_wl": "wl-present non è installato.",
        "err_launch_wl": "Impossibile avviare wl-present: {exc}",
        "ok_wl": "wl-present avviato: fai clic sullo schermo da duplicare.",
        "err_no_ip": "Nessun indirizzo IP inserito.",
        "err_open_web": "Impossibile aprire {url}: {exc}",
        "ok_open_web": "Apertura di {url} nel browser.",
        "err_no_nmcli": "nmcli non è installato.",
        "err_wifi_timeout": "Timeout durante la connessione a «{ssid}».",
        "err_wifi_nmcli": "Errore nmcli: {exc}",
        "ok_wifi": "Connesso al Wi-Fi «{ssid}».",
        "err_wifi_refused": "Connessione rifiutata.",
        "err_wifi_failed": "Impossibile connettersi a «{ssid}»: {msg}",
        "model_unknown": "Sconosciuto",
        "model_cast_receiver": "Ricevitore Cast",
        "model_wifi_ap": "Access point ClickShare",
        "series_cb": "Serie CB (Bar)",
        "series_cx": "Serie CX (Conferenza)",
        "series_c": "Serie C (Presentazione)",
        "series_cse": "Serie CSE (Enterprise)",
        "series_cs": "Serie CS (Classica)",
        "series_cast": "Dispositivo Cast / Schermo",
        "wifi_signal": "Segnale {signal}% — Sicurezza: {security}",
        "wifi_open": "aperta",
        "manual_h2": "Manuale utente — {app}",
        "manual_intro": (
            "Questa applicazione permette di scoprire e proiettare lo schermo Linux su un'unità "
            "<b>Barco ClickShare</b> (serie C, CX, CB, CSE e CS) tramite protocolli standard su Linux."
        ),
        "manual_s1_title": "1. Rilevamento dispositivi",
        "manual_s1_scan": "All'avvio (e con <b>Aggiorna</b> / <code>F5</code>), l'app cerca automaticamente:",
        "manual_s1_mdns": "servizi <b>mDNS / Avahi</b> (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "reti Wi-Fi <code>ClickShare-*</code> vicine (via <code>nmcli</code>),",
        "manual_s1_usb": "un eventuale <b>pulsante USB ClickShare</b> collegato (via <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>IP manuale:</b> sulle reti aziendali che bloccano mDNS, inserisci l'IP della sala e fai clic su <b>Usa questo IP</b>.",
        "manual_s2_title": "2. Modalità di proiezione",
        "manual_s2_cast": "<b>Google Cast (Chrome) — consigliato:</b> apre Google Chrome. Fai clic su <b>⋮ → Trasmetti, salva e condividi → Trasmetti…</b>, scegli <b>Sorgente: Trasmetti schermo</b> e seleziona l'unità ClickShare.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct):</b> avvia <code>gnome-network-displays</code>. Seleziona lo schermo wireless della sala.",
        "manual_s2_web": "<b>Interfaccia Web:</b> apre <code>http://&lt;ip&gt;</code> nel browser predefinito.",
        "manual_s2_wifi": "<b>Wi-Fi ClickShare:</b> connette all'access point <code>ClickShare-*</code> selezionato (utile per CS / CSE).",
        "manual_s2_wl": "<b>Mirror Wayland (<code>wl-present</code>):</b> duplica uno schermo o un'area su un monitor secondario sotto <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Compatibilità per serie",
        "manual_tbl_series": "Serie",
        "yes": "Sì",
        "no": "No",
        "compat_fw": "Secondo firmware",
        "compat_cfg": "Secondo config.",
        "compat_web_only": "Rilevamento / Web",
        "manual_s4_title": "4. Limitazioni note",
        "manual_s4_prop": "Il protocollo nativo Barco ClickShare e l'abbinamento del pulsante USB sono <b>proprietari e crittografati</b>.",
        "manual_s4_it": "Google Cast e Miracast devono essere abilitati dall'amministratore IT.",
        "manual_s4_ssl": "In caso di errore certificato Web, prova <code>https://&lt;ip&gt;</code> nel browser.",
        "manual_docs": "Documentazione completa:",
    },
    "nl": {
        "window_title": "ClickShare LXQt — Draadloos presenteren",
        "menu_file": "&Bestand",
        "menu_refresh": "&Vernieuwen",
        "menu_quit": "&Afsluiten",
        "menu_language": "&Taal",
        "menu_language_auto": "Systeemtaal ({lang})",
        "menu_help": "&Help",
        "menu_manual": "&Handleiding…",
        "menu_about": "&Over…",
        "header_title": "Barco ClickShare-projectie",
        "header_subtitle": "Compatibel met C / CX / CB / CSE / CS via Google Cast, Miracast, Wi-Fi en webinterface",
        "btn_refresh": "Vernieuwen",
        "usb_checking": "ClickShare USB: controleren…",
        "usb_found": "ClickShare USB-knop gedetecteerd: {msg}",
        "usb_status": "ClickShare USB: {msg}",
        "usb_unavailable": "lsusb niet beschikbaar",
        "usb_error": "Fout bij USB-controle",
        "usb_none": "Geen ClickShare USB-knop gedetecteerd",
        "tools_prefix": "Hulpmiddelen — {items}",
        "tool_ok": "OK",
        "tool_missing": "ontbreekt",
        "group_devices": "Gedetecteerde ClickShare-apparaten / ontvangers",
        "no_devices": "Geen apparaat automatisch gevonden. Gebruik handmatig IP, Chrome Cast of Miracast.",
        "lbl_manual_ip": "Handmatig IP:",
        "placeholder_manual_ip": "bijv. 192.168.10.25 (als mDNS geblokkeerd is)",
        "btn_use_ip": "Dit IP gebruiken",
        "detail_default": "Selecteer een apparaat of voer het IP-adres in.",
        "detail_ip": "IP: {ip}",
        "detail_wifi": "Wi-Fi: {ssid}",
        "detail_protocols": "Protocollen: {protocols}",
        "group_modes": "Projectiemodi",
        "btn_cast": "Casten via Google Cast (Chrome)",
        "btn_miracast": "Casten via Miracast (Wi-Fi Direct)",
        "btn_web": "Webinterface van apparaat openen",
        "btn_wifi": "Verbinden met ClickShare Wi-Fi",
        "btn_wl_present": "Wayland-spiegeling (wl-present)",
        "note_tip": (
            "Tip: omdat het eigen Barco-protocol gesloten en versleuteld is, "
            "wordt Google Cast (Chrome) aanbevolen voor C / CX / CB / CSE "
            "en Miracast / Wi-Fi voor Wi-Fi Direct-apparaten (inclusief CS / CSE)."
        ),
        "status_ready": "Gereed",
        "status_scanning": "Zoeken naar ClickShare-apparaten (mDNS, Wi-Fi, USB)…",
        "status_scan_none": "Scan voltooid: geen apparaat gevonden.",
        "status_scan_count": "Scan voltooid: {count} apparaat/apparaten gevonden.",
        "status_manual_added": "Handmatig apparaat toegevoegd: {ip}",
        "manual_model": "Handmatig",
        "manual_added_detail": "Handmatig toegevoegd",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Webinterface",
        "dlg_wifi_title": "ClickShare Wi-Fi-verbinding",
        "dlg_manual_title": "Handleiding — {app}",
        "dlg_about_title": "Over {app}",
        "about_desc": "Native LXQt-client (PyQt6) voor projectie naar Barco ClickShare.",
        "about_version": "<b>Versie:</b>",
        "about_build": "<b>Build / Commit:</b>",
        "about_author": "<b>Ontwikkelaar:</b>",
        "about_repo": "<b>Git-repository:</b>",
        "about_license": "<b>Licentie:</b>",
        "about_runtime": "<b>Python / Qt:</b>",
        "about_system": "<b>Systeem:</b>",
        "about_session": "<b>Sessie:</b>",
        "unknown": "onbekend",
        "unknown_f": "onbekend",
        "err_no_chrome": "Google Chrome / Chromium niet gevonden.",
        "err_launch_chrome": "Kan Chrome niet starten: {exc}",
        "ok_chrome": (
            "Chrome geopend: klik op ⋮ → ‘Casten, opslaan en delen’ → ‘Casten…’ "
            "en kies het ClickShare-scherm (Bron: ‘Scherm casten’)."
        ),
        "err_no_miracast": "gnome-network-displays is niet geïnstalleerd.",
        "err_launch_miracast": "Kan gnome-network-displays niet starten: {exc}",
        "ok_miracast": "gnome-network-displays gestart — kies het ClickShare-apparaat in de Miracast-lijst.",
        "err_no_wl": "wl-present is niet geïnstalleerd.",
        "err_launch_wl": "Kan wl-present niet starten: {exc}",
        "ok_wl": "wl-present gestart: klik op het te spiegelen scherm.",
        "err_no_ip": "Geen IP-adres opgegeven.",
        "err_open_web": "Kan {url} niet openen: {exc}",
        "ok_open_web": "{url} openen in de browser.",
        "err_no_nmcli": "nmcli is niet geïnstalleerd.",
        "err_wifi_timeout": "Time-out bij verbinden met ‘{ssid}’.",
        "err_wifi_nmcli": "nmcli-fout: {exc}",
        "ok_wifi": "Verbonden met Wi-Fi ‘{ssid}’.",
        "err_wifi_refused": "Verbinding geweigerd.",
        "err_wifi_failed": "Verbinden met ‘{ssid}’ mislukt: {msg}",
        "model_unknown": "Onbekend",
        "model_cast_receiver": "Cast-ontvanger",
        "model_wifi_ap": "ClickShare-toegangspunt",
        "series_cb": "CB-serie (Bar)",
        "series_cx": "CX-serie (Conferentie)",
        "series_c": "C-serie (Presentatie)",
        "series_cse": "CSE-serie (Enterprise)",
        "series_cs": "CS-serie (Klassiek)",
        "series_cast": "Cast- / beeldschermapparaat",
        "wifi_signal": "Signaal {signal}% — Beveiliging: {security}",
        "wifi_open": "open",
        "manual_h2": "Handleiding — {app}",
        "manual_intro": (
            "Met deze app kun je een <b>Barco ClickShare</b>-basisstation vinden en je Linux-scherm "
            "delen (series C, CX, CB, CSE en CS) via standaard Linux-protocollen."
        ),
        "manual_s1_title": "1. Apparaten ontdekken",
        "manual_s1_scan": "Bij het opstarten (en via <b>Vernieuwen</b> / <code>F5</code>) zoekt de app automatisch naar:",
        "manual_s1_mdns": "<b>mDNS / Avahi</b>-services (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "nabijgelegen <code>ClickShare-*</code> Wi-Fi-netwerken (via <code>nmcli</code>),",
        "manual_s1_usb": "een aangesloten <b>ClickShare USB-knop</b> (via <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>Handmatig IP:</b> op bedrijfsnetwerken die mDNS blokkeren voer je het IP in en klik je op <b>Dit IP gebruiken</b>.",
        "manual_s2_title": "2. Projectiemodi",
        "manual_s2_cast": "<b>Google Cast (Chrome) — aanbevolen:</b> opent Google Chrome. Klik op <b>⋮ → Casten, opslaan en delen → Casten…</b>, kies <b>Bron: Scherm casten</b> en selecteer ClickShare.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct):</b> start <code>gnome-network-displays</code>. Selecteer het draadloze scherm.",
        "manual_s2_web": "<b>Webinterface:</b> opent <code>http://&lt;ip&gt;</code> in je standaardbrowser.",
        "manual_s2_wifi": "<b>ClickShare Wi-Fi:</b> verbindt met het geselecteerde <code>ClickShare-*</code>-toegangspunt.",
        "manual_s2_wl": "<b>Wayland-spiegeling (<code>wl-present</code>):</b> spiegelt een scherm onder <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Compatibiliteit per serie",
        "manual_tbl_series": "Serie",
        "yes": "Ja",
        "no": "Nee",
        "compat_fw": "Afh. van firmware",
        "compat_cfg": "Afh. van config.",
        "compat_web_only": "Detectie / Web",
        "manual_s4_title": "4. Bekende beperkingen",
        "manual_s4_prop": "Het native Barco ClickShare-protocol en de USB-knop zijn <b>gesloten en versleuteld</b>.",
        "manual_s4_it": "Google Cast en Miracast moeten door de IT-beheerder worden ingeschakeld.",
        "manual_s4_ssl": "Probeer bij certificaatfouten <code>https://&lt;ip&gt;</code> in de browser.",
        "manual_docs": "Volledige documentatie:",
    },
    "pt": {
        "window_title": "ClickShare LXQt — Projeção sem fios",
        "menu_file": "&Ficheiro",
        "menu_refresh": "&Atualizar",
        "menu_quit": "&Sair",
        "menu_language": "&Idioma",
        "menu_language_auto": "Idioma do sistema ({lang})",
        "menu_help": "&Ajuda",
        "menu_manual": "&Manual do utilizador…",
        "menu_about": "&Sobre…",
        "header_title": "Projeção Barco ClickShare",
        "header_subtitle": "Compatível com séries C / CX / CB / CSE / CS via Google Cast, Miracast, Wi-Fi e interface Web",
        "btn_refresh": "Atualizar",
        "usb_checking": "USB ClickShare: a verificar…",
        "usb_found": "Botão USB ClickShare detetado: {msg}",
        "usb_status": "USB ClickShare: {msg}",
        "usb_unavailable": "lsusb indisponível",
        "usb_error": "Erro ao verificar USB",
        "usb_none": "Nenhum botão USB ClickShare detetado",
        "tools_prefix": "Ferramentas — {items}",
        "tool_ok": "OK",
        "tool_missing": "ausente",
        "group_devices": "Unidades ClickShare / Recetores detetados",
        "no_devices": "Nenhum dispositivo detetado automaticamente. Use IP manual, Chrome Cast ou Miracast.",
        "lbl_manual_ip": "IP manual:",
        "placeholder_manual_ip": "ex. 192.168.10.25 (se mDNS estiver bloqueado)",
        "btn_use_ip": "Usar este IP",
        "detail_default": "Selecione uma unidade ou introduza o seu endereço IP.",
        "detail_ip": "IP: {ip}",
        "detail_wifi": "Wi-Fi: {ssid}",
        "detail_protocols": "Protocolos: {protocols}",
        "group_modes": "Modos de projeção",
        "btn_cast": "Transmitir via Google Cast (Chrome)",
        "btn_miracast": "Transmitir via Miracast (Wi-Fi Direct)",
        "btn_web": "Abrir interface Web do equipamento",
        "btn_wifi": "Ligar ao Wi-Fi ClickShare",
        "btn_wl_present": "Espelho Wayland (wl-present)",
        "note_tip": (
            "Dica: como o protocolo nativo da Barco é proprietário e encriptado, "
            "Google Cast (Chrome) é recomendado para C / CX / CB / CSE, "
            "e Miracast / Wi-Fi para equipamentos com Wi-Fi Direct (incluindo CS / CSE)."
        ),
        "status_ready": "Pronto",
        "status_scanning": "A procurar equipamentos ClickShare (mDNS, Wi-Fi, USB)…",
        "status_scan_none": "Pesquisa concluída: nenhum equipamento detetado.",
        "status_scan_count": "Pesquisa concluída: {count} dispositivo(s) detetado(s).",
        "status_manual_added": "Equipamento manual adicionado: {ip}",
        "manual_model": "Manual",
        "manual_added_detail": "Adicionado manualmente",
        "dlg_cast_title": "Google Cast (Chrome)",
        "dlg_miracast_title": "Miracast",
        "dlg_wl_title": "wl-present",
        "dlg_web_title": "Interface Web",
        "dlg_wifi_title": "Ligação Wi-Fi ClickShare",
        "dlg_manual_title": "Manual do utilizador — {app}",
        "dlg_about_title": "Sobre {app}",
        "about_desc": "Cliente nativo LXQt (PyQt6) para projeção em Barco ClickShare.",
        "about_version": "<b>Versão:</b>",
        "about_build": "<b>Build / Commit:</b>",
        "about_author": "<b>Programador:</b>",
        "about_repo": "<b>Repositório Git:</b>",
        "about_license": "<b>Licença:</b>",
        "about_runtime": "<b>Python / Qt:</b>",
        "about_system": "<b>Sistema:</b>",
        "about_session": "<b>Sessão:</b>",
        "unknown": "desconhecido",
        "unknown_f": "desconhecida",
        "err_no_chrome": "Google Chrome / Chromium não encontrado.",
        "err_launch_chrome": "Não foi possível iniciar o Chrome: {exc}",
        "ok_chrome": (
            "Chrome aberto: clique em ⋮ → «Transmitir, guardar e partilhar» → «Transmitir…» "
            "e escolha o ecrã ClickShare (Origem: «Transmitir ecrã»)."
        ),
        "err_no_miracast": "gnome-network-displays não está instalado.",
        "err_launch_miracast": "Não foi possível iniciar gnome-network-displays: {exc}",
        "ok_miracast": "gnome-network-displays iniciado — selecione o ClickShare na lista Miracast.",
        "err_no_wl": "wl-present não está instalado.",
        "err_launch_wl": "Não foi possível iniciar wl-present: {exc}",
        "ok_wl": "wl-present iniciado: clique no ecrã a duplicar.",
        "err_no_ip": "Nenhum endereço IP indicado.",
        "err_open_web": "Não foi possível abrir {url}: {exc}",
        "ok_open_web": "A abrir {url} no navegador.",
        "err_no_nmcli": "nmcli não está instalado.",
        "err_wifi_timeout": "Tempo esgotado ao ligar a «{ssid}».",
        "err_wifi_nmcli": "Erro nmcli: {exc}",
        "ok_wifi": "Ligado ao Wi-Fi «{ssid}».",
        "err_wifi_refused": "Ligação recusada.",
        "err_wifi_failed": "Falha ao ligar a «{ssid}»: {msg}",
        "model_unknown": "Desconhecido",
        "model_cast_receiver": "Recetor Cast",
        "model_wifi_ap": "Ponto de acesso ClickShare",
        "series_cb": "Série CB (Bar)",
        "series_cx": "Série CX (Conferência)",
        "series_c": "Série C (Apresentação)",
        "series_cse": "Série CSE (Enterprise)",
        "series_cs": "Série CS (Clássica)",
        "series_cast": "Dispositivo Cast / Ecrã",
        "wifi_signal": "Sinal {signal}% — Segurança: {security}",
        "wifi_open": "aberta",
        "manual_h2": "Manual do utilizador — {app}",
        "manual_intro": (
            "Esta aplicação permite descobrir e projetar o seu ecrã Linux numa unidade "
            "<b>Barco ClickShare</b> (séries C, CX, CB, CSE e CS) usando protocolos padrão em Linux."
        ),
        "manual_s1_title": "1. Descoberta de equipamentos",
        "manual_s1_scan": "Ao iniciar (e via <b>Atualizar</b> / <code>F5</code>), a aplicação procura automaticamente:",
        "manual_s1_mdns": "serviços <b>mDNS / Avahi</b> (<code>_googlecast._tcp</code>, <code>_airplay._tcp</code>, <code>_clickshare._tcp</code>, <code>_http._tcp</code>),",
        "manual_s1_wifi": "redes Wi-Fi <code>ClickShare-*</code> próximas (via <code>nmcli</code>),",
        "manual_s1_usb": "um eventual <b>botão USB ClickShare</b> ligado (via <code>lsusb</code>).",
        "manual_s1_manual_ip": "<b>IP manual:</b> em redes empresariais que bloqueiam mDNS, introduza o IP da sala e clique em <b>Usar este IP</b>.",
        "manual_s2_title": "2. Modos de projeção",
        "manual_s2_cast": "<b>Google Cast (Chrome) — recomendado:</b> abre o Google Chrome. Clique em <b>⋮ → Transmitir, guardar e partilhar → Transmitir…</b>, escolha <b>Origem: Transmitir ecrã</b> e selecione o ClickShare.",
        "manual_s2_miracast": "<b>Miracast (Wi-Fi Direct):</b> inicia <code>gnome-network-displays</code>. Selecione o ecrã sem fios da sala.",
        "manual_s2_web": "<b>Interface Web:</b> abre <code>http://&lt;ip&gt;</code> no navegador predefinido.",
        "manual_s2_wifi": "<b>Wi-Fi ClickShare:</b> liga ao ponto de acesso <code>ClickShare-*</code> selecionado (útil para CS / CSE).",
        "manual_s2_wl": "<b>Espelho Wayland (<code>wl-present</code>):</b> duplica um ecrã ou zona sob <code>labwc</code> / wlroots.",
        "manual_s3_title": "3. Compatibilidade por série",
        "manual_tbl_series": "Série",
        "yes": "Sim",
        "no": "Não",
        "compat_fw": "Conforme firmware",
        "compat_cfg": "Conforme config.",
        "compat_web_only": "Descoberta / Web",
        "manual_s4_title": "4. Limitações conhecidas",
        "manual_s4_prop": "O protocolo nativo Barco ClickShare e o emparelhamento do botão USB são <b>proprietários e encriptados</b>.",
        "manual_s4_it": "Google Cast e Miracast devem ser ativados pelo administrador de TI.",
        "manual_s4_ssl": "Em caso de erro de certificado Web, experimente <code>https://&lt;ip&gt;</code> no navegador.",
        "manual_docs": "Documentação completa:",
    },
}

# Initialise immédiatement la langue selon l'OS / la configuration utilisateur
init_language()
