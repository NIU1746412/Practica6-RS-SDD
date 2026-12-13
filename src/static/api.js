const CAPCALERES_JSON = {
  Accept: "application/json",
  "Content-Type": "application/json",
};

export class ErrorApi extends Error {
  constructor(missatge, opcions = {}) {
    super(missatge);
    this.name = "ErrorApi";
    this.tipus = opcions.tipus || "desconegut";
    this.estat = typeof opcions.estat === "number" ? opcions.estat : null;
  }
}

async function demanar(url, opcions = {}) {
  try {
    return await fetch(url, {
      credentials: "same-origin",
      ...opcions,
      headers: {
        Accept: "application/json",
        ...(opcions.headers || {}),
      },
    });
  } catch (error) {
    throw new ErrorApi("No s'ha pogut contactar amb el servidor", {
      tipus: "xarxa",
    });
  }
}

async function llegir_resposta(resposta) {
  let dades;
  try {
    dades = await resposta.json();
  } catch (error) {
    throw new ErrorApi("La resposta del servidor no és vàlida", {
      tipus: "resposta",
      estat: resposta.status,
    });
  }

  if (!resposta.ok) {
    const missatge =
      dades && typeof dades.error === "string"
        ? dades.error
        : `Error HTTP ${resposta.status}`;
    throw new ErrorApi(missatge, {
      tipus: "http",
      estat: resposta.status,
    });
  }

  if (!dades || typeof dades !== "object" || Array.isArray(dades)) {
    throw new ErrorApi("La resposta del servidor no és vàlida", {
      tipus: "resposta",
      estat: resposta.status,
    });
  }

  return dades;
}

export async function carregar_estat() {
  const resposta = await demanar("/api/estat", {
    method: "GET",
    cache: "no-store",
  });
  return llegir_resposta(resposta);
}

async function enviar_accio(ruta, revisio, extres = {}) {
  const resposta = await demanar(ruta, {
    method: "POST",
    headers: CAPCALERES_JSON,
    body: JSON.stringify({ revisio, ...extres }),
  });
  return llegir_resposta(resposta);
}

export function iniciar_ronda(revisio, aposta) {
  return enviar_accio("/api/ronda", revisio, { aposta });
}

export function demanar_carta(revisio) {
  return enviar_accio("/api/demanar", revisio);
}

export function plantar_jugador(revisio) {
  return enviar_accio("/api/plantar", revisio);
}

export function nova_ronda(revisio) {
  return enviar_accio("/api/nova-ronda", revisio);
}

export function reiniciar_sessio(revisio) {
  return enviar_accio("/api/reiniciar", revisio);
}

export function configurar_taula(revisio, bots) {
  return enviar_accio("/api/taula", revisio, { bots });
}
