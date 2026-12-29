"""ClickShare LXQt — Client de projection Linux natif LXQt (PyQt6)."""

from __future__ import annotations

import os
from pathlib import Path
import platform
import subprocess

__app_name__ = "ClickShare LXQt"
__version__ = "1.2.0"
__author__ = "ftiers"
__repo_url__ = "https://github.com/ftiers/clickshare-lxqt"
__license__ = "MIT"


def get_build_info() -> dict[str, str]:
    """Retourne les informations de build / commit git et d'environnement."""
    from .i18n import tr

    repo_dir = Path(__file__).resolve().parent.parent
    commit = tr("unknown")
    build_date = tr("unknown_f")
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_dir), "log", "-1", "--format=%h|%cs"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if proc.returncode == 0 and "|" in proc.stdout:
            commit, build_date = proc.stdout.strip().split("|", 1)
    except Exception:
        pass

    desktop = os.environ.get("XDG_CURRENT_DESKTOP", tr("unknown"))
    session = os.environ.get("XDG_SESSION_TYPE", tr("unknown"))
    return {
        "commit": commit,
        "build_date": build_date,
        "python": platform.python_version(),
        "system": f"{platform.system()} {platform.release()}",
        "desktop": f"{desktop} ({session})",
    }
