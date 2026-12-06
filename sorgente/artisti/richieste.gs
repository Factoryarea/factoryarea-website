/**
 * Factory Area - richieste di nuovi artisti dalla pagina factoryarea.it/artisti
 * Da incollare nel foglio "Artisti - monitoraggio settimanale": Estensioni > Apps Script.
 * Scrive ogni richiesta valida nella scheda "Richieste" (Data richiesta | Artista | Spotify | TikTok | Stato).
 * L'aggiornamento del lunedì la legge, aggiunge l'artista e compila la colonna Stato.
 */
const RISPOSTA = "...";          // la risposta vera è solo nello script dentro il foglio, non qui (repository pubblico)
const MASSIMO_AL_GIORNO = 30;     // limite di sicurezza contro gli invii ripetuti
const SCHEDA = "Richieste";

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    const d = JSON.parse((e && e.postData && e.postData.contents) || "{}");
    const artista = pulisci(d.artista, 80);
    const spotify = pulisci(d.spotify, 300);
    const tiktok = pulisci(d.tiktok, 300);
    if (normalizza(d.risposta) !== normalizza(RISPOSTA)) return risposta(false, "La risposta alla domanda non è corretta.");
    if (artista.length < 2) return risposta(false, "Scrivi il nome dell'artista.");
    if (!/^https:\/\/open\.spotify\.com\/(intl-[a-z]{2}(-[a-z]{2})?\/)?artist\/[A-Za-z0-9]{22}([?#].*)?$/.test(spotify))
      return risposta(false, "Il link Spotify deve essere quello del profilo dell'artista (open.spotify.com/artist/...).");
    if (tiktok && !/^https:\/\/(www\.)?tiktok\.com\/@[A-Za-z0-9._]{2,30}\/?([?#].*)?$/.test(tiktok))
      return risposta(false, "Il link TikTok deve essere quello di un profilo (tiktok.com/@nome).");
    const foglio = SpreadsheetApp.getActive().getSheetByName(SCHEDA);
    const oggi = Utilities.formatDate(new Date(), "Europe/Rome", "dd/MM/yyyy");
    const righe = foglio.getLastRow() > 1 ? foglio.getRange(2, 1, foglio.getLastRow() - 1, 3).getDisplayValues() : [];
    if (righe.filter(r => String(r[0]).indexOf(oggi) === 0).length >= MASSIMO_AL_GIORNO)
      return risposta(false, "Troppe richieste oggi: riprova domani.");
    const id = spotify.match(/artist\/([A-Za-z0-9]{22})/)[1];
    if (righe.some(r => String(r[2]).indexOf(id) >= 0)) return risposta(true, "Questo artista era già stato richiesto: verrà aggiunto lunedì.");
    foglio.appendRow([Utilities.formatDate(new Date(), "Europe/Rome", "dd/MM/yyyy HH:mm"), artista, spotify, tiktok, ""]);
    return risposta(true, "Richiesta ricevuta: l'artista verrà aggiunto con l'aggiornamento di lunedì.");
  } catch (err) {
    return risposta(false, "Errore nel salvataggio, riprova più tardi.");
  } finally {
    try { lock.releaseLock(); } catch (x) {}
  }
}

function pulisci(v, max) {
  let s = String(v == null ? "" : v).trim().replace(/[\u0000-\u001f]/g, "").slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;   // niente formule nel foglio
  return s;
}
function normalizza(v) {
  return String(v == null ? "" : v).normalize("NFD").replace(/[̀-ͯ]/g, "").trim().toLowerCase();
}
function risposta(ok, messaggio) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok, messaggio: messaggio })).setMimeType(ContentService.MimeType.JSON);
}
