from abc import ABC, abstractmethod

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


#Servidor Base

class Servidor(DefesaMixin, VulnerabilidadeMixin, ABC):
    def __init__(self, nome, defesa, vulnerabilidades=(), reacoes=1):
        if reacoes < 1:
            raise ValueError("O servidor precisa reagir pelo menos 1 vez por turno.")
        self.__nome = nome
        self.__reacoes = reacoes
        self._iniciar_defesa(defesa)
        self._iniciar_vulnerabilidades(vulnerabilidades)

    @property
    def nome(self):
        return self.__nome

    @property
    def reacoes(self):
        return self.__reacoes

    @property
    @abstractmethod
    def descricao(self):
        pass

    def status(self):
        return (f"{self.nome} | defesa {self.defesa} | "
                f"reações por turno {self.reacoes}")


# Servidores 

class ServidorWeb(Servidor):
    def __init__(self):
        super().__init__(
            nome="Servidor Web",
            defesa=5,
            vulnerabilidades=["sql_injection", "xss"],
            reacoes=1,
        )

    @property
    def descricao(self):
        return "Site da empresa: fácil de acessar, mas cheio de falhas."


class ServidorArquivos(Servidor):
    def __init__(self):
        super().__init__(
            nome="Servidor de Arquivos",
            defesa=8,
            vulnerabilidades=["permissao_fraca", "senha_fraca"],
            reacoes=2,
        )

    @property
    def descricao(self):
        return "Armazena documentos internos: permissões mal configuradas."


class ServidorBanco(Servidor):
    def __init__(self):
        super().__init__(
            nome="Banco de Dados",
            defesa=12,
            vulnerabilidades=["senha_fraca"],
            reacoes=3,
        )

    @property
    def descricao(self):
        return "Guarda os dados sensíveis: forte e reage rápido a ruído."