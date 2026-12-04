// Écrans locaux de l'application (version d'essai : adresse demandée et gardée ; erreur de réseau).
(function () {
  var KEY = "dalil-url";
  var saved = localStorage.getItem(KEY);
  var page = location.pathname.split("/").pop() || "index.html";
  var go = function (u) { location.replace(u); };

  if (page === "erreur.html") {
    // Version commerciale : l'adresse fixe est celle que Capacitor rechargera ; version d'essai : l'adresse gardée.
    document.getElementById("retry").onclick = function () { saved ? go(saved) : history.back(); };
    if (saved) document.getElementById("change").hidden = false;
    return;
  }

  var changing = /[?&]changer=1/.test(location.search);
  if (saved && !changing) return go(saved);
  var input = document.getElementById("url");
  if (saved) input.value = saved;
  document.getElementById("f").onsubmit = function (e) {
    e.preventDefault();
    var v = input.value.trim().replace(/\/+$/, "");
    if (!/^https?:\/\//i.test(v)) v = "https://" + v;
    try { new URL(v); } catch (_) { document.getElementById("err").hidden = false; return; }
    localStorage.setItem(KEY, v);
    go(v);
  };
})();
