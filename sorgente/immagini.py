#!/usr/bin/env python3
"""Crea le versioni AVIF e WebP delle foto delle edizioni (1024, 1536 e 2048 px sul lato lungo).

Uso, dalla cartella del repository:  python3 sorgente/immagini.py
Parte dai JPEG `assets/img/edizioni/<anno>/<nome>-2048.jpg` (o -1024.jpg se manca il 2048) e
salta i file già fatti. I JPEG restano come riserva per i browser che non leggono AVIF/WebP.
Serve Pillow con supporto AVIF (pip install pillow). Dopo, rigenera le pagine con genera.py.
"""
from pathlib import Path
from PIL import Image

RADICE = Path(__file__).resolve().parent.parent / "assets/img/edizioni"
MISURE = (1024, 1536, 2048)
FORMATI = {"avif": dict(format="AVIF", quality=55, speed=4), "webp": dict(format="WEBP", quality=80, method=6)}

fatti = 0
for cartella in sorted(p for p in RADICE.iterdir() if p.is_dir()):
    nomi = sorted({f.name.rsplit("-", 1)[0] for f in cartella.glob("*.jpg")})
    for nome in nomi:
        sorgente = cartella / f"{nome}-2048.jpg"
        if not sorgente.exists():
            sorgente = cartella / f"{nome}-1024.jpg"
        im = Image.open(sorgente).convert("RGB")
        lato = max(im.size)
        for i, m in enumerate(MISURE):
            if i and MISURE[i - 1] >= lato:
                continue  # niente ingrandimenti: la foto è già più piccola della misura precedente
            k = min(1.0, m / lato)
            ridotta = im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            for est, opzioni in FORMATI.items():
                dest = cartella / f"{nome}-{m}.{est}"
                if dest.exists():
                    continue
                ridotta.save(dest, **opzioni)
                fatti += 1
print(f"file creati: {fatti}")
