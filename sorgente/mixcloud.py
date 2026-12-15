#!/usr/bin/env python3
"""[evento-temporaneo, fino all'8/1/2027] Scarica dall'API pubblica di Mixcloud gli ultimi mix di Factory Area per la home.

Uso, dalla cartella del repository:  python3 sorgente/mixcloud.py
Scrive sorgente/mixcloud.json e salva le copertine in assets/img/mixcloud/ (JPEG e WebP):
così la pagina non carica niente da Mixcloud (nessun cookie, nessun servizio esterno) e
ogni mix porta alla sua pagina su Mixcloud. Poi rigenera le pagine con genera.py.
Lo lancia ogni settimana il flusso "Aggiorna home" (.github/workflows/aggiorna-home.yml).
"""
import io, json, re, urllib.request
from pathlib import Path
from PIL import Image

QUI = Path(__file__).resolve().parent
COPERTINE = QUI.parent / "assets/img/mixcloud"
API = "https://api.mixcloud.com/factoryarea/cloudcasts/?limit=6"
UA = {"User-Agent": "factoryarea.it (aggiornamento sito)"}


def scarica(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def main():
    dati = json.loads(scarica(API))
    mix = []
    COPERTINE.mkdir(parents=True, exist_ok=True)
    for c in dati.get("data", [])[:6]:
        nome = re.sub(r"[^a-z0-9-]+", "-", c["slug"].lower()).strip("-")[:80]
        img = c.get("pictures", {})
        url_img = img.get("640wx640h") or img.get("extra_large") or img.get("large")
        if url_img and not (COPERTINE / f"{nome}.jpg").exists():
            try:
                im = Image.open(io.BytesIO(scarica(url_img))).convert("RGB")
                im.thumbnail((640, 640))
                im.save(COPERTINE / f"{nome}.jpg", quality=82)
                im.save(COPERTINE / f"{nome}.webp", quality=80)
            except Exception as err:  # copertina non scaricabile: il mix compare senza
                print(f"copertina non scaricata ({c['name']}): {err}")
                url_img = None
        mix.append({
            "nome": c["name"], "url": c["url"], "data": c["created_time"][:10],
            "durata": c.get("audio_length") or 0,
            "copertina": f"{nome}" if url_img else "",
        })
    usate = {m["copertina"] for m in mix}
    for f in COPERTINE.glob("*"):  # copertine dei mix non più in elenco
        if f.stem not in usate:
            f.unlink()
    (QUI / "mixcloud.json").write_text(json.dumps(mix, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"mixcloud.json: {len(mix)} mix")


if __name__ == "__main__":
    main()
