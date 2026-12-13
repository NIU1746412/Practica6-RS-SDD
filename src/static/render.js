import { fitxes } from "./presentacio.js";

const AMPLADA_FALLBACK = 960;
const ALTURA_FALLBACK = 540;

const SIMBOLS_PAL = {
  cors: "\u2665",
  diamants: "\u2666",
  piques: "\u2660",
  trebols: "\u2663",
};

const PALS_VERMELLS = new Set(["cors", "diamants"]);

const TEXT_ESTAT = {
  PREPARADA: "Taula preparada",
  TORN_JUGADOR: "El teu torn",
  RESOLTA: "Ronda resolta",
};

const TEXT_RESULTAT = {
  victoria: "Has guanyat",
  derrota: "Has perdut",
  empat: "Empat",
};

const TEXT_MOTIU = {
  exces: "Per exc\u00e9s",
  comparacio: "Per comparaci\u00f3",
  natural: "Blackjack natural",
};

let ultimes_dades = null;
let frame_redimensionament = 0;
let observador_instalat = false;

export function renderitzar(dades) {
  ultimes_dades = dades;
  const canvas = document.getElementById("taula");
  const bots = dades?.bots || [];
  if (canvas) {
    canvas.classList.toggle("amb-bots", bots.length > 0);
    canvas.style.setProperty("--bots", bots.length);
  }
  dibuixar(dades);
  instal_lar_redimensionament();
}

function dibuixar(dades) {
  const canvas = document.getElementById("taula");
  if (!canvas) {
    return;
  }

  const context = preparar_lienzo(canvas);
  if (!context) {
    return;
  }

  const { ctx, amplada, altura } = context;
  if (dades?.bots?.length) {
    dibuixar_taula_bots(ctx, dades, amplada, altura);
    return;
  }
  const estat = dades && dades.estat ? dades.estat : "PREPARADA";
  const jugador = (dades && dades.jugador) || {};
  const crupier = (dades && dades.crupier) || {};
  const resultat = dades ? dades.resultat : null;
  const ocultes = crupier.ocultes || 0;
  const cartes_jugador = jugador.cartes || [];
  const cartes_crupier = crupier.cartes || [];
  const disposicio = calcular_disposicio(
    amplada,
    altura,
    cartes_jugador.length,
    cartes_crupier.length + ocultes
  );

  ctx.clearRect(0, 0, amplada, altura);
  dibuixar_fons(ctx, amplada, altura, disposicio.marge);
  dibuixar_capcalera(ctx, estat, amplada, disposicio);

  dibuixar_ma(ctx, {
    etiqueta: "Crupier",
    cartes: cartes_crupier,
    ocultes,
    punts: crupier.punts || 0,
    y_cartes: disposicio.y_crupier_cartes,
    punts_visibles: ocultes > 0,
    disposicio,
  });
  dibuixar_ma(ctx, {
    etiqueta: "Tu",
    cartes: cartes_jugador,
    ocultes: 0,
    punts: jugador.punts || 0,
    y_cartes: disposicio.y_jugador_cartes,
    punts_visibles: false,
    disposicio,
  });

  if (resultat && resultat.tipus) {
    dibuixar_resultat(ctx, resultat, amplada, altura, disposicio);
  } else {
    dibuixar_estat_central(ctx, estat, amplada, disposicio);
  }
}

function dibuixar_taula_bots(ctx, dades, amplada, altura) {
  const estret = amplada < 600;
  const marge = 14;
  ctx.clearRect(0, 0, amplada, altura);
  dibuixar_fons(ctx, amplada, altura, marge);
  dibuixar_capcalera(ctx, dades.estat, amplada, {
    marge, marge_superior: 12, alcada_capcalera: 34,
    amplada_disponible: amplada - marge * 2,
  });
  const files = estret ? dades.bots.length + 2 : 3;
  const alcada_fila = (altura - 100) / files;
  const crupier = { ...dades.crupier, nom: "Crupier" };
  const huma = { ...dades.jugador, nom: "Tu" };
  const grups = estret
    ? [[crupier], ...dades.bots.map(b => [b]), [huma]]
    : [[crupier], dades.bots, [huma]];
  grups.forEach((grup, fila) => {
    const ample = (amplada - marge * 2) / grup.length;
    grup.forEach((ma, columna) => {
      dibuixar_seient(ctx, ma, marge + columna * ample,
        56 + fila * alcada_fila, ample, alcada_fila);
    });
  });
  ctx.fillStyle = dades.resultat ? color_resultat(dades.resultat.tipus) : "#f6e7b8";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "700 16px system-ui, sans-serif";
  ctx.fillText(dades.resultat ? TEXT_RESULTAT[dades.resultat.tipus] : TEXT_ESTAT[dades.estat],
    amplada / 2, altura - 24, amplada - 28);
}

function dibuixar_seient(ctx, ma, x, y, amplada, altura) {
  ctx.save();
  ctx.translate(x, 0);
  ctx.fillStyle = "rgba(4, 26, 16, 0.22)";
  arrodonir_rect(ctx, 4, y + 3, amplada - 8, altura - 6, 12);
  ctx.fill();
  ctx.fillStyle = "#f6e7b8";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.font = "700 14px system-ui, sans-serif";
  const nom = `${ma.nom}${ma.personalitat ? ` · ${ma.personalitat}` : ""}`;
  ctx.fillText(`${nom} · ${ma.punts} punts${ma.ocultes ? " visibles" : ""}`,
    12, y + 19, amplada - 24);
  ctx.font = "500 12px system-ui, sans-serif";
  if (ma.personalitat) {
    const fixa = ma.personalitat === "PRUDENT" ? 10 : 50;
    ctx.fillText(`Fixa ${fixa} · Aposta ${fitxes(ma.aposta_meitats)} · Saldo ${fitxes(ma.saldo_meitats)}`,
      12, y + 39, amplada - 24);
  }
  const cartes = ma.cartes || [];
  const ocultes = ma.ocultes || 0;
  const total = cartes.length + ocultes;
  const ample_carta = Math.max(24, Math.min(72,
    (altura - 86) / 1.4, (amplada - 24) / Math.max(1, total) - 5));
  const alt_carta = ample_carta * 1.4;
  const posicions = calcular_posicions(total, amplada / 2, ample_carta, amplada - 24);
  cartes.forEach((c, i) => dibuixar_carta(ctx, posicions[i], y + 55, c, ample_carta, alt_carta));
  for (let i = 0; i < ocultes; i++) {
    dibuixar_revers(ctx, posicions[cartes.length + i], y + 55, ample_carta, alt_carta);
  }
  const estats = { ESPERANT: "Esperant ronda", RETIRAT: "Retirat", EN_JOC: "En joc",
    PLANTAT: "Plantat", PASSAT: "S'ha passat", RESOLT: "Ronda acabada" };
  const text = ma.resultat ? TEXT_RESULTAT[ma.resultat.tipus] : estats[ma.estat];
  if (text) {
    ctx.fillStyle = ma.resultat ? color_resultat(ma.resultat.tipus) : "#cfe3d6";
    ctx.textAlign = "center";
    ctx.font = "600 12px system-ui, sans-serif";
    ctx.fillText(text, amplada / 2, y + altura - 13, amplada - 24);
  }
  ctx.restore();
}

function preparar_lienzo(canvas) {
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    return null;
  }

  const rectangle = canvas.getBoundingClientRect
    ? canvas.getBoundingClientRect()
    : { width: AMPLADA_FALLBACK, height: ALTURA_FALLBACK };
  const amplada = Math.max(1, Math.round(rectangle.width) || AMPLADA_FALLBACK);
  const altura = Math.max(1, Math.round(rectangle.height) || ALTURA_FALLBACK);
  const densitat =
    typeof window !== "undefined" && window.devicePixelRatio
      ? window.devicePixelRatio
      : 1;

  const amplada_real = Math.round(amplada * densitat);
  const altura_real = Math.round(altura * densitat);

  if (canvas.width !== amplada_real || canvas.height !== altura_real) {
    canvas.width = amplada_real;
    canvas.height = altura_real;
  }

  ctx.setTransform(densitat, 0, 0, densitat, 0, 0);
  return { ctx, amplada, altura };
}

function calcular_disposicio(amplada, altura, total_jugador, total_crupier) {
  const marge = limitar(amplada * 0.045, 12, 44);
  const marge_superior = limitar(altura * 0.045, 10, 34);
  const alcada_capcalera = limitar(altura * 0.085, 28, 44);
  const separacio = limitar(altura * 0.025, 7, 18);
  const alcada_etiqueta = limitar(altura * 0.045, 16, 24);
  const espai_central = limitar(altura * 0.14, 38, 88);
  const amplada_disponible = amplada - marge * 2;
  const alcada_disponible =
    (altura -
      marge_superior * 2 -
      alcada_capcalera -
      separacio * 3 -
      alcada_etiqueta * 2 -
      espai_central) /
    2;
  const total_max = Math.max(total_jugador, total_crupier);

  const amplada_maxima = Math.min(
    amplada_disponible * 0.19,
    alcada_disponible / 1.4,
    100
  );
  let amplada_carta = Math.max(30, amplada_maxima);

  if (total_max > 0) {
    const separacio_carta = Math.min(10, amplada_disponible * 0.02);
    const per_carta =
      (amplada_disponible - separacio_carta * (total_max - 1)) / total_max;
    amplada_carta = Math.min(amplada_carta, per_carta);
  }

  amplada_carta = Math.max(24, amplada_carta);
  const alcada_carta = amplada_carta * 1.4;

  const y_crupier_etiqueta =
    marge_superior + alcada_capcalera + separacio + alcada_etiqueta / 2;
  const y_crupier_cartes =
    y_crupier_etiqueta + alcada_etiqueta / 2 + separacio;
  const y_jugador_cartes = altura - marge_superior - alcada_carta;
  const y_jugador_etiqueta =
    y_jugador_cartes - separacio - alcada_etiqueta / 2;

  return {
    amplada,
    altura,
    marge,
    marge_superior,
    alcada_capcalera,
    alcada_etiqueta,
    espai_central,
    amplada_disponible,
    amplada_carta,
    alcada_carta,
    y_crupier_etiqueta,
    y_crupier_cartes,
    y_jugador_etiqueta,
    y_jugador_cartes,
  };
}

function instal_lar_redimensionament() {
  if (observador_instalat || typeof window === "undefined") {
    return;
  }

  observador_instalat = true;

  const reprogramar = () => {
    if (ultimes_dades === null) {
      return;
    }
    if (frame_redimensionament && typeof cancelAnimationFrame === "function") {
      cancelAnimationFrame(frame_redimensionament);
    }
    const executar = () => {
      frame_redimensionament = 0;
      dibuixar(ultimes_dades);
    };
    if (typeof requestAnimationFrame === "function") {
      frame_redimensionament = requestAnimationFrame(executar);
    } else {
      executar();
    }
  };

  window.addEventListener("resize", reprogramar);

  if (typeof ResizeObserver !== "undefined") {
    const canvas = document.getElementById("taula");
    if (canvas) {
      const observador = new ResizeObserver(reprogramar);
      observador.observe(canvas);
    }
  }
}

if (typeof window !== "undefined") {
  window.renderitzar = renderitzar;
}

function dibuixar_fons(ctx, amplada, altura, marge) {
  const gradient = ctx.createRadialGradient(
    amplada / 2,
    altura * 0.42,
    altura * 0.12,
    amplada / 2,
    altura * 0.5,
    Math.max(amplada, altura) * 0.75
  );
  gradient.addColorStop(0, "#1d6f48");
  gradient.addColorStop(0.55, "#115536");
  gradient.addColorStop(1, "#07301f");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, amplada, altura);

  ctx.strokeStyle = "rgba(216, 178, 90, 0.55)";
  ctx.lineWidth = 3;
  arrodonir_rect(
    ctx,
    marge * 0.5,
    marge * 0.5,
    amplada - marge,
    altura - marge,
    26
  );
  ctx.stroke();

  ctx.strokeStyle = "rgba(255, 255, 255, 0.08)";
  ctx.lineWidth = 2;
  arrodonir_rect(
    ctx,
    marge * 0.75,
    marge * 0.75,
    amplada - marge * 1.5,
    altura - marge * 1.5,
    20
  );
  ctx.stroke();
}

function dibuixar_capcalera(ctx, estat, amplada, disposicio) {
  const mida_titol = limitar(amplada * 0.032, 18, 28);
  const mida_estat = limitar(amplada * 0.017, 12, 15);
  const alcada_insignia = limitar(disposicio.alcada_capcalera * 0.78, 26, 36);
  const y = disposicio.marge_superior + alcada_insignia / 2;

  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "#f6e7b8";
  ctx.font = `700 ${mida_titol}px system-ui, sans-serif`;
  ctx.fillText("BLACKJACK", disposicio.marge, y + 1);

  const text = TEXT_ESTAT[estat] || estat;
  ctx.font = `600 ${mida_estat}px system-ui, sans-serif`;
  const amplada_text = ctx.measureText(text).width;
  const amplada_insignia = Math.min(
    amplada_text + 30,
    disposicio.amplada_disponible * 0.55
  );
  const x = amplada - disposicio.marge - amplada_insignia;

  ctx.fillStyle = color_estat(estat);
  arrodonir_rect(
    ctx,
    x,
    y - alcada_insignia / 2,
    amplada_insignia,
    alcada_insignia,
    alcada_insignia / 2
  );
  ctx.fill();

  ctx.fillStyle = "#0b2417";
  ctx.textAlign = "center";
  ctx.fillText(text, x + amplada_insignia / 2, y + 1);
}

function dibuixar_ma(ctx, opcions) {
  const {
    etiqueta,
    cartes,
    ocultes,
    punts,
    y_cartes,
    punts_visibles,
    disposicio,
  } = opcions;
  const y_etiqueta =
    y_cartes < disposicio.altura / 2
      ? disposicio.y_crupier_etiqueta
      : disposicio.y_jugador_etiqueta;
  const centre_y = y_cartes + disposicio.alcada_carta / 2;
  const mida_etiqueta = limitar(disposicio.amplada * 0.022, 15, 20);
  const x_etiqueta = disposicio.marge + 4;

  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "#f6e7b8";
  ctx.font = `700 ${mida_etiqueta}px system-ui, sans-serif`;
  ctx.fillText(etiqueta, x_etiqueta, y_etiqueta);

  const amplada_etiqueta = ctx.measureText(etiqueta).width;
  const text_punts = punts_visibles ? `${punts} punts visibles` : `${punts} punts`;
  dibuixar_insignia_punts(
    ctx,
    text_punts,
    x_etiqueta + amplada_etiqueta + 12,
    y_etiqueta,
    disposicio
  );

  const total = cartes.length + ocultes;
  if (total === 0) {
    const mida_buida = limitar(disposicio.amplada * 0.017, 13, 15);
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
    ctx.font = `500 ${mida_buida}px system-ui, sans-serif`;
    ctx.fillText("Sense cartes", x_etiqueta, centre_y);
    return;
  }

  const posicions = calcular_posicions(
    total,
    disposicio.amplada / 2,
    disposicio.amplada_carta,
    disposicio.amplada_disponible
  );

  for (let i = 0; i < cartes.length; i += 1) {
    dibuixar_carta(
      ctx,
      posicions[i],
      y_cartes,
      cartes[i],
      disposicio.amplada_carta,
      disposicio.alcada_carta
    );
  }
  for (let i = 0; i < ocultes; i += 1) {
    dibuixar_revers(
      ctx,
      posicions[cartes.length + i],
      y_cartes,
      disposicio.amplada_carta,
      disposicio.alcada_carta
    );
  }
}

function dibuixar_insignia_punts(ctx, text, x, y, disposicio) {
  const mida = limitar(disposicio.amplada * 0.016, 12, 14);
  ctx.font = `600 ${mida}px system-ui, sans-serif`;
  const amplada = ctx.measureText(text).width + 22;
  const altura = limitar(disposicio.alcada_etiqueta, 22, 28);
  const y_insignia = y - altura / 2;

  ctx.fillStyle = "rgba(4, 26, 16, 0.55)";
  arrodonir_rect(ctx, x, y_insignia, amplada, altura, altura / 2);
  ctx.fill();

  ctx.strokeStyle = "rgba(246, 231, 184, 0.35)";
  ctx.lineWidth = 1;
  arrodonir_rect(ctx, x, y_insignia, amplada, altura, altura / 2);
  ctx.stroke();

  ctx.fillStyle = "#f6e7b8";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, x + amplada / 2, y + 1);
}

function calcular_posicions(total, centre_x, amplada_carta, amplada_disponible) {
  const posicions = [];
  if (total <= 0) {
    return posicions;
  }

  let separacio = 16;
  if (total > 1) {
    const separacio_disponible =
      (amplada_disponible - amplada_carta * total) / (total - 1);
    separacio = Math.max(0, Math.min(separacio, separacio_disponible));
  }

  const amplada_total =
    amplada_carta * total + separacio * (total - 1);
  const inici = centre_x - amplada_total / 2;
  for (let i = 0; i < total; i += 1) {
    posicions.push(inici + i * (amplada_carta + separacio));
  }
  return posicions;
}

function dibuixar_carta(ctx, x, y, carta, amplada, altura) {
  const valor = carta && carta.valor ? carta.valor : "?";
  const pal = carta && carta.pal ? carta.pal : "";
  const simbol = SIMBOLS_PAL[pal] || "";
  const color = PALS_VERMELLS.has(pal) ? "#b3261e" : "#1c2430";
  const radi = Math.max(6, amplada * 0.11);

  ctx.save();
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 6;
  ctx.fillStyle = "#fffdf7";
  arrodonir_rect(ctx, x, y, amplada, altura, radi);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = "rgba(24, 40, 30, 0.25)";
  ctx.lineWidth = 1.5;
  arrodonir_rect(ctx, x + 1, y + 1, amplada - 2, altura - 2, radi);
  ctx.stroke();

  ctx.fillStyle = color;
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.font = `700 ${limitar(amplada * 0.3, 16, 28)}px Georgia, serif`;
  ctx.fillText(valor, x + amplada * 0.11, y + altura * 0.06);

  ctx.font = `700 ${limitar(amplada * 0.25, 13, 22)}px Georgia, serif`;
  ctx.fillText(simbol, x + amplada * 0.12, y + altura * 0.27);

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = `700 ${limitar(amplada * 0.5, 22, 46)}px Georgia, serif`;
  ctx.fillText(simbol, x + amplada / 2, y + altura * 0.52 + altura * 0.08);
}

function dibuixar_revers(ctx, x, y, amplada, altura) {
  const radi = Math.max(6, amplada * 0.11);

  ctx.save();
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 6;
  ctx.fillStyle = "#173a63";
  arrodonir_rect(ctx, x, y, amplada, altura, radi);
  ctx.fill();
  ctx.restore();

  ctx.save();
  arrodonir_rect(ctx, x + 5, y + 5, amplada - 10, altura - 10, Math.max(3, radi - 4));
  ctx.clip();

  ctx.strokeStyle = "rgba(124, 176, 235, 0.55)";
  ctx.lineWidth = 2;
  const pas = Math.max(10, amplada * 0.15);
  for (
    let desplacament = -altura;
    desplacament < amplada + altura;
    desplacament += pas
  ) {
    ctx.beginPath();
    ctx.moveTo(x + desplacament, y);
    ctx.lineTo(x + desplacament - altura, y + altura);
    ctx.stroke();
  }
  ctx.restore();

  ctx.strokeStyle = "rgba(214, 232, 255, 0.75)";
  ctx.lineWidth = 2;
  arrodonir_rect(ctx, x + 5, y + 5, amplada - 10, altura - 10, Math.max(3, radi - 4));
  ctx.stroke();

  ctx.fillStyle = "rgba(214, 232, 255, 0.9)";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = `700 ${limitar(amplada * 0.3, 16, 28)}px Georgia, serif`;
  ctx.fillText(SIMBOLS_PAL.piques, x + amplada / 2, y + altura / 2);
}

function dibuixar_estat_central(ctx, estat, amplada, disposicio) {
  const text = TEXT_ESTAT[estat] || "";
  if (!text) {
    return;
  }

  const y =
    (disposicio.y_crupier_cartes +
      disposicio.alcada_carta +
      disposicio.y_jugador_etiqueta) /
    2;

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "rgba(246, 231, 184, 0.72)";
  ctx.font = `600 ${limitar(amplada * 0.02, 14, 17)}px system-ui, sans-serif`;
  ctx.fillText(text, amplada / 2, y);
}

function dibuixar_resultat(ctx, resultat, amplada, altura, disposicio) {
  const text = TEXT_RESULTAT[resultat.tipus] || "";
  if (!text) {
    return;
  }

  const color = color_resultat(resultat.tipus);
  const amplada_caixa = limitar(amplada * 0.7, 210, 360);
  const alcada_caixa =
    limitar(altura * 0.16, 70, 96) + (resultat.motiu ? 8 : 0);
  const centre_y =
    (disposicio.y_crupier_cartes +
      disposicio.alcada_carta +
      disposicio.y_jugador_etiqueta) /
    2;
  const x = amplada / 2 - amplada_caixa / 2;
  const y = centre_y - alcada_caixa / 2;

  ctx.save();
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 18;
  ctx.shadowOffsetY = 8;
  ctx.fillStyle = "rgba(6, 24, 15, 0.82)";
  arrodonir_rect(ctx, x, y, amplada_caixa, alcada_caixa, 18);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  arrodonir_rect(ctx, x, y, amplada_caixa, alcada_caixa, 18);
  ctx.stroke();

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillStyle = color;
  ctx.font = `800 ${limitar(amplada * 0.035, 20, 30)}px system-ui, sans-serif`;
  ctx.fillText(
    text,
    amplada / 2,
    y + (resultat.motiu ? alcada_caixa * 0.38 : alcada_caixa / 2)
  );

  if (resultat.motiu) {
    const motiu = TEXT_MOTIU[resultat.motiu] || "";
    ctx.fillStyle = "rgba(246, 231, 184, 0.8)";
    ctx.font = `600 ${limitar(amplada * 0.017, 12, 15)}px system-ui, sans-serif`;
    ctx.fillText(motiu, amplada / 2, y + alcada_caixa * 0.72);
  }
}

function color_estat(estat) {
  if (estat === "TORN_JUGADOR") {
    return "#f2c14e";
  }
  if (estat === "RESOLTA") {
    return "#b9d9ff";
  }
  return "#cfe3d6";
}

function color_resultat(tipus) {
  if (tipus === "victoria") {
    return "#7ee2a8";
  }
  if (tipus === "derrota") {
    return "#ff8a80";
  }
  return "#f2c14e";
}

function limitar(valor, minim, maxim) {
  return Math.max(minim, Math.min(maxim, valor));
}

function arrodonir_rect(ctx, x, y, amplada, altura, radi) {
  const r = Math.min(radi, amplada / 2, altura / 2);
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + amplada, y, x + amplada, y + altura, r);
  ctx.arcTo(x + amplada, y + altura, x, y + altura, r);
  ctx.arcTo(x, y + altura, x, y, r);
  ctx.arcTo(x, y, x + amplada, y, r);
  ctx.closePath();
}
