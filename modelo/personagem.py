from abc import ABC, abstractmethod

# Time

class Time(ABC):
    def __init__(self, mult_dano, mult_ruido):
        """Inicializa os multiplicadores de dano e ruído do time."""
        self.__mult_dano = mult_dano
        self.__mult_ruido = mult_ruido

    @property
    def mult_dano(self):
        """Retorna o multiplicador de dano do time."""
        return self.__mult_dano

    @property
    def mult_ruido(self):
        """Retorna o multiplicador de ruído do time."""
        return self.__mult_ruido

    @property
    @abstractmethod
    def nome(self):
        """Retorna o nome definido para o objeto."""
        pass

    @property
    @abstractmethod
    def descricao(self):
        """Retorna a descrição do objeto."""
        pass

    def modificar_dano(self, dano):
        """Aplica o multiplicador do time ao dano informado."""
        return dano * self.mult_dano

    def modificar_ruido(self, ruido):
        """Aplica o multiplicador do time ao ruído informado."""
        return ruido * self.mult_ruido


class RedTeam(Time):
    def __init__(self):
        """Inicializa o time especializado em causar dano."""
        super().__init__(mult_dano=1.5, mult_ruido=1.5)

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return "Red Team"

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Ofensivo: causa mais dano, mas faz muito ruído."


class BlueTeam(Time):
    def __init__(self):
        """Inicializa o time especializado em reduzir ruído."""
        super().__init__(mult_dano=0.7, mult_ruido=0.6)

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return "Blue Team"

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Defensivo: causa menos dano, mas faz pouco ruído."


class PurpleTeam(Time):
    def __init__(self):
        """Inicializa o time com características equilibradas."""
        super().__init__(mult_dano=1.0, mult_ruido=1.0)

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return "Purple Team"

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Equilibrado: dano e ruído medianos."


# Personagem

class Personagem:
    def __init__(self, nome, time, vida = 50, ataque=10, defesa=10):
        """Inicializa o personagem com nome, time, ataque e defesa."""
        self.__nome = nome
        self.__time = time
        self.__vida = vida
        self.__ataque = ataque
        self.__defesa = defesa

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return self.__nome

    @property
    def time(self):
        """Retorna o time associado ao personagem."""
        return self.__time

    @property
    def vida(self):
        "Retorna o valor da vida do personagem"
        return self.__vida

    @property
    def ataque(self):
        """Retorna o valor de ataque do personagem."""
        return self.__ataque

    @property
    def defesa(self):
        """Retorna o valor de defesa do personagem ou servidor."""
        return self.__defesa

    def get_vida(self):
        return self.__vida

    # Regras de jogo

    # dano final = (dano da ferramenta + ataque do personagem) * multiplicador do time
    def calcular_dano(self, dano_base):
        """Calcula o dano final considerando os atributos do personagem e do time."""
        return self.__time.modificar_dano(dano_base + self.__ataque)

    # ruído final = ruído da ferramenta * multiplicador do time
    def calcular_ruido(self, ruido_base):
        """Calcula o ruído final considerando o time do personagem."""
        return self.__time.modificar_ruido(ruido_base)
    