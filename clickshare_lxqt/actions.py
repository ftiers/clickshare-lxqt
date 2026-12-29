"""Actions de projection et de connexion pour ClickShare LXQt."""

from __future__ import annotations

import shutil
import subprocess
import webbrowser

from .i18n import tr


def tool_available(name: str) -> bool:
    return shutil.which(name) is not None


def launch_google_cast_chrome(target_ip: str = "") -> tuple[bool, str]:
    """Ouvre Google Chrome prêt à diffuser via Google Cast (méthode officielle Barco Linux)."""
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        return False, tr("err_no_chrome")

    url = f"http://{target_ip}" if target_ip else "chrome://cast"
    args = [chrome, "--new-window"]
    if target_ip:
        args.append(url)
    try:
        subprocess.Popen(
            args,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        return False, tr("err_launch_chrome", exc=exc)

    return True, tr("ok_chrome")


def launch_miracast() -> tuple[bool, str]:
    """Lance gnome-network-displays (Miracast / Wi-Fi Direct)."""
    bin_path = shutil.which("gnome-network-displays")
    if not bin_path:
        return False, tr("err_no_miracast")
    try:
        subprocess.Popen(
            [bin_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        return False, tr("err_launch_miracast", exc=exc)
    return True, tr("ok_miracast")


def launch_wl_present() -> tuple[bool, str]:
    """Lance wl-present pour dupliquer un écran sous Wayland / labwc."""
    bin_path = shutil.which("wl-present")
    if not bin_path:
        return False, tr("err_no_wl")
    try:
        subprocess.Popen(
            [bin_path, "mirror"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        return False, tr("err_launch_wl", exc=exc)
    return True, tr("ok_wl")


def open_web_interface(ip: str, https: bool = False) -> tuple[bool, str]:
    """Ouvre l'interface web d'accueil/information du boîtier ClickShare."""
    ip = ip.strip()
    if not ip:
        return False, tr("err_no_ip")
    scheme = "https" if https else "http"
    url = f"{scheme}://{ip}"
    try:
        webbrowser.open(url)
    except Exception as exc:
        return False, tr("err_open_web", url=url, exc=exc)
    return True, tr("ok_open_web", url=url)


def connect_clickshare_wifi(ssid: str) -> tuple[bool, str]:
    """Tente une connexion au réseau Wi-Fi ClickShare via NetworkManager."""
    if not shutil.which("nmcli"):
        return False, tr("err_no_nmcli")
    try:
        proc = subprocess.run(
            ["nmcli", "dev", "wifi", "connect", ssid],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, tr("err_wifi_timeout", ssid=ssid)
    except OSError as exc:
        return False, tr("err_wifi_nmcli", exc=exc)

    if proc.returncode == 0:
        return True, tr("ok_wifi", ssid=ssid)
    msg = (proc.stderr or proc.stdout).strip() or tr("err_wifi_refused")
    return False, tr("err_wifi_failed", ssid=ssid, msg=msg)
