<div align="right">
  🌐 <b>🇫🇷 FR</b> | <a href="README.en.md">🇬🇧 EN</a> | <a href="README.es.md">🇪🇸 ES</a> | <a href="README.de.md">🇩🇪 DE</a> | <a href="README.it.md">🇮🇹 IT</a> | <a href="README.nl.md">🇳🇱 NL</a> | <a href="README.pt.md">🇵🇹 PT</a>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Langues: 7](https://img.shields.io/badge/Langues-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#langues--internationalisation)

Application native **LXQt (PyQt6)** permettant de découvrir et de projeter votre PC Linux (Wayland / `labwc` ou X11) vers un boîtier **Barco ClickShare** (séries **C, CX, CB, CSE, CS**).

![Aperçu de ClickShare LXQt](docs/screenshot.png)

---

## Prérequis

| Paquet / Outil | Rôle | Obligatoire ? |
|---|---|---|
| `python3` + `python3-pyqt6` | Interface graphique native LXQt | **Oui** |
| `avahi-utils` (`avahi-browse`) | Découverte automatique mDNS sur le réseau local | Recommandé |
| `google-chrome` (ou `chromium`) | Projection **Google Cast** (méthode officielle Barco Linux) | Recommandé |
| `gnome-network-displays` | Projection **Miracast (Wi-Fi Direct)** | Optionnel |
| `network-manager` (`nmcli`) | Scan et connexion aux Wi-Fi `ClickShare-*` | Optionnel |
| `usbutils` (`lsusb`) | Détection d'un bouton USB Barco ClickShare | Optionnel |
| `wl-mirror` (`wl-present`) | Recopie d'écran rapide sous Wayland / `labwc` | Optionnel |

Installation rapide sous **Debian / Ubuntu** :
```bash
sudo apt-get install -y python3-pyqt6 avahi-utils network-manager usbutils gnome-network-displays wl-mirror
```

---

## Installation

```bash
git clone https://github.com/ftiers/clickshare-lxqt.git
cd clickshare-lxqt
./install.sh
```

Le script `install.sh` installe :
- l'icône vectorielle dans `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- le raccourci dans le menu **Applications** (`~/.local/share/applications/clickshare-lxqt.desktop`)

Pour lancer sans installer :
```bash
python3 run.py
```

### Désinstallation
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Mode opératoire (Utilisation)

1. **Ouvrir l'application** depuis le menu **Applications → ClickShare LXQt** (ou `python3 run.py`).
2. **Découverte automatique** : au démarrage (et via **Actualiser**), l'application scanne :
   - les services mDNS (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - les réseaux Wi-Fi `ClickShare-*` à proximité,
   - les ports USB pour détecter la présence d'un **Bouton ClickShare**.
3. **Si aucun boîtier n'apparaît** (réseau d'entreprise filtrant le multicast mDNS) : saisissez l'adresse IP affichée sur l'écran de la salle dans le champ **IP manuelle**, puis cliquez sur **Utiliser cette IP**.
4. **Choisir un mode de projection** :
   - **Projeter via Google Cast (Chrome)** *(recommandé)* : ouvre Google Chrome ; cliquez sur **⋮ → Caster, enregistrer et partager → Caster…**, sélectionnez **Source : Caster l'écran**, puis choisissez le boîtier ClickShare.
   - **Projeter via Miracast (Wi-Fi Direct)** : lance `gnome-network-displays` ; sélectionnez le boîtier dans la liste des écrans sans fil.
   - **Ouvrir l'interface Web du boîtier** : ouvre `http://<ip>` dans le navigateur par défaut.
   - **Se connecter au Wi-Fi ClickShare** : se connecte via `nmcli` au point d'accès `ClickShare-*` sélectionné.
   - **Recopie Wayland (`wl-present`)** : permet de dupliquer un écran ou une zone vers un moniteur/projecteur secondaire sous `labwc` / wlroots.

---

## Langues / Internationalisation

Depuis la **v1.2.0**, ClickShare LXQt prend en charge **7 langues** : `fr`, `en`, `es`, `de`, `it`, `nl`, `pt`.

- **Par défaut** : la langue du système d'exploitation (OS) est détectée automatiquement (avec repli vers l'anglais si elle n'est pas encore traduite).
- **Changement manuel** : utilisez le menu **Langue** pour basculer immédiatement sans redémarrer (préférence sauvegardée dans `~/.config/clickshare-lxqt/config.json`).

---

## Compatibilité par modèle

| Série ClickShare | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | Wi-Fi / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Oui | ✅ Oui | ✅ Oui |
| **CX-20 / CX-30 / CX-50** | ✅ Oui | ✅ Oui | ✅ Oui |
| **CB Core / CB Pro** | ✅ Oui | ✅ Oui | ✅ Oui |
| **CSE-200 / CSE-800** | ⚠️ Selon firmware | ⚠️ Selon configuration | ✅ Oui |
| **CS-100** | ❌ Non | ❌ Non | ✅ Découverte / Web uniquement |

---

## Limites connues

- **Protocole propriétaire fermé** : Barco ne publie ni spécification ouverte ni client Linux moderne. Le protocole natif ClickShare (et l'appairage cryptographique du bouton USB) est propriétaire et chiffré ; cette application ne le réimplémente pas.
- **Bouton USB ClickShare** : sa présence est détectée (`lsusb`, Vendor ID `0600`), mais l'exécutable stocké sur le bouton ne fonctionne pas nativement sous Linux.
- **Réseaux d'entreprise (mDNS bloqué)** : la découverte automatique peut ne rien afficher si le Wi-Fi de la salle isole les clients ou bloque le trafic multicast mDNS. Utilisez alors l'**IP manuelle** ou **Miracast (Wi-Fi Direct)**.
- **Dépendance aux options activées sur le boîtier** : Google Cast et Miracast doivent être autorisés par l'administrateur IT sur la base unit ClickShare.

---

## Dépannage rapide

- **Aucun appareil mDNS trouvé** : vérifiez que le service Avahi tourne :
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast ne détecte rien** : vérifiez que le Wi-Fi est activé et lancez `gnome-network-displays` depuis un terminal pour voir les éventuels messages d'erreur.
- **L'interface Web refuse HTTP** : essayez `https://<ip>` dans votre navigateur (certificat auto-signé fréquent sur les boîtiers ClickShare).

---

## Licence

Projet open source fourni tel quel, à usage d'interopérabilité Linux.
