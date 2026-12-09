class Batalha:
    VIDA_MAXIMA = 100
    VIDA_INICIAL = 50

    DANO_ACERTO = 5
    RUIDO_ERRO = 10

    ESCOLHENDO_FERRAMENTA = "escolhendo_ferramenta"
    RESPONDENDO_QUIZ = "respondendo_quiz"
    FIM = "fim"

    def __init__(self, personagem, servidor, reacoes):
        if not reacoes:
            raise ValueError("A batalha precisa de pelo menos uma reação.")

        self.__personagem = personagem
        self.__servidor = servidor
        self.__reacoes = list(reacoes)
        self.__indice_reacao = 0
        self.__vida = self.VIDA_INICIAL
        self.__etapa = self.ESCOLHENDO_FERRAMENTA
        self.__reacao_atual = None
        self.__reacoes_restantes = 0

    @property
    def personagem(self):
        return self.__personagem

    @property
    def servidor(self):
        return self.__servidor

    @property
    def vida(self):
        return self.__vida

    @property
    def etapa(self):
        return self.__etapa

    @property
    def reacao_atual(self):
        return self.__reacao_atual

    @property
    def hackeado(self):
        return self.__vida >= self.VIDA_MAXIMA

    @property
    def descoberto(self):
        return self.__vida <= 0

    @property
    def terminou(self):
        return self.hackeado or self.descoberto

    # movimento da barra de vida
    def aplicar_efeito(self, avanco=0, ruido=0):
        if avanco < 0 or ruido < 0:
            raise ValueError("Avanço e ruído não podem ser negativos.")

        # mesmo que o avanço seja maior que a vida máxima, ela não ultrapassa o limite máximo
        self.__vida = min(self.VIDA_MAXIMA, self.__vida + avanco)
        
        if self.__vida >= self.VIDA_MAXIMA:
            return

        # mesmo que o ruído seja maior que a vida atual, ela não fica negativa
        self.__vida = max(0, self.__vida - ruido)

    # --- turno ---
    def usar_ferramenta(self, ferramenta):
        """Jogador escolhe uma ferramenta e dps o servidor reage."""
        if self.__etapa != self.ESCOLHENDO_FERRAMENTA:
            raise RuntimeError("Agora não é o momento de escolher uma ferramenta.")

        mensagem = self.__aplicar_ferramenta(ferramenta)

        if self.terminou:
            self.__etapa = self.FIM
            return mensagem

        self.__reacoes_restantes = self.__servidor.reacoes
        if self.__reacoes_restantes > 0:
            self.__proxima_reacao()
        return mensagem

    def __aplicar_ferramenta(self, ferramenta):
        # ver os valores da ferramenta e move a barra de vida.
        texto = ferramenta.usar()
        ruido = self.__personagem.calcular_ruido(ferramenta.danoSigilo)

        if hasattr(ferramenta, "dano"):
            avanco = self.__personagem.calcular_dano(ferramenta.dano)
        elif hasattr(ferramenta, "defesa"):
            avanco = ferramenta.defesa
        else:
            avanco = 0

        self.aplicar_efeito(avanco=avanco, ruido=ruido)
        return f"{texto} Avanço: {avanco:.0f} | Ruído: {ruido:.0f}"
