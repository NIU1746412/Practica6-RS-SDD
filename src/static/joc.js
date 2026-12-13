import {
  carregar_estat,
  demanar_carta,
  iniciar_ronda,
  nova_ronda,
  plantar_jugador,
  reiniciar_sessio,
  configurar_taula,
} from "./api.js";
import { renderitzar } from "./render.js";
import { fitxes } from "./presentacio.js";

const TEXT_RESULTAT = {
  victoria: "Has guanyat",
  derrota: "Has perdut",
  empat: "Empat",
};

const TEXT_MOTIU = {
  exces: "per exc\u00e9s",
  comparacio: "per comparaci\u00f3",
  natural: "blackjack natural",
};

const NOM_PAL = {
  cors: "cors",
  diamants: "diamants",
  piques: "piques",
  trebols: "tr\u00e8bols",
};

const boto_repartir = document.getElementById("boto-repartir");
const boto_demanar = document.getElementById("boto-demanar");
const boto_plantar = document.getElementById("boto-plantar");
const boto_nova_ronda = document.getElementById("boto-nova-ronda");
const boto_regles = document.getElementById("boto-regles");
const dialeg_regles = document.getElementById("dialeg-regles");
const boto_tancar_regles = document.getElementById("boto-tancar-regles");
const resum = document.getElementById("resum");
const resultat = document.getElementById("resultat");
const error = document.getElementById("error");
const aposta = document.getElementById("aposta");
const controls_aposta = document.getElementById("controls-aposta");
const boto_reiniciar = document.getElementById("boto-reiniciar");
const dialeg_reiniciar = document.getElementById("dialeg-reiniciar");
const nombre_bots = document.getElementById("nombre-bots");

let estat_actual = null;
let ocupat = false;

function iniciar() {
  nombre_bots.addEventListener("change", () => {
    const nombre = Number(nombre_bots.value);
    executar_mutacio((revisio) => configurar_taula(revisio, nombre));
  });
  document.addEventListener("keydown", gestionar_dreceres);
  boto_repartir.addEventListener("click", () =>
    executar_mutacio((revisio) => iniciar_ronda(revisio, llegir_aposta())));
  aposta.addEventListener("input", actualitzar_controls);
  document.getElementById("esborrar-aposta").addEventListener("click", () => {
    aposta.value = "0";
    actualitzar_controls();
  });
  document.querySelectorAll("[data-fitxa]").forEach((boto) => {
    boto.addEventListener("click", () => {
      const proposta = (llegir_aposta() || 0) + Number(boto.dataset.fitxa);
      if (proposta * 2 > estat_actual.saldo_meitats) {
        mostrar_error("Aposta superior al saldo disponible");
        return;
      }
      aposta.value = proposta;
      mostrar_error("");
      actualitzar_controls();
    });
  });
  boto_demanar.addEventListener("click", () => executar_mutacio(demanar_carta));
  boto_plantar.addEventListener("click", () => executar_mutacio(plantar_jugador));
  boto_nova_ronda.addEventListener("click", () => executar_mutacio(nova_ronda));
  boto_regles.addEventListener("click", obrir_regles);
  boto_tancar_regles.addEventListener("click", tancar_regles);
  dialeg_regles.addEventListener("cancel", (event) => {
    event.preventDefault();
    tancar_regles();
  });
  dialeg_regles.addEventListener("close", sincronitzar_regles_tancades);
  dialeg_regles.addEventListener("keydown", gestionar_tecles_dialeg);
  dialeg_reiniciar.addEventListener("keydown", gestionar_tecles_dialeg);
  boto_reiniciar.addEventListener("click", () => dialeg_reiniciar.showModal());
  document.getElementById("cancel-lar-reinici").addEventListener("click", () => dialeg_reiniciar.close());
  dialeg_reiniciar.addEventListener("close", () => boto_reiniciar.focus());
  document.getElementById("confirmar-reinici").addEventListener("click", async () => {
    dialeg_reiniciar.close();
    await executar_mutacio(async (revisio) => {
      const dades = await reiniciar_sessio(revisio);
      aposta.value = "10";
      return dades;
    });
    boto_reiniciar.focus();
  });
  carregar_inicial();
}

function gestionar_dreceres(event) {
  if (event.repeat || event.ctrlKey || event.altKey || event.metaKey || ocupat ||
      estat_actual?.estat !== "TORN_JUGADOR" || document.querySelector("dialog[open]")) {
    return;
  }
  if (event.target instanceof Element &&
      event.target.closest("input, textarea, select, [contenteditable]:not([contenteditable='false'])")) {
    return;
  }
  const boto = { d: boto_demanar, p: boto_plantar }[event.key.toLowerCase()];
  if (boto && !boto.disabled) {
    event.preventDefault();
    boto.click();
  }
}

function obrir_regles() {
  if (!dialeg_regles || dialeg_regles.open) {
    return;
  }

  boto_regles.setAttribute("aria-expanded", "true");

  if (typeof dialeg_regles.showModal === "function") {
    dialeg_regles.showModal();
  } else {
    dialeg_regles.setAttribute("open", "");
  }

  boto_tancar_regles.focus();
}

function tancar_regles() {
  if (!dialeg_regles || !dialeg_regles.open) {
    return;
  }

  if (typeof dialeg_regles.close === "function") {
    dialeg_regles.close();
  } else {
    dialeg_regles.removeAttribute("open");
    sincronitzar_regles_tancades();
  }
}

const SELECTOR_FOCUSABLES =
  'a[href], area[href], button:not([disabled]), ' +
  'input:not([disabled]), select:not([disabled]), textarea:not([disabled]), ' +
  'iframe, object, embed, [contenteditable="true"], ' +
  '[tabindex]:not([tabindex="-1"])';

function obtenir_controls_focusables(contenidor) {
  return Array.from(contenidor.querySelectorAll(SELECTOR_FOCUSABLES)).filter(
    (element) => {
      if (element.hidden || element.getAttribute("aria-hidden") === "true") {
        return false;
      }
      return element.getClientRects().length > 0;
    }
  );
}

function gestionar_tecles_dialeg(event) {
  const dialeg = event.currentTarget;
  if (event.key !== "Tab" || !dialeg.open) {
    return;
  }

  const controls = obtenir_controls_focusables(dialeg);
  event.preventDefault();

  if (controls.length === 0) {
    return;
  }

  if (controls.length === 1) {
    controls[0].focus();
    return;
  }

  const index = controls.indexOf(document.activeElement);

  if (event.shiftKey) {
    const anterior =
      index <= 0 ? controls[controls.length - 1] : controls[index - 1];
    anterior.focus();
    return;
  }

  const seguent =
    index === -1 || index === controls.length - 1
      ? controls[0]
      : controls[index + 1];
  seguent.focus();
}

function sincronitzar_regles_tancades() {
  boto_regles.setAttribute("aria-expanded", "false");
  boto_regles.focus();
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
  if (dades.estat === "PREPARADA" && estat_actual?.estat !== "PREPARADA") {
    aposta.value = "10";
  }
  estat_actual = dades;
  renderitzar(dades);
  actualitzar_resum(dades);
  actualitzar_bots(dades);
  actualitzar_resultat(dades);
  actualitzar_saldo(dades);
  actualitzar_panells(dades);
  actualitzar_controls();
}

function actualitzar_resum(dades) {
  if (dades.estat === "PREPARADA") {
    resum.textContent = "Taula preparada. Encara no s'ha repartit cap carta.";
    return;
  }

  const jugador = dades.jugador || { cartes: [], punts: 0 };
  const crupier = dades.crupier || { cartes: [], punts: 0, ocultes: 0 };

  if (dades.estat === "TORN_JUGADOR") {
    const ma_jugador = descriure_ma(jugador.cartes);
    resum.textContent =
      `El teu torn: ${jugador.punts} punts amb ${ma_jugador}. ` +
      `Crupier: ${crupier.punts} punts visibles amb ` +
      `${descriure_crupier(crupier)}.`;
    return;
  }

  if (dades.estat === "RESOLTA") {
    resum.textContent =
      `Ronda resolta: ${jugador.punts} punts amb ${descriure_ma(jugador.cartes)} ` +
      `enfront de ${crupier.punts} punts del crupier amb ` +
      `${descriure_crupier(crupier)}.`;
    return;
  }

  resum.textContent = "";
}

function descriure_carta(carta) {
  if (!carta || !carta.valor) {
    return "";
  }

  const pal = NOM_PAL[carta.pal] || carta.pal || "";
  return pal ? `${carta.valor} de ${pal}` : `${carta.valor}`;
}

function descriure_ma(cartes) {
  const descrites = (cartes || []).map(descriure_carta).filter(Boolean);
  return descrites.length > 0 ? descrites.join(", ") : "cap carta";
}

function descriure_crupier(crupier) {
  const visibles = descriure_ma(crupier.cartes);
  const ocultes = crupier.ocultes || 0;
  if (ocultes <= 0) {
    return visibles;
  }
  const etiqueta = ocultes === 1 ? "carta oculta" : "cartes ocultes";
  return `${visibles} i ${ocultes} ${etiqueta}`;
}

function actualitzar_resultat(dades) {
  if (dades.resultat && TEXT_RESULTAT[dades.resultat.tipus]) {
    const motiu =
      dades.resultat.motiu && TEXT_MOTIU[dades.resultat.motiu]
        ? ` (${TEXT_MOTIU[dades.resultat.motiu]})`
        : "";
    const net = dades.saldo_meitats -
      (dades.historial?.[0]?.saldo_final_meitats ?? dades.saldo_meitats);
    const benefici = dades.historial?.[0]?.benefici_net_meitats ?? net;
    resultat.textContent = `${TEXT_RESULTAT[dades.resultat.tipus]}${motiu}. ` +
      `Benefici net: ${benefici > 0 ? "+" : ""}${fitxes(benefici)} fitxes.`;
    return;
  }
  resultat.textContent = "";
}

function actualitzar_controls() {
  const estat = estat_actual ? estat_actual.estat : null;
  const jugador = estat_actual ? estat_actual.jugador : null;
  const punts_jugador = jugador ? jugador.punts : 0;

  const proposta = llegir_aposta();
  const saldo = estat_actual?.saldo_meitats ?? 0;
  nombre_bots.disabled = ocupat || estat !== "PREPARADA";
  nombre_bots.value = String(estat_actual?.bots?.length ?? 0);
  boto_reiniciar.disabled = ocupat || !estat || estat === "TORN_JUGADOR";
  boto_repartir.disabled = ocupat || estat !== "PREPARADA" ||
    !Number.isSafeInteger(proposta) || proposta < 10 || proposta * 2 > saldo;
  controls_aposta.disabled = ocupat || estat !== "PREPARADA" || saldo < 20;
  document.getElementById("saldo-previst").textContent =
    saldo < 20
      ? "Saldo insuficient. Reinicia la sessio per continuar."
      : `Saldo previst després d'apostar: ${Number.isSafeInteger(proposta) &&
          proposta >= 0 && proposta * 2 <= saldo ? fitxes(saldo - proposta * 2) : "—"} fitxes.`;
  boto_demanar.disabled =
    ocupat || estat !== "TORN_JUGADOR" || punts_jugador >= 21;
  boto_plantar.disabled = ocupat || estat !== "TORN_JUGADOR";
  boto_nova_ronda.disabled = ocupat || estat !== "RESOLTA";
}

function llegir_aposta() {
  return aposta.value.trim() ? Number(aposta.value) : NaN;
}

function actualitzar_saldo(dades) {
  document.getElementById("saldo-actual").textContent = `${fitxes(dades.saldo_meitats)} fitxes`;
  document.getElementById("balanc-sessio").textContent = `${fitxes(dades.saldo_meitats - 2000)} fitxes`;
  document.getElementById("aposta-activa").textContent = `${fitxes(dades.aposta_meitats)} fitxes`;
  aposta.max = Math.floor(dades.saldo_meitats / 2);
  document.getElementById("estat-baralla").textContent = dades.cartes_restants == null
    ? "Baralla: pendent de repartir" : `Baralla: ${dades.cartes_restants}/52`;
}

function actualitzar_panells(dades) {
  const stats = dades.estadistiques;
  for (const nom of ["jugades", "victories", "derrotes", "empats", "naturals"]) {
    document.getElementById(`stat-${nom}`).textContent = stats[nom];
  }
  document.getElementById("stat-percentatge").textContent =
    `${stats.percentatge_victories.toFixed(1).replace(".", ",")}%`;
  document.getElementById("stat-ratxa").textContent = stats.ratxa.longitud
    ? `${stats.ratxa.longitud} ${stats.ratxa.tipus}` : "0";
  document.getElementById("historial-buit").hidden = dades.historial.length > 0;
  document.getElementById("historial").replaceChildren(...dades.historial.map((ronda) => {
    const fila = document.createElement("li");
    const nom = TEXT_RESULTAT[ronda.resultat.tipus];
    const net = ronda.benefici_net_meitats;
    fila.textContent = `#${ronda.numero} · ${nom}${ronda.natural ? " · Natural" : ""} · ` +
      `${ronda.punts_jugador} / ${ronda.punts_crupier} punts · ` +
      `Aposta ${fitxes(ronda.aposta_meitats)} · Net ${net > 0 ? "+" : ""}${fitxes(net)} · ` +
      `Saldo ${fitxes(ronda.saldo_final_meitats)}`;
    return fila;
  }));
}

function actualitzar_bots(dades) {
  const bots = dades.bots || [];
  document.getElementById("regles-bots").hidden = bots.length === 0;
  document.getElementById("regla-naturals").textContent = bots.length
    ? "El natural del crupier resol en repartir. Si tu tens natural, els bots juguen automàticament; un natural de bot no atura el teu torn."
    : "Amb algun natural la ronda es resol en repartir.";
  const estats = { ESPERANT: "esperant ronda", RETIRAT: "retirat", EN_JOC: "en joc",
    PLANTAT: "plantat", PASSAT: "s'ha passat", RESOLT: "ronda acabada" };
  bots.forEach((bot) => {
    const resultat = bot.resultat ? TEXT_RESULTAT[bot.resultat.tipus] : estats[bot.estat];
    const c = bot.comptadors;
    resum.textContent += ` ${bot.nom}, ${bot.personalitat}: ${bot.punts} punts amb ` +
      `${descriure_ma(bot.cartes)}; aposta ${fitxes(bot.aposta_meitats)}, saldo ` +
      `${fitxes(bot.saldo_meitats)}; ${resultat}. Jugades ${c.jugades}, ` +
      `victòries ${c.victories}, derrotes ${c.derrotes}, empats ${c.empats}.`;
  });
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
