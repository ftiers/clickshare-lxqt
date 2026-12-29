# ClickShare LXQt

Application native **LXQt (PyQt6)** permettant de découvrir et projeter votre PC Linux (Wayland / `labwc`) vers un boîtier **Barco ClickShare** (séries **C, CX, CB, CSE, CS**).

## Fonctionnalités
- **Découverte automatique** via :
  - **mDNS / Avahi** (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`)
  - **Wi-Fi** (`nmcli`) pour les points d'accès `ClickShare-*` (pratique pour CS-100 / CSE-200)
  - **USB** (`lsusb`) pour détecter si un bouton ClickShare Barco est branché
- **Saisie d'IP manuelle** pour les réseaux d'entreprise où le multicast mDNS est filtré.
- **Modes de projection** :
  - **Google Cast (Chrome)** — méthode officiellement recommandée par Barco sur Linux.
  - **Miracast (Wi-Fi Direct)** via `gnome-network-displays`.
  - **Interface Web** du boîtier (`http://<ip>`).
  - **Connexion au Wi-Fi ClickShare** en un clic.
  - **Recopie écran Wayland** via `wl-present`.

## Lancement
```bash
python3 /home/francois/.gemini/antigravity/scratch/clickshare-lxqt/run.py
```

Le raccourci menu Applications est installé dans `~/.local/share/applications/clickshare-lxqt.desktop`.

> **Remarque technique** : le protocole natif Barco ClickShare et l'appairage du bouton USB sont propriétaires et chiffrés. Cette application s'appuie donc sur les protocoles standards officiellement pris en charge par ClickShare sous Linux.
