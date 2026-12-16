from abc import ABC, abstractmethod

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
    def __init__(self, nome, defesa, vulnerabilidades=(), reacoes=1):
        """Inicializa um servidor com nome, defesa, vulnerabilidades e reações."""
        if reacoes < 1:
            raise ValueError("O servidor precisa reagir pelo menos 1 vez por turno.")
        self.__nome = nome
        self.__reacoes = reacoes
        self._iniciar_defesa(defesa)
        self._iniciar_vulnerabilidades(vulnerabilidades)

    @property
    def nome(self):
        """Retorna o nome definido para o objeto."""
        return self.__nome

    @property
    def reacoes(self):
        """Retorna a quantidade de reações do servidor."""
        return self.__reacoes

    @property
    @abstractmethod
    def descricao(self):
        """Retorna a descrição do objeto."""
        pass

    def status(self):
        """Retorna um resumo do nome, da defesa e das reações do servidor."""
        return (f"{self.nome} | defesa {self.defesa} | "
                f"reações por turno {self.reacoes}")


# Servidores 

class ServidorWeb(Servidor):
    def __init__(self):
        """Inicializa o servidor web com suas características e vulnerabilidades."""
        super().__init__(
            nome="Servidor Web",
            defesa=5,
            vulnerabilidades=["sql_injection", "xss"],
            reacoes=1,
        )

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Site da empresa: fácil de acessar, mas cheio de falhas."


class ServidorArquivos(Servidor):
    def __init__(self):
        """Inicializa o servidor de arquivos com suas características e vulnerabilidades."""
        super().__init__(
            nome="Servidor de Arquivos",
            defesa=8,
            vulnerabilidades=["permissao_fraca", "senha_fraca"],
            reacoes=2,
        )

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Armazena documentos internos: permissões mal configuradas."


class ServidorBanco(Servidor):
    def __init__(self):
        """Inicializa o banco de dados com suas características e vulnerabilidades."""
        super().__init__(
            nome="Banco de Dados",
            defesa=12,
            vulnerabilidades=["senha_fraca"],
            reacoes=3,
        )

    @property
    def descricao(self):
        """Retorna a descrição do objeto."""
        return "Guarda os dados sensíveis: forte e reage rápido a ruído."