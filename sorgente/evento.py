"""[evento-temporaneo] Evento "Risonanze. Eco tra generazioni" in cima alla home.

Fino all'8/1/2027: la home si apre con l'evento (stile del manifesto) e la barra bianca, il
pulsante Tickets non c'è in nessuna pagina, e in home c'è la sezione Mixcloud (con il link
nel footer). Il 9/1/2027 il flusso "Fine evento" annulla i commit marcati [evento-temporaneo]
e toglie tutto: questo file, assets/evento/, Mixcloud e le poche righe in genera.py.
Anteprima di un altro giorno: FA_OGGI=2027-01-10 python3 sorgente/genera.py
"""
import html
import os
from datetime import date, datetime
from zoneinfo import ZoneInfo

OGGI = date.fromisoformat(os.environ["FA_OGGI"]) if os.environ.get("FA_OGGI") else datetime.now(ZoneInfo("Europe/Rome")).date()
ATTIVO = OGGI <= date(2027, 1, 8)
EXT = 'target="_blank" rel="noopener noreferrer"'

EVENTO = {
    "titolo_righe": ["Risonanze.", "Eco tra", "generazioni"],
    "artisti": "Godblesscomputers & Fabio Nirta",
    "sottotitolo": "Percorso sonoro Mimmo Rotella",
    "testo": "Un percorso sonoro inedito, ideato da Godblesscomputers e Fabio Nirta, in dialogo con le opere del maestro Rotella all’interno del museo.",
    "quando": "28.12.26 · Complesso Monumentale del San Giovanni, Catanzaro",
    "quando_tel": "28.12.26 · Complesso Monumentale del S. Giovanni, Catanzaro",  # al posto del sottotitolo su telefono
    "programma": [
        ("18:00", "Talk “Senza filtro”", "Ingresso libero"),
        ("19:00", "Percorso sonoro, primo turno", "Su prenotazione"),
        ("20:00", "Percorso sonoro, secondo turno", "Su prenotazione"),
        ("22:00", "DJ set nel chiostro", ""),
    ],
    "info": ["Ingresso gratuito. Accesso alla mostra su prenotazione.", "Corso Giuseppe Mazzini 4, 88100 Catanzaro"],
    "prenota": "https://www.eventbrite.it/e/biglietti-godblesscomputersfabio-nirta-percorso-sonoro-mimmo-rotella-monumentale-2006639095552",
    "prenota_fino": "2026-12-28",   # dopo questo giorno il pulsante Prenota si nasconde da solo
}

# Righe aggiunte nel <head> della home: stile e script dell'evento, copertina in anticipo
HEAD = """  <link rel="preload" href="assets/evento/risonanze-poster.webp" as="image" fetchpriority="high">
  <link rel="stylesheet" href="assets/evento/evento.css">
  <script src="assets/evento/evento.js" defer></script>
"""


def esc(s):
    return html.escape(s, quote=True)


def sezione():
    ev = EVENTO
    righe = "\n".join(
        f'          <li><span class="evento__ora">{esc(ora)}</span><span>{esc(cosa)}'
        + (f' <span class="evento__nota">{esc(nota)}</span>' if nota else "") + "</span></li>"
        for ora, cosa, nota in ev["programma"])
    return f"""    <section class="evento" aria-labelledby="evento-titolo">
      <div class="evento__testo">
        <p class="evento__quando">{esc(ev['quando'])}</p>
        <h1 class="evento__titolo" id="evento-titolo">{"<br>".join(esc(r) for r in ev['titolo_righe'])}</h1>
        <p class="evento__artisti">{esc(ev['artisti'])}</p>
        <p class="evento__sotto"><span class="evento__solo-pc">{esc(ev['sottotitolo'])}</span><span class="evento__solo-tel">{esc(ev['quando_tel'])}</span></p>
        <p class="evento__descr">{esc(ev['testo'])}</p>
        <a class="evento__btn" href="{ev['prenota']}" {EXT} data-fino="{ev['prenota_fino']}">Prenota su Eventbrite</a>
        <ul class="evento__programma" aria-label="Programma">
{righe}
        </ul>
        <p class="evento__info">{"<br>".join(esc(r) for r in ev['info'])}</p>
      </div>
      <div class="evento__media">
        <video class="evento__video" data-evento-video autoplay muted loop playsinline preload="metadata" disablepictureinpicture disableremoteplayback
               poster="assets/evento/risonanze-poster.webp" width="1080" height="1350" aria-hidden="true" tabindex="-1">
          <source src="assets/evento/risonanze.mp4" type="video/mp4">
        </video>
      </div>
    </section>
"""
