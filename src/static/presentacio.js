const formatador = new Intl.NumberFormat("ca-ES", { maximumFractionDigits: 1 });

export function fitxes(meitats) {
  return formatador.format(meitats / 2);
}
