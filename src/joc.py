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
