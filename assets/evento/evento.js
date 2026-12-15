/* EVENTO TEMPORANEO IN HOME [evento-temporaneo]: l'animazione del manifesto resta ferma
   con "riduci movimento"; il pulsante Prenota sparisce dopo il giorno dell'evento. */
(function () {
  "use strict";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var eventoVideo = document.querySelector("[data-evento-video]");
  if (eventoVideo && reduceMotion) {
    eventoVideo.removeAttribute("autoplay");
    eventoVideo.pause();
  }
  document.querySelectorAll("[data-fino]").forEach(function (el) {
    var fine = new Date(el.getAttribute("data-fino") + "T23:59:59+01:00");
    if (Date.now() > fine.getTime()) el.hidden = true;
  });
})();
