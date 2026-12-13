import secrets
import threading

from src.joc import Estadistiques


class Sessio:
    def __init__(self, identificador):
        self.identificador = identificador
        self.revisio = 0
        self.saldo_meitats = 2000
        self.estadistiques = Estadistiques()
        self.historial = []
        self.bloqueig = threading.RLock()
        self.ronda = None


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
