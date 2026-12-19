import pygame
import interface.config as config

from interface.telas.telas import Tela
from modelo.personagem import RedTeam, BlueTeam, PurpleTeam
from interface.desenho import (desenhar_caixa, desenhar_coracao, desenhar_texto, desenhar_imagem, quebrar_texto)
from interface.telas.telas import (cor_do_time, tinta_do_time, ListaOpcoes)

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