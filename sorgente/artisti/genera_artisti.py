#!/usr/bin/env python3
"""Genera la pagina interna factoryarea.it/artisti (cartella artisti/ del repository).

Uso, dalla cartella del repository:
    python3 sorgente/artisti/genera_artisti.py                (pagina vera, dai dati di sorgente/artisti/dati.json)
    python3 sorgente/artisti/genera_artisti.py --esempio      (anteprima con storico inventato in anteprima-artisti/: MAI da pubblicare)

dati.json = {"aggiornato": "AAAA-MM-GG", "artisti": [{"nome", "spotify", "notizie", "date", "etichette": ["Estate 2027", "Sud Italia", ...],
             "storico": [{"data": "AAAA-MM-GG", "spotify": numero o null}, ...]}]}
Lo scrive ogni settimana l'aggiornamento automatico (vedi README, sezione "Pagina artisti").
Pagina interna: noindex, non collegata da nessuna pagina, fuori dalla sitemap, nessun servizio esterno.
"""
import hashlib, json, random, sys
from datetime import date, timedelta
from pathlib import Path

QUI = Path(__file__).resolve().parent
REPO = QUI.parent.parent
esempio = "--esempio" in sys.argv
OUT = REPO / ("anteprima-artisti" if esempio else "artisti")   # l'anteprima non va mai salvata su GitHub
dati = json.loads((QUI / "dati.json").read_text(encoding="utf-8"))

# Indirizzo del collegamento Apps Script del foglio che salva le richieste di nuovi artisti
# (scheda "Richieste"). Vuoto = modulo nascosto. Il codice dello script è in sorgente/artisti/richieste.gs.
ENDPOINT_RICHIESTE = "https://script.google.com/macros/s/AKfycbzzmoZ8gCn9qgGTWagoj6Y3SCdR2gDlCRGJmcQtVUO074QRSCmDHUe4X88gbNYqsvgPeQ/exec"

if esempio:  # storico inventato di 8 settimane, solo per vedere grafici e variazioni
    random.seed(7)
    fine = date.fromisoformat(dati["aggiornato"])
    for a in dati["artisti"]:
        ult = a["storico"][-1] if a["storico"] else {}
        serie, x = [], ult.get("spotify")
        for i in range(8):
            serie.append({"data": (fine - timedelta(weeks=i)).isoformat(), "spotify": round(x) if x else None})
            x = x / (1 + random.uniform(-0.05, 0.08)) if x else None
        a["storico"] = serie[::-1]
        if not a.get("notizie"): a["notizie"] = "Testo di esempio: qui compariranno le ultime notizie importanti trovate durante la settimana."
        if not a.get("date"): a["date"] = "Esempio: 14/03 Milano (Fabrique) · 21/03 Roma (Atlantico)"

CSS = """@font-face{font-family:"Inter";font-style:normal;font-weight:100 900;font-display:swap;src:url("../assets/fonts/inter-latin-wght-normal.woff2") format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Inter";font-style:normal;font-weight:100 900;font-display:swap;src:url("../assets/fonts/inter-latin-ext-wght-normal.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
:root{--blu:#0024ff;--blu2:#001bc4;--bianco:#fff;--t70:rgba(255,255,255,.72);--t50:rgba(255,255,255,.5);--linea:rgba(255,255,255,.22);--su:#5dffa8;--giu:#ffb3a8}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;background:var(--blu);color:var(--bianco);font-size:15px;line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:inherit}
.wrap{max-width:1180px;margin:0 auto;padding:28px 32px 60px}
.marchio{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--t70)}
h1{font-size:clamp(34px,6vw,64px);font-weight:500;letter-spacing:-.04em;line-height:1;margin:10px 0 8px}
.sotto{color:var(--t70)}
.esempio{background:#fff;color:var(--blu);font-weight:700;padding:10px 14px;border-radius:10px;margin:16px 0 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:26px 0 22px}
.tile{border:1px solid var(--linea);border-radius:14px;padding:14px 16px}
.tile h2{font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--t70);margin-bottom:8px}
.tile ol{list-style:none}
.tile li{display:flex;justify-content:space-between;gap:10px;padding:4px 0;border-top:1px solid var(--linea)}
.tile li:first-child{border-top:0}
.tile .vuoto{color:var(--t70);font-size:14px}
.barra{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}
.barra input,.barra select{font:inherit;color:var(--bianco);background:transparent;border:1px solid var(--linea);border-radius:999px;padding:9px 16px;min-height:42px}
.barra input{flex:1 1 220px}
.barra input::placeholder{color:var(--t50)}
.barra select{-webkit-appearance:none;appearance:none;cursor:pointer;padding-right:38px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.5l5 5 5-5' fill='none' stroke='%23fff' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 16px center;background-size:12px 8px}
.barra select option{color:#000}
.barra .n{color:var(--t70);font-size:14px;margin-left:auto}
.lista{border-top:1px solid var(--linea)}
.riga{border-bottom:1px solid var(--linea)}
.riga>button{all:unset;box-sizing:border-box;cursor:pointer;width:100%;display:grid;grid-template-columns:minmax(160px,1.4fr) 1fr 1.8fr 24px;gap:14px;align-items:center;padding:14px 4px}
.riga>button:hover{background:rgba(255,255,255,.06)}
.riga>button:focus-visible{outline:2px solid #fff;outline-offset:-2px}
.nome{font-size:18px;font-weight:500;letter-spacing:-.01em}
.etichette{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.etichetta{font-size:11px;font-weight:600;letter-spacing:.03em;color:var(--blu);background:#fff;border-radius:999px;padding:2px 9px;line-height:1.5}
.dato .et{display:block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--t50)}
.dato .v{font-size:17px;font-variant-numeric:tabular-nums}
.var{font-size:13px;font-weight:600;margin-left:6px;font-variant-numeric:tabular-nums}
.var.su{color:var(--su)} .var.giu{color:var(--giu)} .var.pari{color:var(--t70)}
.prossime{color:var(--t70);font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.freccia{transition:transform .2s;justify-self:end}
.riga.aperta .freccia{transform:rotate(90deg)}
.dett{display:none;padding:4px 4px 26px}
.riga.aperta .dett{display:block}
.grafici{display:grid;grid-template-columns:1fr;gap:14px;align-items:start}
.graf{border:1px solid var(--linea);border-radius:14px;padding:14px}
.graf h3{font-size:13px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--t70);display:flex;justify-content:space-between;gap:8px}
.graf h3 a{text-transform:none;letter-spacing:0;font-weight:500}
.graf-corpo{display:grid;grid-template-columns:minmax(0,2fr) minmax(240px,1fr);gap:28px;align-items:start}
.graf svg{display:block;width:100%;height:auto;margin-top:8px;overflow:visible}
.graf .nota{color:var(--t70);font-size:13px;margin-top:8px}
.settimane{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px;font-variant-numeric:tabular-nums}
.settimane td,.settimane th{padding:4px 0;border-top:1px solid var(--linea);text-align:right}
.settimane th{font-weight:500;color:var(--t50);text-align:right}
.settimane td:first-child,.settimane th:first-child{text-align:left}
.testi{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.testi h3{font-size:13px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--t70);margin-bottom:4px}
.testi p{white-space:pre-line}
.mancante{color:var(--t50)}
footer{margin-top:40px;color:var(--t70);font-size:13px}
.richiesta{background:#fff;color:var(--blu);border-radius:16px;margin:28px 0 26px}
.richiesta>summary{cursor:pointer;list-style:none;padding:18px 20px;font-size:18px;font-weight:600;display:flex;justify-content:space-between;align-items:center;gap:10px}
.richiesta>summary::-webkit-details-marker{display:none}
.richiesta>summary::after{content:"+";font-weight:400;font-size:26px;line-height:1}
.richiesta[open]>summary::after{content:"–"}
.richiesta>summary:focus-visible{outline:2px solid var(--blu);outline-offset:-4px;border-radius:16px}
.richiesta form{display:grid;grid-template-columns:1fr 1fr;gap:14px 16px;padding:0 20px 20px}
.richiesta label{display:block;font-size:13px;color:rgba(0,36,255,.75)}
.richiesta label.largo{grid-column:1/-1}
.richiesta input{display:block;width:100%;margin-top:6px;font:inherit;font-size:15px;color:var(--blu);background:#fff;border:1px solid rgba(0,36,255,.3);border-radius:10px;padding:10px 12px;min-height:44px}
.richiesta input::placeholder{color:rgba(0,36,255,.4)}
.richiesta input:focus-visible,.richiesta button:focus-visible{outline:2px solid var(--blu);outline-offset:2px}
.richiesta .obb{color:var(--blu);font-weight:500}
.richiesta button{font:inherit;font-weight:600;color:#fff;background:var(--blu);border:0;border-radius:999px;padding:12px 24px;cursor:pointer;justify-self:start}
.richiesta button[disabled]{opacity:.6;cursor:default}
.richiesta .esito{grid-column:1/-1;font-size:14px;min-height:1.4em}
.richiesta .esito.ok{color:#0a7a3e} .richiesta .esito.no{color:#c0262d}
@media (max-width:760px){.richiesta form{grid-template-columns:1fr}}
@media (max-width:760px){.wrap{padding:20px 16px 48px}.riga>button{grid-template-columns:1fr 1fr 18px;gap:6px 12px}.nome{grid-column:1/3;grid-row:1}.prossime{display:none}.freccia{grid-row:1;grid-column:3}.grafici,.testi,.graf-corpo{grid-template-columns:1fr}.graf-corpo{gap:0}}
@media (prefers-reduced-motion:reduce){.freccia{transition:none}}
"""

JS = r"""(function(){
"use strict";
var D = window.ARTISTI, L = D.artisti;
function fmt(n){ if(n==null||isNaN(n)) return "—"; var a=Math.abs(n), s=n<0?"-":"";
  function d1(x){ var t=(Math.round(x*10)/10).toFixed(1).replace(".",","); return t.slice(-2)===",0"?t.slice(0,-2):t; }
  if(a>=1e6) return s+d1(a/1e6)+"M"; if(a>=1e5) return s+Math.round(a/1e3)+"K"; if(a>=1e3) return s+d1(a/1e3)+"K"; return s+Math.round(a); }
function giorno(iso){ var p=iso.split("-"); return p[2]+"/"+p[1]; }
function ultimo(a,k){ for(var i=a.storico.length-1;i>=0;i--) if(a.storico[i][k]!=null) return {v:a.storico[i][k], i:i}; return null; }
function varia(a,k){ var u=ultimo(a,k); if(!u) return null; for(var i=u.i-1;i>=0;i--) if(a.storico[i][k]!=null){ var p=a.storico[i][k]; return {d:u.v-p, pc:p?(u.v-p)/p*100:null}; } return null; }
function badge(v){ if(!v) return ""; var c=v.d>0?"su":v.d<0?"giu":"pari", seg=v.d>0?"+":"";
  var pc=v.pc==null?"":" ("+seg+v.pc.toFixed(1).replace(".",",")+"%)"; return '<span class="var '+c+'">'+(v.d>0?"▲ ":v.d<0?"▼ ":"= ")+seg+fmt(v.d)+pc+"</span>"; }
function esc(s){ return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];}); }
function grafico(a,k,nome){
  var pts=a.storico.map(function(s){return {x:s.data,y:s[k]};}).filter(function(p){return p.y!=null;});
  if(!pts.length) return '<p class="nota">Nessun dato.</p>';
  var W=520,H=170,pl=6,pr=6,pt=18,pb=24, ys=pts.map(function(p){return p.y;}), mn=Math.min.apply(0,ys), mx=Math.max.apply(0,ys);
  if(mn===mx){ mn=mn*0.95; mx=mx*1.05||1; } var pad=(mx-mn)*0.12; mn-=pad; mx+=pad;
  function X(i){ return pts.length===1?W/2:pl+i*(W-pl-pr)/(pts.length-1); } function Y(v){ return pt+(1-(v-mn)/(mx-mn))*(H-pt-pb); }
  var line=pts.map(function(p,i){return (i?"L":"M")+X(i).toFixed(1)+" "+Y(p.y).toFixed(1);}).join(" ");
  var area=line+" L"+X(pts.length-1).toFixed(1)+" "+(H-pb)+" L"+X(0).toFixed(1)+" "+(H-pb)+" Z";
  var g='<div class="graf-corpo"><div><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Andamento '+nome+' settimana per settimana">';
  g+='<line x1="0" x2="'+W+'" y1="'+(H-pb)+'" y2="'+(H-pb)+'" stroke="rgba(255,255,255,.25)"/>';
  if(pts.length>1) g+='<path d="'+area+'" fill="rgba(255,255,255,.10)"/><path d="'+line+'" fill="none" stroke="#fff" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>';
  pts.forEach(function(p,i){ var last=i===pts.length-1;
    g+='<circle cx="'+X(i).toFixed(1)+'" cy="'+Y(p.y).toFixed(1)+'" r="'+(last?5:3.5)+'" fill="'+(last?"#fff":"#0024ff")+'" stroke="#fff" stroke-width="2"><title>'+giorno(p.x)+": "+fmt(p.y)+'</title></circle>';
    if(last||i===0) g+='<text x="'+X(i).toFixed(1)+'" y="'+(Y(p.y)-10).toFixed(1)+'" fill="#fff" font-size="13" font-weight="600" text-anchor="'+(pts.length===1?"middle":last?"end":"start")+'">'+fmt(p.y)+'</text>';
    if(pts.length<=10||i%2===0||last) g+='<text x="'+X(i).toFixed(1)+'" y="'+(H-6)+'" fill="rgba(255,255,255,.6)" font-size="11" text-anchor="'+(pts.length===1?"middle":i===0?"start":last?"end":"middle")+'">'+giorno(p.x)+'</text>'; });
  g+="</svg>";
  if(pts.length===1) g+='<p class="nota">Primo rilevamento: la curva e le variazioni compaiono dal prossimo aggiornamento settimanale.</p>';
  var righe=""; for(var i=pts.length-1;i>=0&&i>=pts.length-8;i--){ var v=i?{d:pts[i].y-pts[i-1].y,pc:pts[i-1].y?(pts[i].y-pts[i-1].y)/pts[i-1].y*100:null}:null;
    righe+="<tr><td>"+giorno(pts[i].x)+"</td><td>"+fmt(pts[i].y)+"</td><td>"+(v?badge(v):"—")+"</td></tr>"; }
  g+="</div>";
  return g+'<table class="settimane"><thead><tr><th>Settimana</th><th>Valore</th><th>Variazione</th></tr></thead><tbody>'+righe+"</tbody></table></div>";
}
function etichette(a){ var e=a.etichette||[]; return e.length?'<span class="etichette">'+e.map(function(x){return '<span class="etichetta">'+esc(x)+"</span>";}).join("")+"</span>":""; }
function link(u,t){ return u?'<a href="'+esc(u)+'" target="_blank" rel="noopener noreferrer">'+t+" ↗</a>":""; }
function riga(a,idx){
  var s=ultimo(a,"spotify");
  return '<div class="riga" data-i="'+idx+'"><button type="button" aria-expanded="false" aria-controls="d'+idx+'">'+
    '<span class="nome">'+esc(a.nome)+etichette(a)+'</span>'+
    '<span class="dato"><span class="et">Spotify · ascoltatori</span><span class="v">'+(s?fmt(s.v):'<span class="mancante">—</span>')+"</span>"+badge(varia(a,"spotify"))+"</span>"+
    '<span class="prossime">'+(a.date?esc(a.date):'<span class="mancante">Nessuna data annunciata</span>')+"</span>"+
    '<span class="freccia" aria-hidden="true">›</span></button><div class="dett" id="d'+idx+'"></div></div>';
}
function dettaglio(a){
  return '<div class="grafici"><div class="graf"><h3>Spotify · ascoltatori mensili '+link(a.spotify,"Apri")+"</h3>"+grafico(a,"spotify","Spotify")+"</div></div>"+
    '<div class="testi"><div><h3>Ultime notizie</h3><p>'+(a.notizie?esc(a.notizie):'<span class="mancante">Nessuna notizia di rilievo questa settimana.</span>')+"</p></div>"+
    '<div><h3>Prossime date</h3><p>'+(a.date?esc(a.date):'<span class="mancante">Nessuna data annunciata.</span>')+"</p></div></div>";
}
var lista=document.getElementById("lista"), q=document.getElementById("q"), ord=document.getElementById("ord"), fil=document.getElementById("fil"), n=document.getElementById("n");
var tutte=[]; L.forEach(function(a){ (a.etichette||[]).forEach(function(x){ if(tutte.indexOf(x)<0) tutte.push(x); }); });
tutte.sort().forEach(function(x){ var o=document.createElement("option"); o.value=x; o.textContent=x; fil.appendChild(o); });
function chiave(a,k){ if(k==="nome") return a.nome.toLowerCase(); var v=k.indexOf("var-")===0?varia(a,k.slice(4)):null;
  if(k.indexOf("var-")===0) return v&&v.pc!=null?v.pc:-Infinity;
  if(k.indexOf("num-")===0){ var w=varia(a,k.slice(4)); return w?w.d:-Infinity; }
  var u=ultimo(a,k); return u?u.v:-Infinity; }
function disegna(){
  var t=q.value.trim().toLowerCase(), k=ord.value, f=fil.value;
  var vis=L.map(function(a,i){return {a:a,i:i};}).filter(function(o){return (!t||o.a.nome.toLowerCase().indexOf(t)>=0)&&(!f||(o.a.etichette||[]).indexOf(f)>=0);});
  vis.sort(function(x,y){ var a=chiave(x.a,k), b=chiave(y.a,k); if(k==="nome") return a<b?-1:a>b?1:0; return b-a; });
  lista.innerHTML=vis.map(function(o){return riga(o.a,o.i);}).join("");
  n.textContent=vis.length+" artisti";
}
lista.addEventListener("click",function(e){ var b=e.target.closest(".riga>button"); if(!b) return; var r=b.parentNode, ap=!r.classList.contains("aperta");
  r.classList.toggle("aperta",ap); b.setAttribute("aria-expanded",ap); var d=r.querySelector(".dett"); if(ap&&!d.innerHTML) d.innerHTML=dettaglio(L[+r.dataset.i]); });
q.addEventListener("input",disegna); ord.addEventListener("change",disegna); fil.addEventListener("change",disegna);
disegna();
var mod=document.getElementById("richiesta-form");
if(mod){ mod.addEventListener("submit",function(e){ e.preventDefault();
  var es=document.getElementById("richiesta-esito"), bt=mod.querySelector("button");
  var v=function(n){return mod.elements[n].value.trim();};
  var sp=v("spotify");
  if(!/^https:\/\/open\.spotify\.com\/(intl-[a-z]{2}(-[a-z]{2})?\/)?artist\/[A-Za-z0-9]{22}/.test(sp)){ es.className="esito no"; es.textContent="Incolla il link del profilo Spotify dell'artista (open.spotify.com/artist/...)."; return; }
  bt.disabled=true; es.className="esito"; es.textContent="Invio in corso…";
  fetch(mod.dataset.endpoint,{method:"POST",body:JSON.stringify({artista:v("artista"),spotify:sp,risposta:v("risposta")}),credentials:"omit"})
    .then(function(r){return r.json();})
    .then(function(j){ es.className="esito "+(j.ok?"ok":"no"); es.textContent=j.messaggio||(j.ok?"Richiesta ricevuta.":"Richiesta non salvata."); if(j.ok) mod.reset(); })
    .catch(function(){ es.className="esito no"; es.textContent="Non sono riuscito a inviare la richiesta: controlla la connessione e riprova."; })
    .then(function(){ bt.disabled=false; });
}); }
})();
"""

def mese(iso):
    m = ["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"]
    d = date.fromisoformat(iso); return f"{d.day} {m[d.month-1]} {d.year}"

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "artisti.css").write_text("/* Pagina artisti: stile. Generato da sorgente/artisti/genera_artisti.py: non modificare a mano. */\n" + CSS, encoding="utf-8")
(OUT / "artisti.js").write_text("/* Pagina artisti. Generato da sorgente/artisti/genera_artisti.py: non modificare a mano. */\n" + JS, encoding="utf-8")
(OUT / "dati.js").write_text("/* Dati degli artisti, aggiornati ogni settimana dal foglio Google. Generato: non modificare a mano. */\nwindow.ARTISTI = "
                             + json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
ver = lambda f: f + "?v=" + hashlib.sha256((OUT / f).read_bytes()).hexdigest()[:10]
MODULO = "" if not ENDPOINT_RICHIESTE else f"""  <details class="richiesta">
    <summary>Richiedi un nuovo artista</summary>
    <form id="richiesta-form" data-endpoint="{ENDPOINT_RICHIESTE}" novalidate>
      <label>Nome dell'artista <span class="obb">(obbligatorio, scritto correttamente)</span>
        <input name="artista" required maxlength="80" autocomplete="off" placeholder="Es. Venerus"></label>
      <label>Link al profilo Spotify <span class="obb">(obbligatorio)</span>
        <input name="spotify" type="url" required inputmode="url" autocomplete="off" placeholder="https://open.spotify.com/artist/..."></label>
      <label>Qual è il nome del guardiano del S. Giovanni? <span class="obb">(obbligatorio)</span>
        <input name="risposta" required autocomplete="off" autocapitalize="off" spellcheck="false"></label>
      <button type="submit">Invia la richiesta</button>
      <p class="esito" id="richiesta-esito" role="status" aria-live="polite"></p>
    </form>
  </details>
"""
CONNECT = "'none'" if not ENDPOINT_RICHIESTE else "https://script.google.com https://script.googleusercontent.com"
html = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src {CONNECT}; frame-src 'none'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests">
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#0024ff">
<title>Artisti · andamento settimanale · Factory Area</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{ver('artisti.css')}">
</head>
<body>
<main class="wrap">
  <div class="marchio">Factory Area · uso interno</div>
  <h1>Artisti</h1>
  <p class="sotto">Andamento settimanale degli ascoltatori su Spotify · aggiornato al {mese(dati['aggiornato'])} · tocca un artista per vedere la curva</p>
  {'<p class="esempio">ANTEPRIMA CON DATI DI ESEMPIO: curve, variazioni, notizie e date sono inventati per mostrare la grafica.</p>' if esempio else ''}
{MODULO}  <div class="barra">
    <input id="q" type="search" placeholder="Cerca un artista…" aria-label="Cerca un artista" autocomplete="off">
    <select id="ord" aria-label="Ordina per">
      <option value="spotify">Più ascoltati su Spotify</option>
      <option value="var-spotify">Crescita Spotify (%)</option>
      <option value="num-spotify">Crescita Spotify (ascoltatori)</option>
      <option value="nome">Nome (A-Z)</option>
    </select>
    <select id="fil" aria-label="Mostra">
      <option value="">Tutti gli artisti</option>
    </select>
    <span class="n" id="n"></span>
  </div>
  <div class="lista" id="lista"></div>
  <footer>Dati pubblici di Spotify (ascoltatori mensili, arrotondati), rilevati una volta a settimana. · <a href="/privacy/#artisti">Informativa privacy</a></footer>
</main>
<script src="{ver('dati.js')}"></script>
<script src="{ver('artisti.js')}"></script>
</body>
</html>
"""
(OUT / "index.html").write_text(html, encoding="utf-8")
print("Pagina artisti:", OUT, "-", len(dati["artisti"]), "artisti", "(ESEMPIO)" if esempio else "")
