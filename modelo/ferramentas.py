from abc import ABC, abstractmethod

# CLASSES FERRAMENTAS
class Ferramentas(ABC):
    def __init__(self, nome, descricao):
        """Inicializa os dados básicos de uma ferramenta."""
        self.__nome = nome
        self.__descricao = descricao

    @abstractmethod
    def usar(self):
        """Executa a ação da ferramenta e retorna a mensagem correspondente."""
        pass


class FerramentasAtaque(Ferramentas):
    def __init__(self, nome, descricao, dano, danoSigilo):
        """Inicializa uma ferramenta de ataque com dano e ruído."""
        super().__init__(nome, descricao)
        self.__dano = dano
        self.__danoSigilo = danoSigilo

    def usar(self):
        """Executa a ação da ferramenta e retorna a mensagem correspondente."""
        return f"Usou a ferramenta de ataque {self.nome}."

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return self._Ferramentas__nome

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return self._Ferramentas__descricao

    @property
    def dano(self):
        """Retorna o valor de dano causado pela ferramenta."""
        return self.__dano

    @property
    def danoSigilo(self):
        """Retorna o nível de ruído produzido pela ferramenta."""
        return self.__danoSigilo

class FerramentasDefesa(Ferramentas):
    def __init__(self, nome, descricao, defesa, danoSigilo):
        """Inicializa uma ferramenta de defesa com defesa e ruído."""
        super().__init__(nome, descricao)
        self.__defesa = defesa
        self.__danoSigilo = danoSigilo

    def usar(self):
        """Executa a ação da ferramenta e retorna a mensagem correspondente."""
        return f"Usou a ferramenta de defesa {self.nome}."

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return self._Ferramentas__nome

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return self._Ferramentas__descricao

    @property
    def defesa(self):
        """Retorna o valor de defesa do personagem ou servidor."""
        return self.__defesa

    @property
    def danoSigilo(self):
        """Retorna o nível de ruído produzido pela ferramenta."""
        return self.__danoSigilo


class FerramentasBruta(Ferramentas):
    def __init__(self, nome, descricao, dano, danoSigilo):
        """Inicializa uma ferramenta de força bruta com dano e ruído."""
        super().__init__(nome, descricao)
        self.__dano = dano
        self.__danoSigilo = danoSigilo

    def usar(self):
        """Executa a ação da ferramenta e retorna a mensagem correspondente."""
        return f"Usou a ferramenta de força bruta {self.nome}."

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return self._Ferramentas__nome

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return self._Ferramentas__descricao

    @property
    def dano(self):
        """Retorna o valor de dano causado pela ferramenta."""
        return self.__dano

    @property
    def danoSigilo(self):
        """Retorna o nível de ruído produzido pela ferramenta."""
        return self.__danoSigilo