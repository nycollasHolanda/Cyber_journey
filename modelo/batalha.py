from modelo.personagem import Personagem
from modelo.servidores import Servidor


class Batalha:
    ESCOLHENDO_FERRAMENTA = "escolhendo_ferramenta"
    RESPONDENDO_QUIZ = "respondendo_quiz"
    FIM = "fim"

    def __init__(self, personagem, servidor, reacoes):
        if not reacoes:
            raise ValueError("A fase precisa de pelo menos 1 reação.")

        self.__personagem = personagem
        self.__servidor = servidor
        self.__reacoes = list(reacoes)
        self.__proxima = 0                 # índice cíclico das perguntas
        self.__respondidas_no_turno = 0
        self.__vida_hacker_max = personagem.vida
        self.__vida_hacker = personagem.vida
        self.__etapa = self.ESCOLHENDO_FERRAMENTA
        self.__reacao_atual = None

    # ---- acesso ----
    @property
    def personagem(self):
        return self.__personagem

    @property
    def servidor(self):
        return self.__servidor

    @property
    def vida_hacker(self):
        return self.__vida_hacker

    @property
    def vida_hacker_max(self):
        return self.__vida_hacker_max

    @property
    def vida_servidor(self):
        return self.__servidor.vida

    @property
    def vida_servidor_max(self):
        return self.__servidor.vida_maxima

    @property
    def etapa(self):
        return self.__etapa

    @property
    def reacao_atual(self):
        return self.__reacao_atual

    @property
    def hackeado(self):                    # sem parâmetro!
        return self.__servidor.derrotado

    @property
    def descoberto(self):
        return self.__vida_hacker <= 0

    @property
    def terminou(self):
        return self.__etapa == self.FIM

    @property
    def venceu(self):
        return self.hackeado

    # ---- efeitos nas duas vidas ----
    def aplicar_efeito(self, dano_servidor=0, ruido=0, cura=0, fraqueza=None):
        """Dano vai para o servidor; ruído tira vida do hacker; cura devolve vida ao hacker."""
        if dano_servidor < 0 or ruido < 0 or cura < 0:
            raise ValueError("Dano, ruído e cura não podem ser negativos.")

        dano_real = 0
        if dano_servidor > 0:
            dano_real = self.__servidor.receber_dano(dano_servidor, fraqueza)
        if cura > 0:
            self.__vida_hacker = min(self.__vida_hacker_max, self.__vida_hacker + cura)
        if ruido > 0:
            self.__vida_hacker = max(0, self.__vida_hacker - ruido)
        return dano_real

    def __proxima_reacao(self):
        reacao = self.__reacoes[self.__proxima % len(self.__reacoes)]
        self.__proxima += 1
        return reacao

    # ---- ferramenta ----
    def usar_ferramenta(self, ferramenta):
        self.__exigir_etapa(self.ESCOLHENDO_FERRAMENTA,
                            "Agora não é o momento de escolher uma ferramenta.")
        mensagem = self.__aplicar_ferramenta(ferramenta)

        if self.hackeado or self.descoberto:
            self.__etapa = self.FIM
        else:
            self.__respondidas_no_turno = 0
            self.__reacao_atual = self.__proxima_reacao()
            self.__etapa = self.RESPONDENDO_QUIZ
        return mensagem

    def __aplicar_ferramenta(self, ferramenta):
        texto = ferramenta.usar()
        ruido = self.__personagem.calcular_ruido(ferramenta.danoSigilo)
        dano = cura = 0

        if hasattr(ferramenta, "dano"):
            dano = self.__personagem.calcular_dano(ferramenta.dano)
        elif hasattr(ferramenta, "defesa"):
            cura = ferramenta.defesa

        dano_real = self.aplicar_efeito(dano_servidor=dano, ruido=ruido, cura=cura)
        if cura:
            return f"{texto} Cura: {cura:.0f} | Ruído: {ruido:.0f}"
        return f"{texto} Dano: {dano_real:.0f} | Ruído: {ruido:.0f}"

    # ---- quiz ----
    def responder_quiz(self, indice):
        self.__exigir_etapa(self.RESPONDENDO_QUIZ, "Não há pergunta para responder agora.")
        acertou = self.__reacao_atual.responder(indice, self.__personagem, self)
        self.__respondidas_no_turno += 1

        if self.hackeado or self.descoberto:
            self.__reacao_atual = None
            self.__etapa = self.FIM
        elif self.__respondidas_no_turno >= self.__servidor.reacoes:
            self.__reacao_atual = None
            self.__etapa = self.ESCOLHENDO_FERRAMENTA   # novo turno
        else:
            self.__reacao_atual = self.__proxima_reacao()
        return acertou

    def __exigir_etapa(self, etapa, mensagem):
        if self.__etapa != etapa:
            raise RuntimeError(mensagem)

    def resultado(self):
        if not self.terminou:
            return "Batalha em andamento."
        if self.hackeado:
            return "Servidor hackeado! Você venceu."
        return "Você foi descoberto! Fim de jogo."