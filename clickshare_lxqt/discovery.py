"""Découverte des boîtiers Barco ClickShare sur le réseau, Wi-Fi et USB."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
import shutil
import subprocess
from typing import Dict, List

from .i18n import tr


# Barco NV USB Vendor ID is 0600 (also check product strings)
BARCO_USB_VID = "0600"

MDNS_SERVICES = (
    ("_googlecast._tcp", "Google Cast"),
    ("_airplay._tcp", "AirPlay"),
    ("_clickshare._tcp", "ClickShare"),
    ("_http._tcp", "Web"),
)

CLICKSHARE_KEYWORDS = (
    "clickshare",
    "barco",
    "cs-100",
    "cs100",
    "cse-200",
    "cse200",
    "cse-800",
    "cse800",
    "c-5",
    "c-10",
    "cx-20",
    "cx-30",
    "cx-50",
    "cb-core",
    "cb-pro",
)


@dataclass
class ClickShareDevice:
    name: str
    ip: str = ""
    port: int = 0
    ssid: str = ""
    model: str = "Inconnu"
    series: str = ""
    protocols: set[str] = field(default_factory=set)
    source: str = "mdns"  # mdns | wifi | manual
    details: str = ""

    @property
    def key(self) -> str:
        if self.ip:
            return f"ip:{self.ip}"
        if self.ssid:
            return f"ssid:{self.ssid}"
        return f"name:{self.name.lower()}"

    @property
    def display_protocols(self) -> str:
        if not self.protocols:
            return "—"
        return ", ".join(sorted(self.protocols))


def _looks_like_clickshare(text: str) -> bool:
    low = text.lower()
    return any(k in low for k in CLICKSHARE_KEYWORDS)


def _guess_series(text: str) -> str:
    low = text.lower()
    if re.search(r"\bcb[- ]?(core|pro)\b", low):
        return tr("series_cb")
    if re.search(r"\bcx[- ]?(20|30|50)\b", low):
        return tr("series_cx")
    if re.search(r"\bc[- ]?(5|10)\b", low):
        return tr("series_c")
    if re.search(r"\bcse[- ]?(200|800)\b", low):
        return tr("series_cse")
    if re.search(r"\bcs[- ]?100\b", low):
        return tr("series_cs")
    if "clickshare" in low or "barco" in low:
        return "ClickShare"
    return tr("series_cast")


def scan_mdns(timeout_sec: int = 4) -> List[ClickShareDevice]:
    """Découvre les écrans / boîtiers ClickShare via avahi-browse."""
    if not shutil.which("avahi-browse"):
        return []

    found: Dict[str, ClickShareDevice] = {}
    for service, proto_label in MDNS_SERVICES:
        cmd = ["avahi-browse", "-r", "-t", "-p", service]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                check=False,
            )
        except subprocess.TimeoutExpired:
            continue
        except OSError:
            continue

        for line in proc.stdout.splitlines():
            # Resolved format: =;iface;IPv4;name;type;domain;hostname;ip;port;txt
            if not line.startswith("="):
                continue
            parts = line.split(";")
            if len(parts) < 10:
                continue
            iface_proto = parts[2]
            if iface_proto != "IPv4":
                continue

            raw_name = parts[3].replace("\\032", " ")
            hostname = parts[6]
            ip = parts[7]
            try:
                port = int(parts[8])
            except ValueError:
                port = 0
            txt = parts[9]

            # Pour _http._tcp, on filtre strictement les ClickShare/Barco
            if service == "_http._tcp" and not _looks_like_clickshare(f"{raw_name} {hostname} {txt}"):
                continue

            # Extraction du modèle éventuel dans les champs TXT (Google Cast: md=..., fn=...)
            friendly = raw_name
            model = ""
            m_fn = re.search(r'"fn=([^"]+)"', txt)
            if m_fn:
                friendly = m_fn.group(1)
            m_md = re.search(r'"md=([^"]+)"', txt)
            if m_md:
                model = m_md.group(1)

            combined = f"{friendly} {model} {hostname} {txt}"
            is_cs = _looks_like_clickshare(combined)

            dev = found.get(f"ip:{ip}")
            if dev is None:
                dev = ClickShareDevice(
                    name=friendly,
                    ip=ip,
                    port=port,
                    model=model or ("ClickShare" if is_cs else tr("model_cast_receiver")),
                    series=_guess_series(combined),
                    protocols={proto_label},
                    source="mdns",
                    details=hostname,
                )
                found[dev.key] = dev
            else:
                dev.protocols.add(proto_label)
                if is_cs and dev.series == tr("series_cast"):
                    dev.series = _guess_series(combined)
                if model and dev.model in ("Inconnu", tr("model_unknown"), tr("model_cast_receiver")):
                    dev.model = model

    # Trier : ClickShare en premier, puis par nom
    return sorted(
        found.values(),
        key=lambda d: (0 if _looks_like_clickshare(f"{d.name} {d.model} {d.series}") else 1, d.name.lower()),
    )


def scan_wifi_clickshare() -> List[ClickShareDevice]:
    """Détecte les points d'accès Wi-Fi ClickShare-* (utile pour CS-100 / CSE-200)."""
    if not shutil.which("nmcli"):
        return []

    try:
        proc = subprocess.run(
            ["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list", "--rescan", "no"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError):
        return []

    devices: Dict[str, ClickShareDevice] = {}
    for line in proc.stdout.splitlines():
        parts = line.split(":")
        if len(parts) < 3:
            continue
        ssid, signal, security = parts[0].strip(), parts[1].strip(), parts[2].strip()
        if not ssid or not _looks_like_clickshare(ssid):
            continue
        dev = ClickShareDevice(
            name=ssid,
            ssid=ssid,
            model=tr("model_wifi_ap"),
            series=_guess_series(ssid),
            protocols={"Wi-Fi ClickShare", "Web"},
            source="wifi",
            details=tr("wifi_signal", signal=signal, security=security or tr("wifi_open")),
        )
        devices[dev.key] = dev

    return sorted(devices.values(), key=lambda d: d.name.lower())


def detect_usb_button() -> tuple[bool, str]:
    """Détecte si un Bouton USB Barco ClickShare est branché."""
    if not shutil.which("lsusb"):
        return False, tr("usb_unavailable")
    try:
        proc = subprocess.run(
            ["lsusb"],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError):
        return False, tr("usb_error")

    for line in proc.stdout.splitlines():
        low = line.lower()
        if f"id {BARCO_USB_VID}:" in low or "barco" in low or "clickshare" in low:
            return True, line.strip()
    return False, tr("usb_none")


def scan_all(include_wifi: bool = True) -> tuple[List[ClickShareDevice], tuple[bool, str]]:
    """Lance une découverte complète mDNS + Wi-Fi + USB."""
    by_key: Dict[str, ClickShareDevice] = {}
    for dev in scan_mdns():
        by_key[dev.key] = dev

    if include_wifi:
        for dev in scan_wifi_clickshare():
            if dev.key not in by_key:
                by_key[dev.key] = dev

    usb_info = detect_usb_button()
    devices = sorted(
        by_key.values(),
        key=lambda d: (
            0 if d.source == "mdns" and _looks_like_clickshare(f"{d.name} {d.model} {d.series}") else 1,
            0 if d.source == "mdns" else 1,
            d.name.lower(),
        ),
    )
    return devices, usb_info
