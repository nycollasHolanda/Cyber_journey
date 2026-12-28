from abc import ABC, abstractmethod
from dataclasses import dataclass
import random

@dataclass(frozen=True)
class ResultadoServidor:
    mensagem: str
    dano_hacker: float = 0

class DefesaMixin:
    def _iniciar_defesa(self, defesa):
        """Inicializa o valor de defesa do servidor."""
        self.__defesa = defesa

    @property
    def defesa(self):
        """Retorna o valor de defesa do personagem ou servidor."""
        return self.__defesa

    def fortalecer(self, valor):
        """Aumenta o valor de defesa pelo valor informado."""
        self.__defesa += valor

    def aplicar_defesa(self, dano):
        """Reduz o dano recebido considerando a defesa do servidor."""
        return max(0, dano - self.__defesa)


class VulnerabilidadeMixin:
    BONUS_VULNERABILIDADE = 1.5

    def _iniciar_vulnerabilidades(self, vulnerabilidades):
        """Inicializa a lista de vulnerabilidades do servidor."""
        self.__vulnerabilidades = set(vulnerabilidades)

    @property
    def vulnerabilidades(self):
        """Retorna as vulnerabilidades cadastradas no servidor."""
        return set(self.__vulnerabilidades)

    def tem_vulnerabilidade(self, vulnerabilidade):
        """Verifica se o servidor possui a vulnerabilidade informada."""
        return vulnerabilidade in self.__vulnerabilidades

    def corrigir_vulnerabilidade(self, vulnerabilidade):
        """Remove a vulnerabilidade corrigida da lista do servidor."""
        self.__vulnerabilidades.discard(vulnerabilidade)

    def aplicar_bonus_vulnerabilidade(self, dano, vulnerabilidade):
        """Calcula o dano adicional quando a vulnerabilidade é explorada."""
        if vulnerabilidade is not None and self.tem_vulnerabilidade(vulnerabilidade):
            return dano * self.BONUS_VULNERABILIDADE
        return dano


#Servidor Base

class Servidor(DefesaMixin, VulnerabilidadeMixin, ABC):
    def __init__(self, nome, defesa, alvo ,vida=100, vulnerabilidades=(), reacoes=1):
        if reacoes < 1:
            raise ValueError("O servidor precisa reagir pelo menos 1 vez por turno.")
        self.__nome = nome
        self.__vida_maxima = vida
        self.__vida = vida
        self.__reacoes = reacoes
        self.__alvo = alvo
        self._iniciar_defesa(defesa)
        self._iniciar_vulnerabilidades(vulnerabilidades)

    @property
    def nome(self):
        return self.__nome

    @property
    def vida(self):
        return self.__vida

    @property
    def vida_maxima(self):
        return self.__vida_maxima

    @property
    def derrotado(self):
        return self.__vida <= 0

    @property
    def reacoes(self):
        return self.__reacoes
    
    @property
    def alvo(self):
        return self.__alvo

    @property
    @abstractmethod
    def descricao(self):
        pass

    @abstractmethod
    def reagir(self):
        """Decide a ação do servidor no turno dele um ResultadoServidor."""
        pass

    def estimar_dano(self, dano, fraqueza=None):
        """Calcula o dano que seria causado (bônus de fraqueza e defesa), sem aplicar."""
        dano = self.aplicar_bonus_vulnerabilidade(dano, fraqueza)
        return self.aplicar_defesa(dano)

    def receber_dano(self, dano, fraqueza=None):
        """Aplica o dano e devolve o valor real causado."""
        dano = self.estimar_dano(dano, fraqueza)
        self.__vida = max(0, self.__vida - dano)
        return dano

# Servidores 

class ServidorWeb(Servidor):
    def __init__(self):
        """Inicializa o servidor web com suas características e vulnerabilidades."""
        super().__init__(
            nome="Servidor Web",
            vida=120,
            defesa=6,
            alvo = "web.corp",
            vulnerabilidades=["sql_injection", "xss"],
        )

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Site da empresa: fácil de acessar, mas cheio de falhas."

    def reagir(self):
        LIMITE_DEFESA = 10

        if self.defesa < LIMITE_DEFESA:
            self.fortalecer(2)
            return ResultadoServidor("WAF ativado: a defesa aumentou")
        return ResultadoServidor("WAF no limite", dano_hacker=(random.randint(1, 4)))


class ServidorArquivos(Servidor):
    def __init__(self):
        """Inicializa o servidor de arquivos com suas características e vulnerabilidades."""
        super().__init__(
            nome="Servidor de Arquivos",
            vida=180,
            defesa=8,
            alvo = "files.corp",
            vulnerabilidades=["permissao_fraca", "senha_fraca"],
        )

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Armazena documentos internos: permissões mal configuradas."

    def reagir(self):


        return ResultadoServidor("IP rastreado", dano_hacker=(random.randint(4, 6)))

class ServidorBanco(Servidor):
    def __init__(self):
        """Inicializa o banco de dados com suas características e vulnerabilidades."""
        super().__init__(
            nome="Banco de Dados",
            vida=260,
            defesa=9,
            alvo = "db.corp",
            vulnerabilidades=["senha_fraca"],
        )

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Guarda os dados sensíveis: o servidor mais bem defendido."

    def reagir(self):
        LIMITE_DEFESA = 16

        if self.defesa < LIMITE_DEFESA:
            self.fortalecer(2)
        return ResultadoServidor("Intrusão detectada", dano_hacker=(random.randint(5, 9)))