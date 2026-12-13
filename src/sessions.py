import secrets
import threading

from src.joc import Bot, Estadistiques


class Sessio:
    def __init__(self, identificador):
        self.identificador = identificador
        self.revisio = 0
        self.saldo_meitats = 2000
        self.estadistiques = Estadistiques()
        self.historial = []
        self.nombre_bots = 0
        self.bots = {}
        self.bloqueig = threading.RLock()
        self.ronda = None

    def configurar_bots(self, nombre):
        for seient in range(1, nombre + 1):
            if seient not in self.bots:
                self.bots[seient] = Bot(seient)
        self.nombre_bots = nombre

    def bots_habilitats(self):
        return [self.bots[n] for n in range(1, self.nombre_bots + 1)]


class MagatzemSessions:
    def __init__(self):
        self._sessions = {}
        self._bloqueig = threading.Lock()

    def crear(self):
        with self._bloqueig:
            identificador = secrets.token_urlsafe(32)
            while identificador in self._sessions:
                identificador = secrets.token_urlsafe(32)
            sessio = Sessio(identificador)
            self._sessions[identificador] = sessio
            return sessio

    def obtenir(self, identificador):
        if not identificador:
            return None
        with self._bloqueig:
            return self._sessions.get(identificador)
