import pygame
import interface.config as config

from interface.desenho import (desenhar_coracao, desenhar_texto, desenhar_imagem, quebrar_texto)
from interface.telas.telas import Tela, ListaOpcoes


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