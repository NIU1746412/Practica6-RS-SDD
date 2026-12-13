import random
from dataclasses import dataclass

PALS = ("cors", "diamants", "piques", "trebols")
VALORS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
PUNTS_VALOR = {
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
    "6": 6,
    "7": 7,
    "8": 8,
    "9": 9,
    "10": 10,
    "J": 10,
    "Q": 10,
    "K": 10,
}


@dataclass(frozen=True)
class Carta:
    pal: str
    valor: str

    def a_diccionari(self):
        return {"pal": self.pal, "valor": self.valor}


def crear_baralla():
    return [Carta(pal, valor) for pal in PALS for valor in VALORS]


class Baralla:
    def __init__(self, cartes=None):
        if cartes is None:
            cartes = crear_baralla()
        self._cartes = list(cartes)

    @property
    def cartes_restants(self):
        return len(self._cartes)

    def barrejar(self, rng=None):
        if rng is None:
            rng = random
        rng.shuffle(self._cartes)

    def extreure(self):
        if not self._cartes:
            raise IndexError("La baralla es buida")
        return self._cartes.pop(0)


def calcular_punts(cartes):
    total = 0
    asos = 0

    for carta in cartes:
        if carta.valor == "A":
            asos += 1
            total += 1
        else:
            total += PUNTS_VALOR[carta.valor]

    for _ in range(asos):
        if total + 10 <= 21:
            total += 10

    return total


def es_natural(cartes):
    if len(cartes) != 2:
        return False
    valors = [carta.valor for carta in cartes]
    return "A" in valors and any(
        valor in ("10", "J", "Q", "K") for valor in valors
    )


APOSTES_BOT = {"PRUDENT": 10, "AGRESSIU": 50}


def es_suau(cartes):
    minim = sum(1 if c.valor == "A" else PUNTS_VALOR[c.valor] for c in cartes)
    return calcular_punts(cartes) > minim


def ha_de_demanar(personalitat, cartes, visible):
    """Decideix sense rebre la carta oculta ni la baralla pendent."""
    if personalitat not in APOSTES_BOT:
        raise ValueError("Personalitat desconeguda")
    punts = calcular_punts(cartes)
    if punts >= 21:
        return False
    if personalitat == "PRUDENT":
        return punts <= 17 if es_suau(cartes) else punts < 15
    if es_suau(cartes):
        return punts <= 18
    valor_visible = 11 if visible.valor == "A" else PUNTS_VALOR[visible.valor]
    return punts < (17 if 2 <= valor_visible <= 6 else 19)


def comparar_mans(jugador, crupier):
    natural_jugador, natural_crupier = es_natural(jugador), es_natural(crupier)
    if natural_jugador or natural_crupier:
        tipus = "empat" if natural_jugador and natural_crupier else (
            "victoria" if natural_jugador else "derrota"
        )
        return {"tipus": tipus, "motiu": "natural"}
    punts_jugador, punts_crupier = calcular_punts(jugador), calcular_punts(crupier)
    if punts_jugador > 21:
        return {"tipus": "derrota", "motiu": "exces"}
    if punts_crupier > 21:
        return {"tipus": "victoria", "motiu": "exces"}
    tipus = "empat" if punts_jugador == punts_crupier else (
        "victoria" if punts_jugador > punts_crupier else "derrota"
    )
    return {"tipus": tipus, "motiu": "comparacio"}


def retorn_brut_meitats(resultat, aposta):
    if resultat is None or resultat["tipus"] == "derrota":
        return 0
    if resultat["tipus"] == "empat":
        return aposta
    return aposta * 5 // 2 if resultat["motiu"] == "natural" else aposta * 2


class Bot:
    def __init__(self, seient):
        if seient not in (1, 2):
            raise ValueError("Seient desconegut")
        self.seient = seient
        self.nom = f"Bot {seient}"
        self.personalitat = ("PRUDENT", "AGRESSIU")[seient - 1]
        self.aposta_fixa_meitats = APOSTES_BOT[self.personalitat] * 2
        self.reiniciar()

    def reiniciar(self):
        self.saldo_meitats = 2000
        self.comptadors = dict(jugades=0, victories=0, derrotes=0, empats=0)
        self.retirat = False
        self.preparar()

    def preparar(self):
        self.cartes = []
        self.aposta_meitats = 0
        self.resultat = None
        self.estat = "RETIRAT" if self.retirat else "ESPERANT"

    def apostar(self):
        if self.estat != "ESPERANT":
            return False
        if self.saldo_meitats < self.aposta_fixa_meitats:
            self.retirat = True
            self.estat = "RETIRAT"
            return False
        self.aposta_meitats = self.aposta_fixa_meitats
        self.saldo_meitats -= self.aposta_meitats
        self.estat = "EN_JOC"
        return True

    def jugar(self, baralla, visible):
        if self.estat != "EN_JOC":
            return
        while ha_de_demanar(self.personalitat, self.cartes, visible):
            self.cartes.append(baralla.extreure())
        self.estat = "PASSAT" if calcular_punts(self.cartes) > 21 else "PLANTAT"

    def liquidar(self, crupier):
        if not self.aposta_meitats or self.estat == "RESOLT":
            return
        self.resultat = comparar_mans(self.cartes, crupier)
        self.saldo_meitats += retorn_brut_meitats(self.resultat, self.aposta_meitats)
        self.comptadors["jugades"] += 1
        camp = {"victoria": "victories", "derrota": "derrotes", "empat": "empats"}
        self.comptadors[camp[self.resultat["tipus"]]] += 1
        self.estat = "RESOLT"

    def vista_publica(self):
        return {
            "seient": self.seient, "nom": self.nom,
            "personalitat": self.personalitat, "estat": self.estat,
            "cartes": [c.a_diccionari() for c in self.cartes],
            "punts": calcular_punts(self.cartes),
            "aposta_meitats": self.aposta_meitats,
            "saldo_meitats": self.saldo_meitats,
            "resultat": dict(self.resultat) if self.resultat else None,
            "comptadors": dict(self.comptadors),
        }


class Estadistiques:
    def __init__(self):
        self.jugades = 0
        self.victories = 0
        self.derrotes = 0
        self.empats = 0
        self.naturals = 0
        self.ratxa_tipus = None
        self.ratxa_longitud = 0

    def _registrar_ratxa(self, tipus):
        if self.ratxa_tipus == tipus:
            self.ratxa_longitud += 1
        else:
            self.ratxa_tipus = tipus
            self.ratxa_longitud = 1

    def registrar(self, resultat, natural):
        self.jugades += 1
        tipus = resultat["tipus"]
        if tipus == "victoria":
            self.victories += 1
            self._registrar_ratxa("V")
        elif tipus == "derrota":
            self.derrotes += 1
            self._registrar_ratxa("D")
        else:
            self.empats += 1
            self.ratxa_tipus = None
            self.ratxa_longitud = 0
        if natural:
            self.naturals += 1

    def percentatge_victories(self):
        if self.jugades == 0:
            return 0.0
        decimes = (
            1000 * self.victories + self.jugades // 2
        ) // self.jugades
        return decimes / 10

    def a_diccionari(self):
        return {
            "jugades": self.jugades,
            "victories": self.victories,
            "derrotes": self.derrotes,
            "empats": self.empats,
            "naturals": self.naturals,
            "percentatge_victories": self.percentatge_victories(),
            "ratxa": {
                "tipus": self.ratxa_tipus,
                "longitud": self.ratxa_longitud,
            },
        }


class Ronda:
    def __init__(self, baralla, aposta_meitats=0, bots=None):
        self.baralla = baralla
        self.estat = "TORN_JUGADOR"
        self.aposta_meitats = aposta_meitats
        self.jugador = []
        self.crupier = []
        self.ocultes = 1
        self.resultat = None
        self.liquidada = False
        self.bots = list(bots or [])
        self.participants_bot = []
        for bot in self.bots:
            bot.preparar()
            if bot.apostar():
                self.participants_bot.append(bot)
        self._repartir()
        for bot in self.participants_bot:
            if es_natural(bot.cartes):
                bot.estat = "PLANTAT"
        if es_natural(self.jugador) or es_natural(self.crupier):
            self.resoldre()

    def _repartir(self):
        for _ in range(2):
            self.jugador.append(self.baralla.extreure())
            for bot in self.participants_bot:
                bot.cartes.append(self.baralla.extreure())
            self.crupier.append(self.baralla.extreure())

    def jugar_bots(self):
        for bot in self.participants_bot:
            bot.jugar(self.baralla, self.crupier[0])

    def punts_jugador(self):
        return calcular_punts(self.jugador)

    def punts_crupier(self):
        return calcular_punts(self.crupier)

    def _jugar_crupier(self):
        while self.punts_crupier() < 17:
            self.crupier.append(self.baralla.extreure())

    def demanar(self):
        if self.estat != "TORN_JUGADOR" or self.punts_jugador() >= 21:
            return False
        self.jugador.append(self.baralla.extreure())
        if self.punts_jugador() >= 21:
            self.resoldre()
        return True

    def plantar(self):
        if self.estat != "TORN_JUGADOR":
            return False
        self.resoldre()
        return True

    def resoldre(self):
        if self.estat == "RESOLTA":
            return

        self.ocultes = 0
        if not es_natural(self.crupier):
            self.jugar_bots()
            mans = [self.jugador] + [b.cartes for b in self.participants_bot]
            if any(not es_natural(ma) and calcular_punts(ma) <= 21 for ma in mans):
                self._jugar_crupier()
        self.resultat = comparar_mans(self.jugador, self.crupier)
        self.estat = "RESOLTA"

    def retorn_brut_meitats(self):
        return retorn_brut_meitats(self.resultat, self.aposta_meitats)

    def benefici_net_meitats(self):
        if self.resultat is None:
            return 0
        return self.retorn_brut_meitats() - self.aposta_meitats

    def vista_publica(self):
        if self.ocultes:
            cartes_visibles = self.crupier[: -self.ocultes]
        else:
            cartes_visibles = list(self.crupier)

        return {
            "estat": self.estat,
            "jugador": {
                "cartes": [carta.a_diccionari() for carta in self.jugador],
                "punts": calcular_punts(self.jugador),
            },
            "crupier": {
                "cartes": [
                    carta.a_diccionari() for carta in cartes_visibles
                ],
                "punts": calcular_punts(cartes_visibles),
                "ocultes": self.ocultes,
            },
            "resultat": self.resultat,
            "cartes_restants": self.baralla.cartes_restants,
            "aposta_meitats": self.aposta_meitats,
        }
