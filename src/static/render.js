const AMPLADA = 960;
const ALTURA = 540;
const AMPLADA_CARTA = 92;
const ALTURA_CARTA = 128;
const RADI_CARTA = 10;
const Y_CRUPIER = 96;
const Y_JUGADOR = 376;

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
};

export function renderitzar(dades) {
  const canvas = document.getElementById("taula");
  if (!canvas) {
    return;
  }

  const ctx = canvas.getContext("2d");
  if (!ctx) {
    return;
  }

  const estat = dades && dades.estat ? dades.estat : "PREPARADA";
  const jugador = (dades && dades.jugador) || {};
  const crupier = (dades && dades.crupier) || {};
  const resultat = dades ? dades.resultat : null;
  const ocultes = crupier.ocultes || 0;

  ctx.clearRect(0, 0, AMPLADA, ALTURA);
  dibuixar_fons(ctx);
  dibuixar_capcalera(ctx, estat);
  dibuixar_ma(ctx, {
    etiqueta: "Crupier",
    cartes: crupier.cartes || [],
    ocultes,
    punts: crupier.punts || 0,
    y_cartes: Y_CRUPIER,
    punts_visibles: ocultes > 0,
  });
  dibuixar_ma(ctx, {
    etiqueta: "Tu",
    cartes: jugador.cartes || [],
    ocultes: 0,
    punts: jugador.punts || 0,
    y_cartes: Y_JUGADOR,
    punts_visibles: false,
  });

  if (resultat && resultat.tipus) {
    dibuixar_resultat(ctx, resultat);
  } else {
    dibuixar_estat_central(ctx, estat);
  }
}

if (typeof window !== "undefined") {
  window.renderitzar = renderitzar;
}

function dibuixar_fons(ctx) {
  const gradient = ctx.createRadialGradient(480, 230, 60, 480, 270, 620);
  gradient.addColorStop(0, "#1d6f48");
  gradient.addColorStop(0.55, "#115536");
  gradient.addColorStop(1, "#07301f");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, AMPLADA, ALTURA);

  ctx.strokeStyle = "rgba(216, 178, 90, 0.55)";
  ctx.lineWidth = 3;
  arrodonir_rect(ctx, 18, 18, AMPLADA - 36, ALTURA - 36, 26);
  ctx.stroke();

  ctx.strokeStyle = "rgba(255, 255, 255, 0.08)";
  ctx.lineWidth = 2;
  arrodonir_rect(ctx, 30, 30, AMPLADA - 60, ALTURA - 60, 20);
  ctx.stroke();
}

function dibuixar_capcalera(ctx, estat) {
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "#f6e7b8";
  ctx.font = "700 28px system-ui, sans-serif";
  ctx.fillText("BLACKJACK", 48, 40);

  const text = TEXT_ESTAT[estat] || estat;
  ctx.font = "600 15px system-ui, sans-serif";
  const amplada = ctx.measureText(text).width + 34;
  const x = AMPLADA - 48 - amplada;
  const y = 22;
  const altura = 34;

  ctx.fillStyle = color_estat(estat);
  arrodonir_rect(ctx, x, y, amplada, altura, 17);
  ctx.fill();

  ctx.fillStyle = "#0b2417";
  ctx.textAlign = "center";
  ctx.fillText(text, x + amplada / 2, y + altura / 2 + 1);
}

function dibuixar_ma(ctx, opcions) {
  const { etiqueta, cartes, ocultes, punts, y_cartes, punts_visibles } = opcions;
  const y_etiqueta = y_cartes - 24;
  const centre_y = y_cartes + ALTURA_CARTA / 2;

  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "#f6e7b8";
  ctx.font = "700 20px system-ui, sans-serif";
  ctx.fillText(etiqueta, 76, y_etiqueta);

  const amplada_etiqueta = ctx.measureText(etiqueta).width;
  const text_punts = punts_visibles ? `${punts} punts visibles` : `${punts} punts`;
  dibuixar_insignia_punts(ctx, text_punts, 76 + amplada_etiqueta + 16, y_etiqueta);

  const total = cartes.length + ocultes;
  if (total === 0) {
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
    ctx.font = "500 15px system-ui, sans-serif";
    ctx.fillText("Sense cartes", 76, centre_y);
    return;
  }

  const posicions = calcular_posicions(total, AMPLADA / 2, 720);
  for (let i = 0; i < cartes.length; i += 1) {
    dibuixar_carta(ctx, posicions[i], y_cartes, cartes[i]);
  }
  for (let i = 0; i < ocultes; i += 1) {
    dibuixar_revers(ctx, posicions[cartes.length + i], y_cartes);
  }
}

function dibuixar_insignia_punts(ctx, text, x, y) {
  ctx.font = "600 14px system-ui, sans-serif";
  const amplada = ctx.measureText(text).width + 24;
  const altura = 26;
  const y_insignia = y - altura / 2;

  ctx.fillStyle = "rgba(4, 26, 16, 0.55)";
  arrodonir_rect(ctx, x, y_insignia, amplada, altura, 13);
  ctx.fill();

  ctx.strokeStyle = "rgba(246, 231, 184, 0.35)";
  ctx.lineWidth = 1;
  arrodonir_rect(ctx, x, y_insignia, amplada, altura, 13);
  ctx.stroke();

  ctx.fillStyle = "#f6e7b8";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, x + amplada / 2, y + 1);
}

function calcular_posicions(total, centre_x, amplada_disponible) {
  const posicions = [];
  if (total <= 0) {
    return posicions;
  }

  const separacio_max = 24;
  let pas = AMPLADA_CARTA + separacio_max;
  if (total > 1) {
    pas = Math.min(pas, (amplada_disponible - AMPLADA_CARTA) / (total - 1));
  }

  const amplada_total = AMPLADA_CARTA + (total - 1) * pas;
  const inici = centre_x - amplada_total / 2;
  for (let i = 0; i < total; i += 1) {
    posicions.push(inici + i * pas);
  }
  return posicions;
}

function dibuixar_carta(ctx, x, y, carta) {
  const valor = carta && carta.valor ? carta.valor : "?";
  const pal = carta && carta.pal ? carta.pal : "";
  const simbol = SIMBOLS_PAL[pal] || "";
  const color = PALS_VERMELLS.has(pal) ? "#b3261e" : "#1c2430";

  ctx.save();
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 6;
  ctx.fillStyle = "#fffdf7";
  arrodonir_rect(ctx, x, y, AMPLADA_CARTA, ALTURA_CARTA, RADI_CARTA);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = "rgba(24, 40, 30, 0.25)";
  ctx.lineWidth = 1.5;
  arrodonir_rect(ctx, x + 1, y + 1, AMPLADA_CARTA - 2, ALTURA_CARTA - 2, RADI_CARTA);
  ctx.stroke();

  ctx.fillStyle = color;
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.font = "700 26px Georgia, serif";
  ctx.fillText(valor, x + 10, y + 8);

  ctx.font = "700 22px Georgia, serif";
  ctx.fillText(simbol, x + 11, y + 38);

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "700 44px Georgia, serif";
  ctx.fillText(simbol, x + AMPLADA_CARTA / 2, y + ALTURA_CARTA / 2 + 10);
}

function dibuixar_revers(ctx, x, y) {
  ctx.save();
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 6;
  ctx.fillStyle = "#173a63";
  arrodonir_rect(ctx, x, y, AMPLADA_CARTA, ALTURA_CARTA, RADI_CARTA);
  ctx.fill();
  ctx.restore();

  ctx.save();
  arrodonir_rect(ctx, x + 5, y + 5, AMPLADA_CARTA - 10, ALTURA_CARTA - 10, RADI_CARTA - 4);
  ctx.clip();

  ctx.strokeStyle = "rgba(124, 176, 235, 0.55)";
  ctx.lineWidth = 2;
  for (let desplacament = -ALTURA_CARTA; desplacament < AMPLADA_CARTA + ALTURA_CARTA; desplacament += 14) {
    ctx.beginPath();
    ctx.moveTo(x + desplacament, y);
    ctx.lineTo(x + desplacament - ALTURA_CARTA, y + ALTURA_CARTA);
    ctx.stroke();
  }
  ctx.restore();

  ctx.strokeStyle = "rgba(214, 232, 255, 0.75)";
  ctx.lineWidth = 2;
  arrodonir_rect(ctx, x + 5, y + 5, AMPLADA_CARTA - 10, ALTURA_CARTA - 10, RADI_CARTA - 4);
  ctx.stroke();

  ctx.fillStyle = "rgba(214, 232, 255, 0.9)";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "700 28px Georgia, serif";
  ctx.fillText(SIMBOLS_PAL.piques, x + AMPLADA_CARTA / 2, y + ALTURA_CARTA / 2);
}

function dibuixar_estat_central(ctx, estat) {
  const text = TEXT_ESTAT[estat] || "";
  if (!text) {
    return;
  }

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillStyle = "rgba(246, 231, 184, 0.72)";
  ctx.font = "600 17px system-ui, sans-serif";
  ctx.fillText(text, AMPLADA / 2, ALTURA / 2);
}

function dibuixar_resultat(ctx, resultat) {
  const text = TEXT_RESULTAT[resultat.tipus] || "";
  if (!text) {
    return;
  }

  const color = color_resultat(resultat.tipus);
  const amplada = 360;
  const altura = resultat.motiu ? 92 : 74;
  const centre_y = ALTURA / 2 + 10;
  const x = AMPLADA / 2 - amplada / 2;
  const y = centre_y - altura / 2;

  ctx.save();
  ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
  ctx.shadowBlur = 18;
  ctx.shadowOffsetY = 8;
  ctx.fillStyle = "rgba(6, 24, 15, 0.82)";
  arrodonir_rect(ctx, x, y, amplada, altura, 18);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  arrodonir_rect(ctx, x, y, amplada, altura, 18);
  ctx.stroke();

  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillStyle = color;
  ctx.font = "800 30px system-ui, sans-serif";
  ctx.fillText(text, AMPLADA / 2, y + (resultat.motiu ? 34 : altura / 2));

  if (resultat.motiu) {
    const motiu = TEXT_MOTIU[resultat.motiu] || "";
    ctx.fillStyle = "rgba(246, 231, 184, 0.8)";
    ctx.font = "600 15px system-ui, sans-serif";
    ctx.fillText(motiu, AMPLADA / 2, y + 66);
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
