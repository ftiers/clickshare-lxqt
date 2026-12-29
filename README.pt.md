<div align="right">
  🌐 <a href="README.md">🇫🇷 FR</a> | <a href="README.en.md">🇬🇧 EN</a> | <a href="README.es.md">🇪🇸 ES</a> | <a href="README.de.md">🇩🇪 DE</a> | <a href="README.it.md">🇮🇹 IT</a> | <a href="README.nl.md">🇳🇱 NL</a> | <b>🇵🇹 PT</b>
</div>

# ClickShare LXQt

[![Release](https://img.shields.io/github/v/release/ftiers/clickshare-lxqt)](https://github.com/ftiers/clickshare-lxqt/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/Platform-Linux%20%7C%20LXQt%20%7C%20Wayland-informational)](https://github.com/ftiers/clickshare-lxqt)
[![Idiomas: 7](https://img.shields.io/badge/Idiomas-FR%20%7C%20EN%20%7C%20ES%20%7C%20DE%20%7C%20IT%20%7C%20NL%20%7C%20PT-green.svg)](#idiomas--internacionalização)

Aplicação de ambiente de trabalho nativa **LXQt (PyQt6)** para descobrir e projetar o seu ecrã Linux (Wayland / `labwc` ou X11) numa unidade base **Barco ClickShare** (séries **C, CX, CB, CSE, CS**).

![Captura de ecrã do ClickShare LXQt](docs/screenshot.png)

---

## Requisitos

| Pacote / Ferramenta | Finalidade | Obrigatório? |
|---|---|---|
| `python3` + `python3-pyqt6` | Interface gráfica nativa LXQt | **Sim** |
| `avahi-utils` (`avahi-browse`) | Descoberta automática mDNS na rede local | Recomendado |
| `google-chrome` (ou `chromium`) | Transmissão **Google Cast** (método oficial da Barco em Linux) | Recomendado |
| `gnome-network-displays` | Transmissão **Miracast (Wi-Fi Direct)** | Opcional |
| `network-manager` (`nmcli`) | Pesquisa e ligação a redes Wi-Fi `ClickShare-*` | Opcional |
| `usbutils` (`lsusb`) | Deteção de um botão USB Barco ClickShare ligado | Opcional |
| `wl-mirror` (`wl-present`) | Espelhamento rápido de ecrã em Wayland / `labwc` | Opcional |

Instalação rápida em **Debian / Ubuntu**:
```bash
sudo apt-get install -y python3-pyqt6 avahi-utils network-manager usbutils gnome-network-displays wl-mirror
```

---

## Instalação

```bash
git clone https://github.com/ftiers/clickshare-lxqt.git
cd clickshare-lxqt
./install.sh
```

O script `install.sh` instala:
- o ícone vetorial em `~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg`
- o atalho no menu **Aplicações** (`~/.local/share/applications/clickshare-lxqt.desktop`)

Executar sem instalar:
```bash
python3 run.py
```

### Desinstalação
```bash
rm -f ~/.local/share/applications/clickshare-lxqt.desktop \
      ~/.local/share/icons/hicolor/scalable/apps/clickshare-lxqt.svg
```

---

## Utilização

1. Inicie o **ClickShare LXQt** no menu **Aplicações** (ou `python3 run.py`).
2. **Descoberta automática** ao iniciar (e através de **Atualizar** / `F5`):
   - serviços **mDNS / Avahi** (`_googlecast._tcp`, `_airplay._tcp`, `_clickshare._tcp`, `_http._tcp`),
   - redes **Wi-Fi `ClickShare-*`** próximas (`nmcli`),
   - **Botão USB ClickShare** (`lsusb`, Barco VID `0600`).
3. **Se nenhum equipamento aparecer** (rede empresarial que bloqueia mDNS): introduza o IP mostrado no ecrã da sala em **IP manual** e clique em **Usar este IP**.
4. **Escolha um modo de projeção**:
   - **Transmitir via Google Cast (Chrome)** *(recomendado)*: abre o Google Chrome; clique em **⋮ → Transmitir, guardar e partilhar → Transmitir…**, escolha **Origem: Transmitir ecrã** e selecione o ClickShare.
   - **Transmitir via Miracast (Wi-Fi Direct)**: inicia `gnome-network-displays`; selecione o ecrã sem fios da sala.
   - **Abrir interface Web do equipamento**: abre `http://<ip>` no navegador predefinido.
   - **Ligar ao Wi-Fi ClickShare**: liga via `nmcli` ao ponto de acesso `ClickShare-*` selecionado.
   - **Espelho Wayland (`wl-present`)**: duplica um ecrã ou zona para um monitor/projetor secundário sob `labwc` / wlroots.
5. **Ajuda → Manual do utilizador** (`F1`) e **Ajuda → Sobre** apresentam o guia, a versão, o commit/build Git, o programador e informações do sistema.

---

## Idiomas / Internacionalização

A partir da **v1.2.0**, o ClickShare LXQt suporta **7 idiomas**: `fr`, `en`, `es`, `de`, `it`, `nl`, `pt`.

- **Predefinido**: deteta automaticamente o idioma do sistema operativo (`LC_ALL`, `LC_MESSAGES`, `LANG`, `LANGUAGE`, `locale`, `QLocale`), com recurso a **inglês (`en`)** se o idioma não estiver traduzido.
- **Alteração manual**: utilize o menu **Idioma** para mudar instantaneamente sem reiniciar (preferência guardada em `~/.config/clickshare-lxqt/config.json`).

---

## Compatibilidade por modelo

| Série ClickShare | Google Cast (Chrome) | Miracast (Wi-Fi Direct) | Wi-Fi / Web |
|---|---|---|---|
| **C-5 / C-10** | ✅ Sim | ✅ Sim | ✅ Sim |
| **CX-20 / CX-30 / CX-50** | ✅ Sim | ✅ Sim | ✅ Sim |
| **CB Core / CB Pro** | ✅ Sim | ✅ Sim | ✅ Sim |
| **CSE-200 / CSE-800** | ⚠️ Conforme firmware | ⚠️ Conforme config. | ✅ Sim |
| **CS-100** | ❌ Não | ❌ Não | ✅ Apenas descoberta / Web |

---

## Limitações conhecidas

- **Protocolo proprietário fechado**: a Barco não publica uma especificação aberta nem um cliente Linux moderno. O protocolo nativo ClickShare (e o emparelhamento criptográfico do botão USB) é proprietário e encriptado.
- **Botão USB ClickShare**: a sua presença é detetada (`lsusb`, Barco VID `0600`), mas o executável Windows/macOS incluído não corre nativamente em Linux.
- **Redes empresariais (mDNS bloqueado)**: utilize **IP manual** ou **Miracast (Wi-Fi Direct)** se o tráfego multicast mDNS estiver bloqueado.
- **Configuração da unidade base**: Google Cast e Miracast têm de estar ativados pelo administrador de TI.

---

## Resolução de problemas

- **Nenhum dispositivo mDNS encontrado**: verifique se o Avahi está ativo:
  ```bash
  systemctl status avahi-daemon
  avahi-browse -rt _googlecast._tcp
  ```
- **Miracast não encontra nada**: confirme que o Wi-Fi está ligado e execute `gnome-network-displays` num terminal.
- **A interface Web recusa HTTP**: experimente `https://<ip>` no navegador (certificados autoassinados frequentes).

---

## Licença

Distribuído sob a [Licença MIT](LICENSE).
