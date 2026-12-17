# Todas as telas do jogo no qual cada tela é uma classe com: handle_events, update e draw
import random
import pygame

import interface.config as config
from interface.desenho import (desenhar_caixa, desenhar_coracao, desenhar_texto, desenhar_barra, desenhar_imagem, quebrar_texto, TextoDigitado)
from modelo.batalha import Batalha
from modelo.reacao import reacoes_da_fase
from modelo.ferramentas import FerramentasDefesa, FerramentasBruta
from modelo.personagem import RedTeam, BlueTeam, PurpleTeam
from abc import ABC, abstractmethod


# Controles:
TECLAS = {
    pygame.K_UP: "cima", pygame.K_w: "cima",
    pygame.K_DOWN: "baixo", pygame.K_s: "baixo",
    pygame.K_LEFT: "esq", pygame.K_a: "esq",
    pygame.K_RIGHT: "dir", pygame.K_d: "dir",
    pygame.K_RETURN: "ok", pygame.K_KP_ENTER: "ok", pygame.K_z: "ok", pygame.K_SPACE: "ok",
    pygame.K_ESCAPE: "voltar", pygame.K_x: "voltar", pygame.K_BACKSPACE: "voltar",
}


def foi_confirmacao(evento):
    """Identifica se o evento representa uma confirmação do usuário."""
    if evento.type == pygame.KEYDOWN:
        return TECLAS.get(evento.key) == "ok"
    return evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1


# informações sobre times e ferramentas

def cor_do_time(time):
    """Retorna a cor usada para representar o time na interface."""
    if isinstance(time, RedTeam):
        return config.VERMELHO_CLARO
    if isinstance(time, BlueTeam):
        return config.AZUL
    return config.ROXO


def tinta_do_time(time):
    """Retorna a tonalidade aplicada à imagem conforme o time escolhido."""
    if isinstance(time, RedTeam):
        return config.TINTA_RED
    if isinstance(time, BlueTeam):
        return config.TINTA_BLUE
    return config.TINTA_PURPLE


def tipo_da_ferramenta(ferramenta):
    """Identifica a categoria da ferramenta selecionada."""
    if isinstance(ferramenta, FerramentasDefesa):
        return "DEFESA"
    if isinstance(ferramenta, FerramentasBruta):
        return "FORÇA BRUTA"
    return "ATAQUE"


def cor_do_tipo(ferramenta):
    """Retorna a cor associada à categoria da ferramenta."""
    if isinstance(ferramenta, FerramentasDefesa):
        return config.AZUL
    if isinstance(ferramenta, FerramentasBruta):
        return config.LARANJA
    return config.VERMELHO_CLARO


def explicacao_do_tipo(ferramenta):
    """Retorna uma descrição do funcionamento da categoria da ferramenta."""
    if isinstance(ferramenta, FerramentasDefesa):
        return "Defesa: avança um pouco a barra e faz pouco ruído."
    if isinstance(ferramenta, FerramentasBruta):
        return "Força bruta: dano alto, mas muito ruído."
    return "Ataque: causa dano e faz ruído."


def previa(ferramenta, personagem):
    # Só lê os valores para mostrar na tela
    """Calcula previamente o avanço e o ruído gerados pela ferramenta."""
    ruido = personagem.calcular_ruido(ferramenta.danoSigilo)
    if hasattr(ferramenta, "dano"):
        avanco = personagem.calcular_dano(ferramenta.dano)
    else:
        avanco = ferramenta.defesa
    return avanco, ruido

# Lista de opções com cursor:

class ListaOpcoes:
    def __init__(self, quantidade, colunas=1):
        """Inicializa a lista navegável com a quantidade de opções e colunas informadas."""
        self.__quantidade = quantidade
        self.__colunas = colunas
        self.__indice = 0
        self.__rects = []

    @property
    def indice(self):
        """Retorna o índice da opção atualmente selecionada."""
        return self.__indice

    def definir_rects(self, rects):
        # A tela chama isto ao desenhar para o mouse saber onde estão as opções
        """Atualiza as áreas clicáveis correspondentes às opções."""
        self.__rects = list(rects)

    def processar(self, evento, jogo):
        # Devolve "ok", "voltar" ou None e move o cursor quando preciso
        """Interpreta o evento e atualiza ou retorna a ação da opção selecionada."""
        if evento.type == pygame.KEYDOWN:
            acao = TECLAS.get(evento.key)
            if acao in ("cima", "baixo", "esq", "dir"):
                self.__mover(acao)
                return None
            return acao
        if evento.type == pygame.MOUSEMOTION:
            sob_mouse = self.__sob_mouse(jogo.converter_pos(evento.pos))
            if sob_mouse is not None:
                self.__indice = sob_mouse
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                sob_mouse = self.__sob_mouse(jogo.converter_pos(evento.pos))
                if sob_mouse is not None:
                    self.__indice = sob_mouse
                    return "ok"
            elif evento.button == 3:
                return "voltar"
        return None

    def __mover(self, acao):
        """Move o cursor entre as opções respeitando a quantidade de linhas e colunas."""
        n, colunas, i = self.__quantidade, self.__colunas, self.__indice
        if colunas == 1:
            if acao == "cima":
                i = (i - 1) % n
            elif acao == "baixo":
                i = (i + 1) % n
        else:
            coluna = i % colunas
            if acao == "cima" and i - colunas >= 0:
                i -= colunas
            elif acao == "baixo" and i + colunas < n:
                i += colunas
            elif acao == "esq" and coluna > 0:
                i -= 1
            elif acao == "dir" and coluna < colunas - 1 and i + 1 < n:
                i += 1
        self.__indice = i

    def __sob_mouse(self, posicao):
        """Identifica qual opção está sob a posição atual do mouse."""
        for i, rect in enumerate(self.__rects):
            if rect.collidepoint(posicao):
                return i
        return None

# Tela base:

class Tela(ABC):
    def __init__(self, jogo):
        """Inicializa a tela e armazena a referência ao jogo."""
        self._jogo = jogo

    @abstractmethod
    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        pass

    def update(self, dt):
        """Atualiza o estado da tela conforme o tempo decorrido."""
        pass

    @abstractmethod
    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        pass

    def _rodape(self, tela, texto):
        """Desenha as instruções de controle na parte inferior da tela."""
        fonte = self._jogo.recursos.fonte(config.TAM_PEQUENA)
        desenhar_texto(tela, texto, fonte, config.CINZA, config.LARGURA // 2, config.ALTURA - 24, centro=True)

# Menu principal

class TelaMenu(Tela):
    OPCOES = ["JOGAR", "FERRAMENTAS", "SAIR"]

    def __init__(self, jogo):
        """Inicializa a tela do menu principal e sua lista de opções."""
        super().__init__(jogo)
        self.__lista = ListaOpcoes(len(self.OPCOES))

    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        for evento in eventos:
            if self.__lista.processar(evento, self._jogo) == "ok":
                escolha = self.OPCOES[self.__lista.indice]
                if escolha == "JOGAR":
                    self._jogo.ir_para_selecao()
                elif escolha == "FERRAMENTAS":
                    self._jogo.ir_para_catalogo()
                else:
                    self._jogo.sair()
                return

    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        rec = self._jogo.recursos
        desenhar_imagem(tela, rec, "hacker", pygame.Rect(260, 20, 120, 120))
        desenhar_texto(tela, "CYBER_JOURNEY", rec.fonte(config.TAM_TITULO), config.VERDE,
                       config.LARGURA // 2, 156, centro=True)
        desenhar_texto(tela, "hackeie o servidor. não seja descoberto.", rec.fonte(config.TAM_NORMAL),
                       config.BRANCO, config.LARGURA // 2, 218, centro=True)
        fonte = rec.fonte(config.TAM_MEDIA)
        rects = []
        for i, nome in enumerate(self.OPCOES):
            y = 282 + i * 42
            selecionado = (i == self.__lista.indice)
            if selecionado:
                desenhar_coracao(tela, 252, y + 6)
            desenhar_texto(tela, nome, fonte, config.AMARELO if selecionado else config.BRANCO, 282, y)
            rects.append(pygame.Rect(240, y - 4, 200, 36))
        self.__lista.definir_rects(rects)
        self._rodape(tela, "SETAS: mover    Z / ENTER: confirmar    X / ESC: voltar")

# Escolha do time

class TelaSelecaoTime(Tela):
    def __init__(self, jogo):
        """Inicializa a tela de seleção e cria as opções de time."""
        super().__init__(jogo)
        self.__times = [RedTeam(), BlueTeam(), PurpleTeam()]
        self.__lista = ListaOpcoes(len(self.__times), colunas=len(self.__times))

    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        for evento in eventos:
            acao = self.__lista.processar(evento, self._jogo)
            if acao == "ok":
                self._jogo.iniciar_partida(self.__times[self.__lista.indice])
                return
            if acao == "voltar":
                self._jogo.ir_para_menu()
                return

    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        rec = self._jogo.recursos
        escolhido = self.__times[self.__lista.indice]
        desenhar_texto(tela, "ESCOLHA O SEU TIME", rec.fonte(config.TAM_MEDIA), config.BRANCO,
                       config.LARGURA // 2, 18, centro=True)
        desenhar_imagem(tela, rec, "hacker", pygame.Rect(260, 56, 120, 120), tinta_do_time(escolhido))

        fonte = rec.fonte(config.TAM_NORMAL)
        rects = []
        for i, time in enumerate(self.__times):
            rect = pygame.Rect(40 + i * 192, 192, 176, 96)
            selecionado = (i == self.__lista.indice)
            desenhar_caixa(tela, rect, config.AMARELO if selecionado else config.BRANCO)
            if selecionado:
                desenhar_coracao(tela, rect.x + 10, rect.y + 12)
            desenhar_texto(tela, time.nome, fonte, cor_do_time(time), rect.centerx + 8, rect.y + 12, centro=True)
            desenhar_texto(tela, f"DANO  x{time.mult_dano:.1f}", fonte, config.BRANCO, rect.centerx, rect.y + 44, centro=True)
            desenhar_texto(tela, f"RUÍDO x{time.mult_ruido:.1f}", fonte, config.BRANCO, rect.centerx, rect.y + 66, centro=True)
            rects.append(rect)
        self.__lista.definir_rects(rects)

        caixa = pygame.Rect(40, 308, 560, 100)
        desenhar_caixa(tela, caixa)
        texto = (f"* {escolhido.nome}: {escolhido.descricao}\n"
                 f"* O dano e o ruído de todas as ferramentas são multiplicados por esses valores.")
        for i, linha in enumerate(quebrar_texto(texto, fonte, caixa.w - 32)):
            desenhar_texto(tela, linha, fonte, config.BRANCO, caixa.x + 16, caixa.y + 12 + i * fonte.get_linesize())
        self._rodape(tela, "SETAS: escolher    Z / ENTER: confirmar    X / ESC: voltar")

# Catálogo de ferramentas

class TelaCatalogo(Tela):
    def __init__(self, jogo):
        """Inicializa a tela que apresenta o catálogo de ferramentas."""
        super().__init__(jogo)
        self.__catalogo = jogo.catalogo
        self.__lista = ListaOpcoes(len(self.__catalogo))

    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        for evento in eventos:
            if self.__lista.processar(evento, self._jogo) == "voltar":
                self._jogo.ir_para_menu()
                return

    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        rec = self._jogo.recursos
        desenhar_texto(tela, "FERRAMENTAS", rec.fonte(config.TAM_MEDIA), config.BRANCO,
                       config.LARGURA // 2, 14, centro=True)
        fonte = rec.fonte(config.TAM_NORMAL)
        pequena = rec.fonte(config.TAM_PEQUENA)

        lista = pygame.Rect(24, 52, 236, 372)
        desenhar_caixa(tela, lista)
        rects = []
        for i, ferramenta in enumerate(self.__catalogo):
            y = lista.y + 16 + i * 44
            selecionada = (i == self.__lista.indice)
            if selecionada:
                desenhar_coracao(tela, lista.x + 14, y + 2)
            desenhar_texto(tela, ferramenta.nome.upper(), fonte,
                           config.AMARELO if selecionada else config.BRANCO, lista.x + 38, y)
            desenhar_texto(tela, tipo_da_ferramenta(ferramenta), pequena, cor_do_tipo(ferramenta),
                           lista.x + 38, y + 18)
            rects.append(pygame.Rect(lista.x + 8, y - 4, lista.w - 16, 40))
        self.__lista.definir_rects(rects)

        ferramenta = self.__catalogo[self.__lista.indice]
        detalhes = pygame.Rect(276, 52, 340, 372)
        desenhar_caixa(tela, detalhes)
        x, y = detalhes.x + 16, detalhes.y + 14
        desenhar_texto(tela, ferramenta.nome.upper(), rec.fonte(config.TAM_MEDIA), config.AMARELO, x, y)
        y += 36
        desenhar_texto(tela, tipo_da_ferramenta(ferramenta), fonte, cor_do_tipo(ferramenta), x, y)
        y += 30
        if hasattr(ferramenta, "dano"):
            desenhar_texto(tela, f"DANO:  {ferramenta.dano}", fonte, config.BRANCO, x, y)
        else:
            desenhar_texto(tela, f"DEFESA: {ferramenta.defesa}", fonte, config.BRANCO, x, y)
        y += 22
        desenhar_texto(tela, f"RUÍDO: {ferramenta.danoSigilo}", fonte, config.BRANCO, x, y)
        y += 36
        for linha in quebrar_texto("* " + ferramenta.descricao, fonte, detalhes.w - 32):
            desenhar_texto(tela, linha, fonte, config.BRANCO, x, y)
            y += fonte.get_linesize()
        y += 12
        for linha in quebrar_texto(explicacao_do_tipo(ferramenta), pequena, detalhes.w - 32):
            desenhar_texto(tela, linha, pequena, config.CINZA, x, y)
            y += pequena.get_linesize()
        self._rodape(tela, "SETAS: escolher    X / ESC: voltar")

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

        self.__vida_exibida = float(Batalha.VIDA_INICIAL)  # só para animar a barra
        self.__tremor = 0.0
        self.__espera_fim = None
        self.__tempo = 0.0

        self.__mostrar(f"* {self.__servidor.nome} apareceu!\n* {self.__servidor.descricao}")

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
        alvo = self.__batalha.vida
        passo = 45 * dt
        if self.__vida_exibida < alvo:
            self.__vida_exibida = min(alvo, self.__vida_exibida + passo)
        elif self.__vida_exibida > alvo:
            self.__vida_exibida = max(alvo, self.__vida_exibida - passo)
        self.__tremor = max(0.0, self.__tremor - dt)

        if self.__mensagem is not None:
            self.__mensagem.atualizar(dt)
        elif (self.__batalha.etapa == Batalha.RESPONDENDO_QUIZ and self.__texto_pergunta is None):
            self.__preparar_pergunta()
        if self.__texto_pergunta is not None:
            self.__texto_pergunta.atualizar(dt)

        if self.__espera_fim is not None:
            self.__espera_fim -= dt
            if self.__espera_fim <= 0 and abs(self.__vida_exibida - alvo) < 0.5:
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
        deslocamento = random.randint(-3, 3) if self.__tremor > 0 else 0
        desenhar_imagem(tela, rec, self.__chave_imagem, pygame.Rect(240 + deslocamento, 6, 160, 156))

        # informações do servidor (direita)
        x, y, passo = 456, 12, pequena.get_linesize()
        desenhar_texto(tela, f"FASE {self.__indice_fase + 1} DE 3", pequena, config.CINZA, x, y)
        y += passo + 4
        for linha in quebrar_texto(self.__servidor.nome.upper(), pequena, 170):
            desenhar_texto(tela, linha, pequena, config.BRANCO, x, y)
            y += passo
        y += 6
        desenhar_texto(tela, "FRAQUEZAS:", pequena, config.CINZA, x, y)
        y += passo
        for fraqueza in sorted(self.__servidor.vulnerabilidades):
            desenhar_texto(tela, "> " + fraqueza, pequena, config.VERDE, x, y)
            y += passo
        y += 6
        desenhar_texto(tela, f"PERGUNTAS: {self.__batalha.total_perguntas}", pequena, config.CINZA, x, y)

    def __desenhar_barra(self, tela, rec):
        """Desenha a barra que indica o progresso da invasão."""
        pequena = rec.fonte(config.TAM_PEQUENA)
        desenhar_texto(tela, "DESCOBERTO", pequena, config.VERMELHO_CLARO, 32, 176)
        desenhar_texto(tela, "HACKEADO", pequena, config.VERDE, 608, 176, direita=True)
        desenhar_barra(tela, pygame.Rect(140, 172, 360, 20), self.__vida_exibida)
        desenhar_texto(tela, f"{round(self.__vida_exibida)}/100", pequena, config.BRANCO, 320, 194, centro=True)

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

# Tela de fim (fase concluída, vitória final e derrota)

class TelaFim(Tela):
    def __init__(self, jogo, titulo, cor_titulo, linhas, opcoes, chave_imagem, tinta=None):
        # opcoes: lista de (texto, função que roda quando a opção é escolhida)
        """Inicializa a tela final com título, mensagens, opções e imagem."""
        super().__init__(jogo)
        self.__titulo = titulo
        self.__cor_titulo = cor_titulo
        self.__linhas = linhas
        self.__opcoes = opcoes
        self.__chave_imagem = chave_imagem
        self.__tinta = tinta
        self.__lista = ListaOpcoes(len(opcoes))

    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        for evento in eventos:
            if self.__lista.processar(evento, self._jogo) == "ok":
                self.__opcoes[self.__lista.indice][1]()
                return

    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        rec = self._jogo.recursos
        desenhar_imagem(tela, rec, self.__chave_imagem, pygame.Rect(240, 24, 160, 160), self.__tinta)
        desenhar_texto(tela, self.__titulo, rec.fonte(config.TAM_TITULO), self.__cor_titulo,
                       config.LARGURA // 2, 196, centro=True)
        fonte = rec.fonte(config.TAM_NORMAL)
        y = 262
        for texto in self.__linhas:
            for linha in quebrar_texto(texto, fonte, 520):
                desenhar_texto(tela, linha, fonte, config.BRANCO, config.LARGURA // 2, y, centro=True)
                y += fonte.get_linesize()
        rects = []
        media = rec.fonte(config.TAM_MEDIA)
        y = max(y + 24, 340)
        for i, (texto, _) in enumerate(self.__opcoes):
            selecionada = (i == self.__lista.indice)
            if selecionada:
                desenhar_coracao(tela, 214, y + 6)
            desenhar_texto(tela, texto, media, config.AMARELO if selecionada else config.BRANCO, 244, y)
            rects.append(pygame.Rect(204, y - 4, 280, 36))
            y += 40
        self.__lista.definir_rects(rects)
        self._rodape(tela, "SETAS: mover    Z / ENTER: confirmar")
