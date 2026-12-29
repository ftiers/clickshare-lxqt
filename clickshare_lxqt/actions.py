"""Actions de projection et de connexion pour ClickShare LXQt."""

from __future__ import annotations

import shutil
import subprocess
import webbrowser


def tool_available(name: str) -> bool:
    return shutil.which(name) is not None


def launch_google_cast_chrome(target_ip: str = "") -> tuple[bool, str]:
    """Ouvre Google Chrome prêt à diffuser via Google Cast (méthode officielle Barco Linux)."""
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        return False, "Google Chrome / Chromium introuvable."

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
        return False, f"Impossible de lancer Chrome : {exc}"

    return (
        True,
        "Chrome ouvert : cliquez sur ⋮ → « Caster, enregistrer et partager » → « Caster… » "
        "puis choisissez l'écran ClickShare (Source : « Caster l'écran »).",
    )


def launch_miracast() -> tuple[bool, str]:
    """Lance gnome-network-displays (Miracast / Wi-Fi Direct)."""
    bin_path = shutil.which("gnome-network-displays")
    if not bin_path:
        return False, "gnome-network-displays n'est pas installé."
    try:
        subprocess.Popen(
            [bin_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        return False, f"Impossible de lancer gnome-network-displays : {exc}"
    return True, "gnome-network-displays lancé — sélectionnez le boîtier ClickShare dans la liste Miracast."


def launch_wl_present() -> tuple[bool, str]:
    """Lance wl-present pour dupliquer un écran sous Wayland / labwc."""
    bin_path = shutil.which("wl-present")
    if not bin_path:
        return False, "wl-present n'est pas installé."
    try:
        subprocess.Popen(
            [bin_path, "mirror"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        return False, f"Impossible de lancer wl-present : {exc}"
    return True, "wl-present lancé : cliquez sur l'écran à dupliquer."


def open_web_interface(ip: str, https: bool = False) -> tuple[bool, str]:
    """Ouvre l'interface web d'accueil/information du boîtier ClickShare."""
    ip = ip.strip()
    if not ip:
        return False, "Aucune adresse IP renseignée."
    scheme = "https" if https else "http"
    url = f"{scheme}://{ip}"
    try:
        webbrowser.open(url)
    except Exception as exc:
        return False, f"Impossible d'ouvrir {url} : {exc}"
    return True, f"Ouverture de {url} dans le navigateur."


def connect_clickshare_wifi(ssid: str) -> tuple[bool, str]:
    """Tente une connexion au réseau Wi-Fi ClickShare via NetworkManager."""
    if not shutil.which("nmcli"):
        return False, "nmcli n'est pas installé."
    try:
        proc = subprocess.run(
            ["nmcli", "dev", "wifi", "connect", ssid],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, f"Délai dépassé lors de la connexion à « {ssid} »."
    except OSError as exc:
        return False, f"Erreur nmcli : {exc}"

    if proc.returncode == 0:
        return True, f"Connecté au Wi-Fi « {ssid} »."
    msg = (proc.stderr or proc.stdout).strip() or "Connexion refusée."
    return False, f"Échec de connexion à « {ssid} » : {msg}"
