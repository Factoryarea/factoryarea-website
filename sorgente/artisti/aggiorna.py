#!/usr/bin/env python3
"""Aggiornamento settimanale degli artisti (lo lancia GitHub Actions, flusso "Aggiorna artisti").

Legge sorgente/artisti/profili.json (scritto dall'attività settimanale di Claude a partire dal foglio
Google) e per ogni artista legge dai server di GitHub:
  - ascoltatori mensili Spotify (dalla pagina pubblica dell'artista, arrotondati come su Spotify);
  - follower TikTok (dalla pagina pubblica del profilo);
  - titoli di Google News degli ultimi 7 giorni che contengono il nome dell'artista;
  - prossime date da Bandsintown.
Scrive tutto in sorgente/artisti/candidati.json. Se profili.json ha "registra": true aggiunge (o
sostituisce, se la data c'è già) la settimana nello storico di dati.json, copia link, notizie e date
e rigenera la pagina. Con "registra": false è solo una prova: dati.json e la pagina non cambiano.
"""
import html as H, json, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

QUI = Path(__file__).resolve().parent
P = json.loads((QUI / "profili.json").read_text(encoding="utf-8"))
BR = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
norm = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower())

def get(url, ua=BR, tent=3):
    for t in range(tent):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Language": "it,en;q=0.8"})
            with urllib.request.urlopen(req, timeout=25) as r: return r.read().decode("utf-8", "replace")
        except Exception:
            if t == tent - 1: raise
            time.sleep(3 * (t + 1))

def numero(s):
    m = re.match(r"^([\d.,]+)\s*([KM]?)$", s.strip().upper())
    if not m: return None
    v = m.group(1).replace(",", "") if m.group(2) else m.group(1).replace(",", "").replace(".", "")
    return int(round(float(v) * {"K": 1e3, "M": 1e6, "": 1}[m.group(2)]))

def spotify(url):
    i = re.search(r"artist/([A-Za-z0-9]{22})", url or "")
    if not i: return None
    h = get("https://open.spotify.com/artist/" + i.group(1), ua="facebookexternalhit/1.1")
    m = re.search(r"Artist · ([0-9.,]+[KM]?) monthly listeners", h)
    return numero(m.group(1)) if m else None

def tiktok(url):
    u = re.search(r"tiktok\.com/@([A-Za-z0-9._]+)", url or "")
    if not u: return None
    f = re.search(r'"followerCount":(\d+)', get("https://www.tiktok.com/@" + u.group(1)))
    return int(f.group(1)) if f else None

def notizie(nome):
    q = urllib.parse.quote(f'"{nome}" when:7d')
    x = get(f"https://news.google.com/rss/search?q={q}&hl=it&gl=IT&ceid=IT:it")
    out, limite = [], datetime.now(timezone.utc) - timedelta(days=8)
    for it in re.findall(r"<item>(.*?)</item>", x, re.S)[:12]:
        t = H.unescape(re.sub(r"<[^>]+>", "", (re.search(r"<title>(.*?)</title>", it, re.S) or [None, ""])[1]))
        l = (re.search(r"<link>(.*?)</link>", it, re.S) or [None, ""])[1].strip()
        d = (re.search(r"<pubDate>(.*?)</pubDate>", it, re.S) or [None, ""])[1]
        try: dt = parsedate_to_datetime(d)
        except Exception: dt = None
        if norm(nome) in norm(t) and (dt is None or dt >= limite):
            out.append({"titolo": t[:180], "link": l, "data": dt.date().isoformat() if dt else ""})
    return out[:5]

def concerti(nome):
    try:
        j = json.loads(get("https://rest.bandsintown.com/artists/" + urllib.parse.quote(nome) + "/events?app_id=factoryarea&date=upcoming"))
    except Exception as e: return {"errore": str(e)[:80]}
    if not isinstance(j, list): return {"errore": str(j)[:80]}
    return [{"data": e.get("datetime", "")[:10], "luogo": (e.get("venue") or {}).get("name", ""),
             "citta": (e.get("venue") or {}).get("city", ""), "paese": (e.get("venue") or {}).get("country", ""),
             "link": e.get("url", "")} for e in j[:12]]

cand = {"settimana": P["settimana"], "artisti": {}}
for a in P["artisti"]:
    r = {}
    for k, f in (("spotify", spotify), ("tiktok", tiktok)):
        try: r[k] = f(a.get(k))
        except Exception as e: r[k] = None; r[k + "_errore"] = str(e)[:80]
    try: r["notizie"] = notizie(a["nome"])
    except Exception as e: r["notizie"] = []; r["notizie_errore"] = str(e)[:80]
    r["concerti"] = concerti(a["nome"])
    cand["artisti"][a["nome"]] = r
    print(a["nome"], r.get("spotify"), r.get("tiktok"), len(r["notizie"]),
          len(r["concerti"]) if isinstance(r["concerti"], list) else r["concerti"], flush=True)
    time.sleep(1)
(QUI / "candidati.json").write_text(json.dumps(cand, ensure_ascii=False, indent=1), encoding="utf-8")

if P.get("registra"):
    D = json.loads((QUI / "dati.json").read_text(encoding="utf-8"))
    vecchi = {a["nome"]: a for a in D["artisti"]}
    nuovi = []
    for a in P["artisti"]:
        v = vecchi.get(a["nome"], {"storico": []})
        r = cand["artisti"][a["nome"]]
        st = [s for s in v["storico"] if s["data"] != P["settimana"]]
        if P.get("mantieni_numeri") and len(st) < len(v["storico"]):   # stessa settimana: tieni i numeri già registrati
            st = v["storico"]
        else:
            st.append({"data": P["settimana"], "spotify": r["spotify"], "tiktok": r["tiktok"]})
        nuovi.append({"nome": a["nome"], "spotify": a.get("spotify", ""), "tiktok": a.get("tiktok", ""),
                      "notizie": a.get("notizie", ""), "date": a.get("date", ""), "storico": sorted(st, key=lambda s: s["data"])})
    D["aggiornato"], D["artisti"] = P["settimana"], nuovi
    (QUI / "dati.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run([sys.executable, str(QUI / "genera_artisti.py")], check=True)
print("Fatto. registra =", bool(P.get("registra")))
