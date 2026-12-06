/* Pagina artisti. Generato da sorgente/artisti/genera_artisti.py: non modificare a mano. */
(function(){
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
  var g='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Andamento '+nome+' settimana per settimana">';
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
  return g+'<table class="settimane"><thead><tr><th>Settimana</th><th>Valore</th><th>Variazione</th></tr></thead><tbody>'+righe+"</tbody></table>";
}
function link(u,t){ return u?'<a href="'+esc(u)+'" target="_blank" rel="noopener noreferrer">'+t+" ↗</a>":""; }
function riga(a,idx){
  var s=ultimo(a,"spotify"), t=ultimo(a,"tiktok");
  return '<div class="riga" data-i="'+idx+'"><button type="button" aria-expanded="false" aria-controls="d'+idx+'">'+
    '<span class="nome">'+esc(a.nome)+'</span>'+
    '<span class="dato"><span class="et">Spotify · ascoltatori</span><span class="v">'+(s?fmt(s.v):'<span class="mancante">—</span>')+"</span>"+badge(varia(a,"spotify"))+"</span>"+
    '<span class="dato"><span class="et">TikTok · follower</span><span class="v">'+(t?fmt(t.v):'<span class="mancante">—</span>')+"</span>"+badge(varia(a,"tiktok"))+"</span>"+
    '<span class="prossime">'+(a.date?esc(a.date):'<span class="mancante">Nessuna data annunciata</span>')+"</span>"+
    '<span class="freccia" aria-hidden="true">›</span></button><div class="dett" id="d'+idx+'"></div></div>';
}
function dettaglio(a){
  return '<div class="grafici"><div class="graf"><h3>Spotify · ascoltatori mensili '+link(a.spotify,"Apri")+"</h3>"+grafico(a,"spotify","Spotify")+'</div>'+
    '<div class="graf"><h3>TikTok · follower '+link(a.tiktok,"Apri")+"</h3>"+(a.tiktok||ultimo(a,"tiktok")?grafico(a,"tiktok","TikTok"):'<p class="nota">Profilo TikTok non trovato.</p>')+"</div></div>"+
    '<div class="testi"><div><h3>Ultime notizie</h3><p>'+(a.notizie?esc(a.notizie):'<span class="mancante">Nessuna notizia di rilievo questa settimana.</span>')+"</p></div>"+
    '<div><h3>Prossime date</h3><p>'+(a.date?esc(a.date):'<span class="mancante">Nessuna data annunciata.</span>')+"</p></div></div>";
}
var lista=document.getElementById("lista"), q=document.getElementById("q"), ord=document.getElementById("ord"), n=document.getElementById("n");
function chiave(a,k){ if(k==="nome") return a.nome.toLowerCase(); var v=k.indexOf("var-")===0?varia(a,k.slice(4)):null;
  if(k.indexOf("var-")===0) return v&&v.pc!=null?v.pc:-Infinity; var u=ultimo(a,k); return u?u.v:-Infinity; }
function disegna(){
  var t=q.value.trim().toLowerCase(), k=ord.value;
  var vis=L.map(function(a,i){return {a:a,i:i};}).filter(function(o){return !t||o.a.nome.toLowerCase().indexOf(t)>=0;});
  vis.sort(function(x,y){ var a=chiave(x.a,k), b=chiave(y.a,k); if(k==="nome") return a<b?-1:a>b?1:0; return b-a; });
  lista.innerHTML=vis.map(function(o){return riga(o.a,o.i);}).join("");
  n.textContent=vis.length+" artisti";
}
lista.addEventListener("click",function(e){ var b=e.target.closest(".riga>button"); if(!b) return; var r=b.parentNode, ap=!r.classList.contains("aperta");
  r.classList.toggle("aperta",ap); b.setAttribute("aria-expanded",ap); var d=r.querySelector(".dett"); if(ap&&!d.innerHTML) d.innerHTML=dettaglio(L[+r.dataset.i]); });
q.addEventListener("input",disegna); ord.addEventListener("change",disegna);
function top(k){ var c=L.map(function(a){return {a:a,v:varia(a,k)};}).filter(function(o){return o.v&&o.v.pc!=null;});
  if(!c.length) return '<p class="vuoto">Le variazioni compaiono dal prossimo aggiornamento settimanale.</p>';
  c.sort(function(x,y){return y.v.pc-x.v.pc;}); return "<ol>"+c.slice(0,5).map(function(o){return "<li><span>"+esc(o.a.nome)+"</span>"+badge(o.v)+"</li>";}).join("")+"</ol>"; }
document.getElementById("top-sp").innerHTML=top("spotify"); document.getElementById("top-tt").innerHTML=top("tiktok");
disegna();
var mod=document.getElementById("richiesta-form");
if(mod){ mod.addEventListener("submit",function(e){ e.preventDefault();
  var es=document.getElementById("richiesta-esito"), bt=mod.querySelector("button");
  var v=function(n){return mod.elements[n].value.trim();};
  var sp=v("spotify"), tt=v("tiktok");
  if(!/^https:\/\/open\.spotify\.com\/(intl-[a-z]{2}(-[a-z]{2})?\/)?artist\/[A-Za-z0-9]{22}/.test(sp)){ es.className="esito no"; es.textContent="Incolla il link del profilo Spotify dell'artista (open.spotify.com/artist/...)."; return; }
  if(tt&&!/^https:\/\/(www\.)?tiktok\.com\/@[A-Za-z0-9._]{2,30}/.test(tt)){ es.className="esito no"; es.textContent="Il link TikTok deve essere quello di un profilo (tiktok.com/@nome)."; return; }
  bt.disabled=true; es.className="esito"; es.textContent="Invio in corso…";
  fetch(mod.dataset.endpoint,{method:"POST",body:JSON.stringify({artista:v("artista"),spotify:sp,tiktok:tt,risposta:v("risposta")}),credentials:"omit"})
    .then(function(r){return r.json();})
    .then(function(j){ es.className="esito "+(j.ok?"ok":"no"); es.textContent=j.messaggio||(j.ok?"Richiesta ricevuta.":"Richiesta non salvata."); if(j.ok) mod.reset(); })
    .catch(function(){ es.className="esito no"; es.textContent="Non sono riuscito a inviare la richiesta: controlla la connessione e riprova."; })
    .then(function(){ bt.disabled=false; });
}); }
})();
