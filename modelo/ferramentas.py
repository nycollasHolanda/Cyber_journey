from abc import ABC, abstractmethod

# CLASSES FERRAMENTAS
class Ferramentas(ABC):
    def __init__(self, nome, descricao, danoSigilo, comando):
        self.__nome = nome
        self.__descricao = descricao
        self.__danoSigilo = danoSigilo
        self.__comando = comando

    @property
    def nome(self):
        return self.__nome

    @property
    def descricao(self):
        return self.__descricao

    @property
    def danoSigilo(self):
        return self.__danoSigilo

    @property
    def comando(self):
        return self.__comando

    @abstractmethod
    def usar(self):
        pass


class FerramentasAtaque(Ferramentas):
    def __init__(self, nome, descricao, dano, danoSigilo, comando, fraqueza=None):
        super().__init__(nome, descricao, danoSigilo, comando)
        self.__dano = dano
        self.__fraqueza = fraqueza

    @property
    def dano(self):
        return self.__dano

    @property
    def fraqueza(self):
        return self.__fraqueza

    def usar(self):
        return f"Usou a ferramenta de ataque {self.nome}."


class FerramentasBruta(FerramentasAtaque):
    def usar(self):
        return f"Usou a ferramenta de força bruta {self.nome}."


class FerramentasDefesa(Ferramentas):
    def __init__(self, nome, descricao, defesa, danoSigilo, comando):
        super().__init__(nome, descricao, danoSigilo, comando)
        self.__defesa = defesa

    @property
    def defesa(self):
        return self.__defesa

    def usar(self):
        return f"Usou a ferramenta de defesa {self.nome}."