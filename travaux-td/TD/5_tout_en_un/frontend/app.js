let API_URL = "";
if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
  API_URL = "http://localhost:5000";
}
async function appel(methode, route) {
  document.getElementById("status").textContent = "Chargement…";
  try {
    const reponse = await fetch(API_URL + route, { method: methode });
    const data = await reponse.json();
    document.getElementById("valeur").textContent = data.compteur;
    document.getElementById("status").textContent = "OK";
  } catch (erreur) {
    document.getElementById("status").textContent = "Erreur : " + erreur.message;
  }
}

function lire() { appel("GET", "/api/cpt"); }
function incr() { appel("POST", "/api/incr"); }
function decr() { appel("POST", "/api/decr"); }

lire();