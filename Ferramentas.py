
from abc import ABC, abstractmethod


# CLASSES FERRAMENTAS

class Ferramentas(ABC):
    def __init__(self, nome, descricao):
        self.__nome = nome
        self.__descricao = descricao

    @abstractmethod
    def dadosDaFerramenta(self):
        pass

    @abstractmethod
    def usar(self):
        pass


class FerramentasAtaque(Ferramentas):
    def __init__(self, nome, descricao, dano, danoSigilo):
        super().__init__(nome, descricao)
        self.__dano = dano
        self.__danoSigilo = danoSigilo

    def usar(self):
        return f"Usou a ferramenta de força {self.nome}."

    @property
    def nome(self):
        return self._Ferramentas__nome

    @property
    def descricao(self):
        return self._Ferramentas__descricao

    @property
    def dano(self):
        return self.__dano

    @property
    def danoSigilo(self):
        return self.__danoSigilo

    def dadosDaFerramenta(self):
        return [self.nome, self.descricao, self.dano, self.danoSigilo]


class FerramentasDefesa(Ferramentas):
    def __init__(self, nome, descricao, defesa, danoSigilo):
        super().__init__(nome, descricao)
        self.__defesa = defesa
        self.__danoSigilo = danoSigilo

    def usar(self):
        return f"Usou a ferramenta de defesa {self.nome}."

    @property
    def nome(self):
        return self._Ferramentas__nome

    @property
    def descricao(self):
        return self._Ferramentas__descricao

    @property
    def defesa(self):
        return self.__defesa

    @property
    def danoSigilo(self):
        return self.__danoSigilo

    def dadosDaFerramenta(self):
        return [self.nome, self.descricao, self.defesa, self.danoSigilo]


class FerramentasBruta(Ferramentas):
    def __init__(self, nome, descricao, dano, danoSigilo):
        super().__init__(nome, descricao)
        self.__dano = dano
        self.__danoSigilo = danoSigilo

    def usar(self):
        return f"Usou a ferramenta de força bruta {self.nome}."

    @property
    def nome(self):
        return self._Ferramentas__nome

    @property
    def descricao(self):
        return self._Ferramentas__descricao

    @property
    def dano(self):
        return self.__dano

    @property
    def danoSigilo(self):
        return self.__danoSigilo

    def dadosDaFerramenta(self):
        return [self.nome, self.descricao, self.dano, self.danoSigilo]


# ÁREA DE TESTES

sqlmap = FerramentasAtaque("SQLMap", "Detecta e explora as falhas de injeção de SQL.", 15, 15)
print(sqlmap.dadosDaFerramenta())

veracrypt = FerramentasDefesa("VeraCrypt", "Criptografa tudo, diminui a chance de vazamento de dados.", 20, 15)
print(veracrypt.usar())
print(veracrypt.dadosDaFerramenta())

metasploit = FerramentasBruta("MetaSploit", "Encontra vunerabilidades em sistemas, redes e aplicações.", 30, 25)
print(metasploit.dadosDaFerramenta())
