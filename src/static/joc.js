import {
  carregar_estat,
  demanar_carta,
  iniciar_ronda,
  nova_ronda,
  plantar_jugador,
} from "./api.js";
import { renderitzar } from "./render.js";

const TEXT_RESULTAT = {
  victoria: "Has guanyat",
  derrota: "Has perdut",
  empat: "Empat",
};

const boto_repartir = document.getElementById("boto-repartir");
const boto_demanar = document.getElementById("boto-demanar");
const boto_plantar = document.getElementById("boto-plantar");
const boto_nova_ronda = document.getElementById("boto-nova-ronda");
const resum = document.getElementById("resum");
const resultat = document.getElementById("resultat");
const error = document.getElementById("error");

let estat_actual = null;
let ocupat = false;

function iniciar() {
  boto_repartir.addEventListener("click", () => executar_mutacio(iniciar_ronda));
  boto_demanar.addEventListener("click", () => executar_mutacio(demanar_carta));
  boto_plantar.addEventListener("click", () => executar_mutacio(plantar_jugador));
  boto_nova_ronda.addEventListener("click", () => executar_mutacio(nova_ronda));
  carregar_inicial();
}

async function carregar_inicial() {
  ocupat = true;
  estat_actual = null;
  mostrar_error("");
  resum.textContent = "Carregant l'estat...";
  actualitzar_controls();

  try {
    const dades = await carregar_estat();
    aplicar_estat(dades);
  } catch (err) {
    mostrar_error(missatge_error(err));
    resum.textContent = "No s'ha pogut carregar l'estat del servidor.";
  } finally {
    ocupat = false;
    actualitzar_controls();
  }
}

function aplicar_estat(dades) {
  estat_actual = dades;
  renderitzar(dades);
  actualitzar_resum(dades);
  actualitzar_resultat(dades);
  actualitzar_controls();
}

function actualitzar_resum(dades) {
  if (dades.estat === "PREPARADA") {
    resum.textContent = "Taula preparada. Encara no s'ha repartit cap carta.";
    return;
  }

  if (dades.estat === "TORN_JUGADOR") {
    const etiqueta_crupier =
      dades.crupier.ocultes > 0 ? "punts visibles" : "punts";
    resum.textContent =
      `El teu torn: ${dades.jugador.punts} punts. ` +
      `Crupier: ${dades.crupier.punts} ${etiqueta_crupier}.`;
    return;
  }

  if (dades.estat === "RESOLTA") {
    resum.textContent =
      `Ronda resolta: ${dades.jugador.punts} punts enfront de ` +
      `${dades.crupier.punts} del crupier.`;
    return;
  }

  resum.textContent = "";
}

function actualitzar_resultat(dades) {
  if (dades.resultat && TEXT_RESULTAT[dades.resultat.tipus]) {
    resultat.textContent = TEXT_RESULTAT[dades.resultat.tipus];
    return;
  }
  resultat.textContent = "";
}

function actualitzar_controls() {
  const estat = estat_actual ? estat_actual.estat : null;
  const jugador = estat_actual ? estat_actual.jugador : null;
  const punts_jugador = jugador ? jugador.punts : 0;

  boto_repartir.disabled = ocupat || estat !== "PREPARADA";
  boto_demanar.disabled =
    ocupat || estat !== "TORN_JUGADOR" || punts_jugador >= 21;
  boto_plantar.disabled = ocupat || estat !== "TORN_JUGADOR";
  boto_nova_ronda.disabled = ocupat || estat !== "RESOLTA";
}

async function executar_mutacio(operacio) {
  if (ocupat || !estat_actual) {
    return;
  }

  const revisio = estat_actual.revisio;
  ocupat = true;
  mostrar_error("");
  actualitzar_controls();

  try {
    const dades = await operacio(revisio);
    aplicar_estat(dades);
    mostrar_error("");
  } catch (err) {
    await gestionar_error_mutacio(err);
  } finally {
    ocupat = false;
    actualitzar_controls();
  }
}

async function gestionar_error_mutacio(err) {
  if (err && (err.tipus === "xarxa" || err.tipus === "resposta")) {
    await recuperar_estat(
      "S'ha perdut la resposta del servidor. Recuperant l'estat...",
      "S'ha recuperat l'estat del servidor.",
      "No s'ha pogut recuperar l'estat del servidor. Torna-ho a provar."
    );
    return;
  }

  if (err && err.estat === 409) {
    await recuperar_estat(
      "L'estat ha canviat. Actualitzant la taula...",
      "S'ha actualitzat la taula amb l'estat actual.",
      "L'estat ha canviat i no s'ha pogut actualitzar la taula."
    );
    return;
  }

  mostrar_error(missatge_error(err));
}

async function recuperar_estat(inici, exit, error_recuperacio) {
  mostrar_error(inici);

  try {
    const dades = await carregar_estat();
    aplicar_estat(dades);
    mostrar_error(exit);
  } catch (err) {
    mostrar_error(error_recuperacio);
  }
}

function mostrar_error(missatge) {
  if (error) {
    error.textContent = missatge;
  }
}

function missatge_error(err) {
  if (err && typeof err.message === "string" && err.message) {
    return err.message;
  }
  return "S'ha produït un error inesperat.";
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", iniciar);
} else {
  iniciar();
}
