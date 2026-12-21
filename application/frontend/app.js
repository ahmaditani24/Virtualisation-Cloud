let API_URL = "";
if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
  API_URL = "http://localhost:5000";
}

function remplir(id, mesures) {
  let lignes = "<tr><th>Date</th><th>Capteur</th><th>Type</th><th>Valeur</th><th>Anomalie</th></tr>";
  for (const mesure of mesures) {
    let anomalie = "non";
    if (mesure.anomalie) {
      anomalie = "oui";
    }
    lignes += "<tr><td>" + mesure.timestamp + "</td><td>" + mesure.sensor_id + "</td><td>" + mesure.type + "</td><td>" + mesure.value + " " + mesure.unit + "</td><td>" + anomalie + "</td></tr>";
  }
  document.getElementById(id).innerHTML = lignes;
}

async function charger() {
  document.getElementById("status").textContent = "Chargement…";
  try {
    const reponse = await fetch(API_URL + "/api/measurements");
    const data = await reponse.json();

    const anomalies = [];
    for (const type of ["temperature", "humidity", "air_quality"]) {
      remplir(type, data[type]);
      for (const mesure of data[type]) {
        if (mesure.anomalie) {
          anomalies.push(mesure);
        }
      }
    }
    remplir("anomalies", anomalies);

    document.getElementById("status").textContent = "OK";
  } catch (erreur) {
    document.getElementById("status").textContent = "Erreur : " + erreur.message;
  }
}

charger();
setInterval(charger, 10000);