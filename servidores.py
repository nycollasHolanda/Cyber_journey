from abc import ABC, abstractmethod

class VidaMixin:
    def _iniciar_vida(self, vida):
        self.__vida = vida
        self.__vida_max = vida
        
    @property
    def vida(self):
        return self.__vida

    @property
    def vida_max(self):
        return self.__vida_max

    @property
    def derrotado(self):
        return self.__vida <= 0

    def perder_vida(self, valor):
        self.__vida = max(0, self.__vida - valor)

    def curar(self, valor):
        self.__vida = min(self.__vida_max, self.__vida + valor)


class DefesaMixin:
    def _iniciar_defesa(self, defesa):
        self.__defesa = defesa

    @property
    def defesa(self):
        return self.__defesa

    def fortalecer(self, valor):
        self.__defesa += valor

    def aplicar_defesa(self, dano):
        return max(0, dano - self.__defesa)


class VulnerabilidadeMixin:
    BONUS_VULNERABILIDADE = 1.5

    def _iniciar_vulnerabilidades(self, vulnerabilidades):
        self.__vulnerabilidades = set(vulnerabilidades)

    @property
    def vulnerabilidades(self):
        return set(self.__vulnerabilidades)

    def tem_vulnerabilidade(self, vulnerabilidade):
        return vulnerabilidade in self.__vulnerabilidades

    def corrigir_vulnerabilidade(self, vulnerabilidade):
        self.__vulnerabilidades.discard(vulnerabilidade)

    def aplicar_bonus_vulnerabilidade(self, dano, vulnerabilidade):
        if vulnerabilidade is not None and self.tem_vulnerabilidade(vulnerabilidade):
            return dano * self.BONUS_VULNERABILIDADE
        return dano


class AlertaMixin:
    def _iniciar_alerta(self, limite_alerta):
        self.__alerta = 0
        self.__limite_alerta = limite_alerta

    @property
    def alerta(self):
        return self.__alerta

    @property
    def limite_alerta(self):
        return self.__limite_alerta

    @property
    def detectou(self):
        return self.__alerta >= self.__limite_alerta

    def receber_ruido(self, ruido):
        self.__alerta += ruido

    def reduzir_alerta(self, valor):
        self.__alerta = max(0, self.__alerta - valor)

#Servidor Base

class Servidor(VidaMixin, DefesaMixin, VulnerabilidadeMixin, AlertaMixin, ABC):
    def __init__(self, nome, vida, defesa, vulnerabilidades=(), limite_alerta=100):
        self.__nome = nome
        self._iniciar_vida(vida)
        self._iniciar_defesa(defesa)
        self._iniciar_vulnerabilidades(vulnerabilidades)
        self._iniciar_alerta(limite_alerta)

    @property
    def nome(self):
        return self.__nome

    @property
    @abstractmethod
    def descricao(self):
        pass

    # Única regra que combina vários mixins: fica num lugar só.
    # dano final = (dano * bônus de vulnerabilidade) - defesa
    def receber_ataque(self, dano, ruido, vulnerabilidade=None):
        dano = self.aplicar_bonus_vulnerabilidade(dano, vulnerabilidade)
        dano = self.aplicar_defesa(dano)
        self.perder_vida(dano)
        self.receber_ruido(ruido)
        return dano

    def status(self):
        return (f"{self.nome} | vida {self.vida}/{self.vida_max} | "
                f"defesa {self.defesa} | alerta {self.alerta}/{self.limite_alerta}")


# Servidores 

class ServidorWeb(Servidor):
    def __init__(self):
        super().__init__(
            nome="Servidor Web",
            vida=100,
            defesa=5,
            vulnerabilidades=["sql_injection", "xss"],
            limite_alerta=120,
        )

    @property
    def descricao(self):
        return "Site da empresa: fácil de acessar, mas cheio de falhas."


class ServidorArquivos(Servidor):
    def __init__(self):
        super().__init__(
            nome="Servidor de Arquivos",
            vida=120,
            defesa=8,
            vulnerabilidades=["permissao_fraca", "senha_fraca"],
            limite_alerta=100,
        )

    @property
    def descricao(self):
        return "Armazena documentos internos: permissões mal configuradas."


class ServidorBanco(Servidor):
    def __init__(self):
        super().__init__(
            nome="Banco de Dados",
            vida=150,
            defesa=12,
            vulnerabilidades=["senha_fraca"],
            limite_alerta=80,
        )

    @property
    def descricao(self):
        return "Guarda os dados sensíveis: forte e reage rápido a ruído."