class Batalha:
    VIDA_MAXIMA = 100
    VIDA_INICIAL = 50

    ESCOLHENDO_FERRAMENTA = "escolhendo_ferramenta"
    RESPONDENDO_QUIZ = "respondendo_quiz"
    FIM = "fim"

    def __init__(self, personagem, servidor, reacoes):
        """Inicializa uma batalha com personagem, servidor e reações da fase."""
        total = servidor.reacoes
        if total < 1:
            raise ValueError("O servidor precisa ter pelo menos 1 reação.")
        if len(reacoes) < total:
            raise ValueError(
                f"A fase precisa de {total} reações, mas só {len(reacoes)} foram passadas.")

        self.__personagem = personagem
        self.__servidor = servidor
        self.__reacoes = list(reacoes)[:total]
        self.__total = total
        self.__respondidas = 0
        self.__vida = self.VIDA_INICIAL
        self.__etapa = self.ESCOLHENDO_FERRAMENTA
        self.__reacao_atual = None

    @property
    def personagem(self):
        """Retorna o personagem selecionado para a partida."""
        return self.__personagem

    @property
    def servidor(self):
        """Documenta a operação servidor."""
        return self.__servidor

    @property
    def vida(self):
        """Documenta a operação vida."""
        return self.__vida

    @property
    def etapa(self):
        """Documenta a operação etapa."""
        return self.__etapa

    @property
    def reacao_atual(self):
        """Documenta a operação reacao atual."""
        return self.__reacao_atual

    @property
    def total_perguntas(self):
        """Documenta a operação total perguntas."""
        return self.__total

    @property
    def numero_pergunta(self):
        #Número da pergunta atual ou da próxima antes de começar
        """Documenta a operação numero pergunta."""
        return min(self.__respondidas + 1, self.__total)

    @property
    def hackeado(self):
        """Documenta a operação hackeado."""
        return self.__vida >= self.VIDA_MAXIMA

    @property
    def descoberto(self):
        """Documenta a operação descoberto."""
        return self.__vida <= 0

    @property
    def terminou(self):
        """Documenta a operação terminou."""
        return self.__etapa == self.FIM

    @property
    def venceu(self):
        #O jogador só vence se a barra chegou a 100
        """Documenta a operação venceu."""
        return self.hackeado

    # movimento da barra:

    def aplicar_efeito(self, avanco=0, ruido=0):
        """Atualiza a barra de progresso aplicando avanço e ruído."""
        if avanco < 0 or ruido < 0:
            raise ValueError("Avanço e ruído não podem ser negativos.")

        # mesmo que o avanço seja maior que a vida máxima, ela não ultrapassa o limite máximo
        self.__vida = min(self.VIDA_MAXIMA, self.__vida + avanco)
        
        if self.__vida >= self.VIDA_MAXIMA:
            return

        # mesmo que o ruído seja maior que a vida atual, ela não fica negativa
        self.__vida = max(0, self.__vida - ruido)

    # ferramenta:

    def usar_ferramenta(self, ferramenta):
        # Jogador usa a ferramenta. Em seguida o servidor começa a reagir
        """Usa a ferramenta escolhida e inicia a etapa de reação ou encerra a batalha."""
        self.__exigir_etapa(self.ESCOLHENDO_FERRAMENTA, "Agora não é o momento de escolher uma ferramenta.")

        mensagem = self.__aplicar_ferramenta(ferramenta)

        if self.hackeado or self.descoberto:
            self.__etapa = self.FIM
        else:
            self.__reacao_atual = self.__reacoes[0]
            self.__etapa = self.RESPONDENDO_QUIZ
        return mensagem

    def __aplicar_ferramenta(self, ferramenta):
        # ver os valores da ferramenta e move a barra de vida
        """Calcula e aplica os efeitos da ferramenta utilizada."""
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

    # quiz:

    def responder_quiz(self, indice):
        # responde a pergunta atual e devolve verdadeiro se acertou
        """Processa a resposta da pergunta atual e atualiza a etapa da batalha."""
        self.__exigir_etapa(self.RESPONDENDO_QUIZ, "Não há pergunta para responder agora.")

        # a própria reacao pede ao personagem o dano ou o ruído
        acertou = self.__reacao_atual.responder(indice, self.__personagem, self)
        self.__respondidas += 1

        if self.hackeado or self.descoberto or self.__respondidas >= self.__total:
            self.__reacao_atual = None
            self.__etapa = self.FIM
        else:
            self.__reacao_atual = self.__reacoes[self.__respondidas]
        return acertou

    def __exigir_etapa(self, etapa, mensagem):
        """Verifica se a batalha está na etapa necessária para executar a ação."""
        if self.__etapa != etapa:
            raise RuntimeError(mensagem)

    def resultado(self):
        """Retorna a mensagem correspondente ao estado final ou atual da batalha."""
        if not self.terminou:
            return "Batalha em andamento."
        if self.hackeado:
            return "Servidor hackeado! Você venceu."
        if self.descoberto:
            return "Você foi descoberto! Fim de jogo."
        return "A invasão não foi concluída: a barra não chegou a 100."
