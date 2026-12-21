import pygame
import interface.config as config

from interface.telas.telas import Tela
from interface.telas.telas import (tipo_da_ferramenta, cor_do_tipo, explicacao_do_tipo, ListaOpcoes)
from interface.desenho import (desenhar_caixa, desenhar_coracao, desenhar_texto, quebrar_texto)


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
