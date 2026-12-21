class Reacao:
    def __init__(self, texto, opcoes, correta, dano=5, ruido=10, fraqueza=None):
        """Inicializa uma reação com enunciado, opções, resposta correta e efeitos."""
        if len(opcoes) < 2:
            raise ValueError("Uma reação precisa de pelo menos 2 opções.")
        if not 0 <= correta < len(opcoes):
            raise ValueError("O índice da resposta correta não existe nas opções.")
        if dano < 0 or ruido < 0:
            raise ValueError("Dano e ruído não podem ser negativos.")

        self.__texto = texto
        self.__opcoes = list(opcoes)
        self.__correta = correta
        self.__dano = dano
        self.__ruido = ruido
        self.__fraqueza = fraqueza

    @property
    def texto(self):
        """Documenta a operação texto."""
        return self.__texto

    @property
    def opcoes(self):
        """Documenta a operação opcoes."""
        return list(self.__opcoes)

    @property
    def dano(self):
        """Retorna o valor de dano causado pela ferramenta."""
        return self.__dano

    @property
    def ruido(self):
        """Documenta a operação ruido."""
        return self.__ruido

    @property
    def fraqueza(self):
        """Retorna a vulnerabilidade relacionada à reação."""
        return self.__fraqueza

    def verificar(self, indice):
        # Devolve True se a opção escolhida é a correta (não altera nada)"
        """Verifica se o índice informado corresponde à opção correta."""
        if not 0 <= indice < len(self.__opcoes):
            raise ValueError("Opção inexistente.")
        return indice == self.__correta

    def responder(self, indice, personagem, batalha):
        # Aplica a consequência da resposta na barra de vida
        
        """Processa a resposta do jogador e aplica seus efeitos na batalha."""
        if self.verificar(indice):
            batalha.aplicar_efeito(dano_servidor=personagem.calcular_dano(self.__dano), fraqueza=self.__fraqueza)
            return True
        batalha.aplicar_efeito(ruido=personagem.calcular_ruido(self.__ruido))
        return False

def reacoes_fase1():
    #ServidorWeb: 1 reação

    """Cria e retorna as reações utilizadas na primeira fase."""
    return [
        Reacao(
            texto=("Você digitou uma aspa simples (') no campo de login do site "
                   "e ele mostrou um erro do banco de dados na tela. "
                   "O que isso indica?"),
            opcoes=["O site é vulnerável a SQL Injection",
                    "O site está protegido por um firewall forte",
                    "O servidor foi desligado"],
            correta=0,
            dano=60, ruido=5,
            fraqueza="sql_injection",
        ),
    ]


def reacoes_fase2():
    #ServidorArquivos: 2 reações

    """Cria e retorna as reações utilizadas na segunda fase."""
    return [
        Reacao(
            texto=("Você abriu a pasta de documentos internos sem digitar senha, "
                   "porque qualquer usuário da rede pode ler os arquivos. "
                   "Qual é a falha?"),
            opcoes=["O backup está desatualizado",
                    "A permissão de acesso está mal configurada",
                    "A criptografia está forte demais"],
            correta=1,
            dano=60, ruido=10,
            fraqueza="permissao_fraca",
        ),
        Reacao(
            texto=("A conta do administrador usa a senha 123456. "
                   "Qual ferramenta é a melhor escolha para explorar isso?"),
            opcoes=["Log Cleaner, que apaga rastros",
                    "VeraCrypt, que criptografa arquivos",
                    "Hydra, que testa muitas senhas comuns"],
            correta=2,
            dano=60, ruido=10,
            fraqueza="senha_fraca",
        ),
    ]


def reacoes_fase3():
    # ServidorBanco: 3 reações
    """Cria e retorna as reações utilizadas na terceira fase."""
    return [
        Reacao(
            texto=("O banco de dados aceita tentativas de login ilimitadas e não "
                   "bloqueia o usuário depois de vários erros. "
                   "Qual abordagem aproveita melhor essa falha?"),
            opcoes=["Phishing por e-mail para o administrador",
                    "Ataque de força bruta com uma lista de senhas comuns",
                    "XSS na página inicial",
                    "Apagar os logs antes de começar"],
            correta=1,
            dano=26, ruido=10,
            fraqueza="senha_fraca",
        ),
        Reacao(
            texto=("Depois de 5 tentativas erradas, o servidor bloqueou o seu IP "
                   "e disparou um alerta. Qual é a melhor reação?"),
            opcoes=["Mudar o caminho da conexão (ProxyChains ou Tor) e "
                    "reduzir o ritmo das tentativas",
                    "Insistir com o mesmo IP, só que mais rápido",
                    "Desligar o computador e desistir da invasão",
                    "Avisar o administrador do servidor"],
            correta=0,
            dano=26, ruido=10,
            fraqueza="senha_fraca",
        ),
        Reacao(
            texto=("Você descobriu a senha do administrador, mas suas tentativas "
                   "ficaram registradas nos logs do servidor. O que fazer antes "
                   "de sair para não ser descoberto?"),
            opcoes=["Mandar um e-mail avisando da invasão",
                    "Trocar a senha do administrador por outra mais simples",
                    "Usar o Log Cleaner para apagar os seus rastros",
                    "Deixar tudo como está"],
            correta=2,
            dano=26, ruido=10,
            fraqueza="senha_fraca",
        ),
    ]


def reacoes_da_fase(numero):
    # Devolve a lista de reações da fase 1, 2 ou 3
    """Retorna a lista de reações correspondente ao número da fase."""
    fases = {1: reacoes_fase1, 2: reacoes_fase2, 3: reacoes_fase3}
    if numero not in fases:
        raise ValueError("A fase precisa ser 1, 2 ou 3.")
    return fases[numero]()
