#!/usr/bin/env python3
"""Rigenera i JSON dell'integrazione a partire da project_config.py.

    python tools/sync_config.py          # riscrive i file
    python tools/sync_config.py --check  # non scrive, esce con errore se i file non sono allineati
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG_PATH = next(ROOT.glob("custom_components/*/project_config.py"))

# project_config.py viene caricato dal percorso: cosi' non serve Home Assistant installato
spec = importlib.util.spec_from_file_location("project_config", CFG_PATH)
cfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cfg)

COMP = ROOT / "custom_components" / cfg.DOMAIN
if not COMP.is_dir():
    sys.exit(f"Cartella {COMP} non trovata: DOMAIN in project_config.py deve coincidere col nome della cartella")

repo_url = f"https://github.com/{cfg.GITHUB_OWNER}/{cfg.GITHUB_REPO}"


def config_block(t: dict) -> dict:
    return {
        "config": {
            "flow_title": t["flow_title"],
            "step": {"user": {"title": t["user_title"], "description": t["user_description"]}},
            "abort": {
                "already_configured": t["abort_already_configured"],
                "cannot_connect": t["abort_cannot_connect"],
                "auto_discovery": t["abort_auto_discovery"],
            },
        }
    }


files: dict[Path, dict] = {
    # hassfest vuole domain e name per primi, poi le chiavi in ordine alfabetico
    COMP / "manifest.json": {
        "domain": cfg.DOMAIN,
        "name": cfg.NAME,
        "categories": cfg.CATEGORIES,
        "codeowners": cfg.CODEOWNERS,
        "config_flow": True,
        "documentation": repo_url,
        "integration_type": cfg.INTEGRATION_TYPE,
        "iot_class": cfg.IOT_CLASS,
        "issue_tracker": f"{repo_url}/issues",
        "requirements": [],
        "version": cfg.VERSION,
        "zeroconf": cfg.ZEROCONF_TYPES,
    },
    ROOT / "hacs.json": {"name": cfg.NAME, "homeassistant": cfg.HA_MIN_VERSION},
    COMP / "strings.json": config_block(cfg.TRANSLATIONS["en"]),
}
for lang, texts in cfg.TRANSLATIONS.items():
    files[COMP / "translations" / f"{lang}.json"] = config_block(texts)

check = "--check" in sys.argv
stale = []
for path, data in files.items():
    new = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old != new:
        stale.append(path)
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(new, encoding="utf-8", newline="\n")

rel = lambda p: p.relative_to(ROOT)
if check:
    if stale:
        sys.exit("Non allineati con project_config.py:\n  " + "\n  ".join(str(rel(p)) for p in stale))
    print("OK: tutti i file sono allineati.")
else:
    print("Aggiornati:" if stale else "Nessuna modifica, era gia' tutto allineato.")
    for p in stale:
        print("  ", rel(p))
