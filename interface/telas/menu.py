import pygame

from interface.telas.telas import Tela
from interface.telas.telas import ListaOpcoes
from interface.desenho import (desenhar_imagem, desenhar_texto, desenhar_coracao)
import interface.config as config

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
