import random
import pygame
import interface.config as config

from interface.telas.telas import (Tela, ListaOpcoes, foi_confirmacao, cor_do_time, tinta_do_time, tipo_da_ferramenta, cor_do_tipo, previa)
from interface.desenho import (desenhar_caixa, desenhar_coracao, desenhar_texto, desenhar_barra, desenhar_imagem, quebrar_texto, TextoDigitado)
from modelo.batalha import Batalha
from modelo.reacao import reacoes_da_fase
from modelo.personagem import Personagem

# Batalha
class TelaBatalha(Tela):
    CAIXA = pygame.Rect(32, 214, 576, 254)

    def __init__(self, jogo, indice_fase, classe_servidor, chave_imagem):
        """Inicializa a tela da batalha com os dados da fase e do servidor."""
        super().__init__(jogo)
        self.__indice_fase = indice_fase
        self.__chave_imagem = chave_imagem
        self.__personagem = jogo.personagem
        self.__catalogo = jogo.catalogo
        self.__servidor = classe_servidor()
        self.__batalha = Batalha(self.__personagem, self.__servidor, reacoes_da_fase(indice_fase + 1))

        self.__lista_ferramentas = ListaOpcoes(len(self.__catalogo), colunas=2)
        self.__lista_quiz = None
        self.__texto_pergunta = None
        self.__pergunta_atual = None
        self.__mensagem = None

        self.__hacker_exibida = float(self.__batalha.vida_hacker)
        self.__servidor_exibida = float(self.__batalha.vida_servidor)
        self.__tremor = 0.0
        self.__espera_fim = None
        self.__tempo = 0.0

        self.__mostrar(f"* {self.__servidor.nome} apareceu!\n* {self.__servidor.descricao}")

    # ciclo da tela

    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        if self.__espera_fim is not None:
            return
        for evento in eventos:
            if self.__mensagem is not None:
                if foi_confirmacao(evento):
                    self.__avancar_mensagem()
                continue
            etapa = self.__batalha.etapa
            if etapa == Batalha.ESCOLHENDO_FERRAMENTA:
                if self.__lista_ferramentas.processar(evento, self._jogo) == "ok":
                    self.__usar_ferramenta()
            elif etapa == Batalha.RESPONDENDO_QUIZ and self.__texto_pergunta is not None:
                if not self.__texto_pergunta.completo:
                    if foi_confirmacao(evento):
                        self.__texto_pergunta.pular()
                    continue
                if self.__lista_quiz.processar(evento, self._jogo) == "ok":
                    self.__responder()

    def update(self, dt):
        """Atualiza o estado da tela conforme o tempo decorrido."""
        self.__tempo += dt
        passo = 45 * dt
        self.__hacker_exibida = self.__aproximar(
            self.__hacker_exibida, self.__batalha.vida_hacker, passo)
        self.__servidor_exibida = self.__aproximar(
            self.__servidor_exibida, self.__batalha.vida_servidor, passo)
        self.__tremor = max(0.0, self.__tremor - dt)

        if self.__mensagem is not None:
            self.__mensagem.atualizar(dt)
        elif (self.__batalha.etapa == Batalha.RESPONDENDO_QUIZ and self.__texto_pergunta is None):
            self.__preparar_pergunta()
        if self.__texto_pergunta is not None:
            self.__texto_pergunta.atualizar(dt)

        if self.__espera_fim is not None:
            self.__espera_fim -= dt
            pronto = (abs(self.__hacker_exibida - self.__batalha.vida_hacker) < 0.5 and
                      abs(self.__servidor_exibida - self.__batalha.vida_servidor) < 0.5)
            if self.__espera_fim <= 0 and pronto:
                self.__encerrar()

    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        rec = self._jogo.recursos
        self.__desenhar_topo(tela, rec)
        self.__desenhar_barra(tela, rec)
        desenhar_caixa(tela, self.CAIXA)
        if self.__mensagem is not None:
            self.__desenhar_mensagem(tela, rec)
        elif self.__batalha.etapa == Batalha.ESCOLHENDO_FERRAMENTA:
            self.__desenhar_ferramentas(tela, rec)
        elif self.__batalha.etapa == Batalha.RESPONDENDO_QUIZ:
            self.__desenhar_quiz(tela, rec)

    # ações do jogador

    def __mostrar(self, texto):
        """Exibe uma mensagem na área de texto da batalha."""
        fonte = self._jogo.recursos.fonte(config.TAM_NORMAL)
        self.__mensagem = TextoDigitado(texto, fonte, self.CAIXA.w - 32)

    def __usar_ferramenta(self):
        """Aplica a ferramenta escolhida e apresenta o resultado ao jogador."""
        ferramenta = self.__catalogo[self.__lista_ferramentas.indice]
        texto = self.__batalha.usar_ferramenta(ferramenta)
        if hasattr(ferramenta, "dano"):
            self.__tremor = 0.4
        self.__mostrar("* " + texto)

    def __responder(self):
        """Envia a resposta selecionada para a batalha e apresenta o resultado."""
        acertou = self.__batalha.responder_quiz(self.__lista_quiz.indice)
        self.__texto_pergunta = None
        self.__pergunta_atual = None
        self.__lista_quiz = None
        if acertou:
            self.__tremor = 0.4
            self.__mostrar("* Acertou! A barra avançou.")
        else:
            self.__mostrar("* Errou! O ruído aumentou.")

    def __avancar_mensagem(self):
        """Avança a sequência de mensagens exibidas durante a batalha."""
        if not self.__mensagem.completo:
            self.__mensagem.pular()
            return
        self.__mensagem = None
        if self.__batalha.terminou:
            self.__espera_fim = 1.0

    def __preparar_pergunta(self):
        """Prepara a pergunta e as opções da reação atual."""
        reacao = self.__batalha.reacao_atual
        fonte = self._jogo.recursos.fonte(config.TAM_NORMAL)
        self.__pergunta_atual = reacao
        self.__texto_pergunta = TextoDigitado("* " + reacao.texto, fonte, self.CAIXA.w - 32)
        self.__lista_quiz = ListaOpcoes(len(reacao.opcoes))

    def __encerrar(self):
        """Finaliza a fase e encaminha o jogo para a tela de resultado."""
        self.__espera_fim = None
        if self.__batalha.venceu:
            self._jogo.concluir_fase(self.__indice_fase, self.__servidor.nome)
        else:
            self._jogo.perder_fase(self.__indice_fase, self.__batalha.resultado())

    # desenho

    def __desenhar_topo(self, tela, rec):
        """Desenha as informações principais da fase e do servidor."""
        pequena = rec.fonte(config.TAM_PEQUENA)
        time = self.__personagem.time

        # hacker (esquerda)
        desenhar_imagem(tela, rec, "hacker", pygame.Rect(24, 20, 104, 104), tinta_do_time(time))
        desenhar_texto(tela, self.__personagem.nome.upper(), pequena, config.BRANCO, 76, 130, centro=True)
        desenhar_texto(tela, time.nome, pequena, cor_do_time(time), 76, 146, centro=True)

        # servidor (centro), treme quando o jogador causa dano
        # deslocamento = random.randint(-3, 3) if self.__tremor > 0 else 0

        # informações do servidor (direita)
        x, y = 400, 12
        desenhar_imagem(tela, rec, self.__chave_imagem, pygame.Rect(x, y, 160, 156))
        
        #desenhar_texto(tela, f"FASE {self.__indice_fase + 1} DE 3", pequena, config.CINZA, x, y)
        # y += passo
        # for linha in quebrar_texto(self.__servidor.nome.upper(), pequena, 170):
        #     desenhar_texto(tela, linha, pequena, config.BRANCO, x, y)
        #     y += passo
        # y += 6
        # desenhar_texto(tela, "FRAQUEZAS:", pequena, config.CINZA, x, y)
        # y += passo
        # for fraqueza in sorted(self.__servidor.vulnerabilidades):
        #     desenhar_texto(tela, "> " + fraqueza, pequena, config.VERDE, x, y)
        #     y += passo
        # y += 6
        # desenhar_texto(tela, f"PERGUNTAS: {self.__batalha.total_perguntas}", pequena, config.CINZA, x, y)

    def __desenhar_barra(self, tela, rec):
        pequena = rec.fonte(config.TAM_PEQUENA)
        b = self.__batalha
        desenhar_barra(tela, pygame.Rect(24, 172, 100, 15), self.__hacker_exibida, b.vida_hacker_max)
        desenhar_barra(tela, pygame.Rect(440, 172, 100, 15), self.__servidor_exibida, b.vida_servidor_max)
        desenhar_texto(tela, f"{round(self.__hacker_exibida)}/{b.vida_hacker_max}", pequena, config.BRANCO, 74, 192, centro=True)
        desenhar_texto(tela, f"{round(self.__servidor_exibida)}/{b.vida_servidor_max}", pequena, config.BRANCO, 490, 192, centro=True)

    def __desenhar_mensagem(self, tela, rec):
        """Desenha a mensagem atual apresentada ao jogador."""
        self.__mensagem.desenhar(tela, self.CAIXA.x + 16, self.CAIXA.y + 14)
        if self.__mensagem.completo and int(self.__tempo * 2) % 2 == 0:
            desenhar_texto(tela, "[Z]", rec.fonte(config.TAM_PEQUENA), config.CINZA,
                           self.CAIXA.right - 16, self.CAIXA.bottom - 26, direita=True)

    def __desenhar_ferramentas(self, tela, rec):
        """Desenha as ferramentas disponíveis para a fase."""
        caixa = self.CAIXA
        fonte = rec.fonte(config.TAM_NORMAL)
        pequena = rec.fonte(config.TAM_PEQUENA)
        desenhar_texto(tela, "* Escolha uma ferramenta:", fonte, config.BRANCO, caixa.x + 16, caixa.y + 12)

        rects = []
        for i, ferramenta in enumerate(self.__catalogo):
            x = caixa.x + 16 + (i % 2) * 172
            y = caixa.y + 46 + (i // 2) * 34
            selecionada = (i == self.__lista_ferramentas.indice)
            if selecionada:
                desenhar_coracao(tela, x, y + 2)
            desenhar_texto(tela, ferramenta.nome.upper(), fonte,
                           config.AMARELO if selecionada else config.BRANCO, x + 22, y)
            rects.append(pygame.Rect(x, y - 2, 166, 28))
        self.__lista_ferramentas.definir_rects(rects)

        # detalhes da ferramenta selecionada
        ferramenta = self.__catalogo[self.__lista_ferramentas.indice]
        avanco, ruido = previa(ferramenta, self.__personagem)
        x0 = caixa.x + 16 + 2 * 172 + 8
        tela.fill(config.BRANCO, (x0 - 8, caixa.y + 44, 2, 168))
        y = caixa.y + 46
        desenhar_texto(tela, tipo_da_ferramenta(ferramenta), pequena, cor_do_tipo(ferramenta), x0 + 4, y)
        y += pequena.get_linesize() + 2
        desenhar_texto(tela, f"AVANÇO: {avanco:.0f}", pequena, config.AMARELO, x0 + 4, y)
        y += pequena.get_linesize()
        desenhar_texto(tela, f"RUÍDO:  {ruido:.0f}", pequena, config.VERMELHO_CLARO, x0 + 4, y)
        y += pequena.get_linesize() + 6
        for linha in quebrar_texto(ferramenta.descricao, pequena, caixa.right - 16 - x0 - 4):
            desenhar_texto(tela, linha, pequena, config.CINZA, x0 + 4, y)
            y += pequena.get_linesize()

    def __desenhar_quiz(self, tela, rec):
        """Desenha a pergunta e as opções de resposta da reação."""
        if self.__texto_pergunta is None:
            return
        caixa = self.CAIXA
        fonte = rec.fonte(config.TAM_NORMAL)
        passo = fonte.get_linesize()
        x, y = caixa.x + 16, caixa.y + 12
        self.__texto_pergunta.desenhar(tela, x, y)
        if not self.__texto_pergunta.completo:
            return
        y += self.__texto_pergunta.altura + 8
        rects = []
        for i, opcao in enumerate(self.__pergunta_atual.opcoes):
            linhas = quebrar_texto(opcao, fonte, caixa.w - 32 - 26)
            selecionada = (i == self.__lista_quiz.indice)
            cor = config.AMARELO if selecionada else config.BRANCO
            if selecionada:
                desenhar_coracao(tela, x, y + 2)
            for j, linha in enumerate(linhas):
                desenhar_texto(tela, linha, fonte, cor, x + 26, y + j * passo)
            altura = len(linhas) * passo
            rects.append(pygame.Rect(x, y - 2, caixa.w - 32, altura + 4))
            y += altura + 6
        self.__lista_quiz.definir_rects(rects)

    @staticmethod
    def __aproximar(atual, alvo, passo):
        if atual < alvo:
            return min(alvo, atual + passo)
        if atual > alvo:
            return max(alvo, atual - passo)
        return atual