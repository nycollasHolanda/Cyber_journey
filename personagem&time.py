from abc import ABC, abstractmethod

# Time

class Time(ABC):
    def __init__(self, mult_dano, mult_ruido):
        self.__mult_dano = mult_dano
        self.__mult_ruido = mult_ruido

    @property
    def mult_dano(self):
        return self.__mult_dano

    @property
    def mult_ruido(self):
        return self.__mult_ruido

    @property
    @abstractmethod
    def nome(self):
        pass

    @property
    @abstractmethod
    def descricao(self):
        pass

    def modificar_dano(self, dano):
        return dano * self.mult_dano

    def modificar_ruido(self, ruido):
        return ruido * self.mult_ruido


class RedTeam(Time):
    def __init__(self):
        super().__init__(mult_dano=1.5, mult_ruido=1.5)

    @property
    def nome(self):
        return "Red Team"

    @property
    def descricao(self):
        return "Ofensivo: causa mais dano, mas faz muito ruído."


class BlueTeam(Time):
    def __init__(self):
        super().__init__(mult_dano=0.7, mult_ruido=0.6)

    @property
    def nome(self):
        return "Blue Team"

    @property
    def descricao(self):
        return "Defensivo: causa menos dano, mas faz pouco ruído."


class PurpleTeam(Time):
    def __init__(self):
        super().__init__(mult_dano=1.0, mult_ruido=1.0)

    @property
    def nome(self):
        return "Purple Team"

    @property
    def descricao(self):
        return "Equilibrado: dano e ruído medianos."

# Personagem

class Personagem:
    RUIDO_MAXIMO = 100

    def __init__(self, nome, time, ataque=10, defesa=10):
        self.__nome = nome
        self.__time = time
        self.__ataque = ataque
        self.__defesa = defesa
        self.__ruido = 0

    