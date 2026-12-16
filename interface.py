"""Peças reutilizáveis da interface: fontes, botões, fundo animado e a classe base Tela."""
import random
from abc import ABC, abstractmethod
from functools import lru_cache

import pygame

from interface.config import (ALTURA, BRANCO, CINZA, LARGURA, PAINEL, VERDE, VERDE_ESCURO)


@lru_cache(maxsize=None)
def criar_fonte(tamanho, negrito=False):
    return pygame.font.SysFont("consolas,dejavusansmono,couriernew,monospace",
                               tamanho, bold=negrito)


def escrever(tela, texto, fonte, cor, centro=None, topo_esq=None, topo_dir=None):
    imagem = fonte.render(texto, True, cor)
    retangulo = imagem.get_rect()
    if centro is not None:
        retangulo.center = centro
    elif topo_dir is not None:
        retangulo.topright = topo_dir
    elif topo_esq is not None:
        retangulo.topleft = topo_esq
    tela.blit(imagem, retangulo)
    return retangulo


def quebrar_texto(texto, fonte, largura_max):
    """Divide o texto em linhas que cabem em largura_max pixels."""
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}".strip()
        if fonte.size(teste)[0] <= largura_max:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def desenhar_painel(tela, retangulo, borda=VERDE_ESCURO, espessura=2):
    pygame.draw.rect(tela, PAINEL, retangulo, border_radius=8)
    pygame.draw.rect(tela, borda, retangulo, espessura, border_radius=8)


def retangulos_cartoes(topo, altura):
    """Três cartões lado a lado, centralizados na janela."""
    largura, folga = 280, 30
    inicio = (LARGURA - (3 * largura + 2 * folga)) // 2
    return [pygame.Rect(inicio + i * (largura + folga), topo, largura, altura)
            for i in range(3)]


class ChuvaDigital:
    """Fundo animado de 0s e 1s caindo."""
    PASSO = 18

    def __init__(self, largura, altura, espacamento=20):
        self.__altura = altura
        fonte = criar_fonte(16)
        self.__glifos = {}
        for caractere in "01":
            base = fonte.render(caractere, True, VERDE)
            for nivel in range(5):
                imagem = base.copy()
                imagem.set_alpha(max(10, 70 - nivel * 14))
                self.__glifos[(caractere, nivel)] = imagem
        self.__colunas = [
            {"x": x, "y": random.randint(-altura, altura), "vel": random.uniform(40, 120)}
            for x in range(0, largura, espacamento)
        ]

    def atualizar(self, dt):
        for coluna in self.__colunas:
            coluna["y"] += coluna["vel"] * dt
            if coluna["y"] - 5 * self.PASSO > self.__altura:
                coluna["y"] = random.randint(-200, 0)
                coluna["vel"] = random.uniform(40, 120)

    def desenhar(self, tela):
        for coluna in self.__colunas:
            for nivel in range(5):
                y = coluna["y"] - nivel * self.PASSO
                caractere = "01"[(int(y) // self.PASSO + coluna["x"]) % 2]
                tela.blit(self.__glifos[(caractere, nivel)], (coluna["x"], y))


class Botao:
    def __init__(self, texto, centro, largura=320, altura=52):
        self.__texto = texto
        self.__retangulo = pygame.Rect(0, 0, largura, altura)
        self.__retangulo.center = centro

    def contem(self, posicao):
        return self.__retangulo.collidepoint(posicao)

    def desenhar(self, tela, destacado=None):
        if destacado is None:  # sem informação do teclado: usa o mouse
            destacado = self.contem(pygame.mouse.get_pos())
        fundo = (0, 55, 32) if destacado else PAINEL
        borda = VERDE if destacado else VERDE_ESCURO
        pygame.draw.rect(tela, fundo, self.__retangulo, border_radius=6)
        pygame.draw.rect(tela, borda, self.__retangulo, 2, border_radius=6)
        texto = f"> {self.__texto} <" if destacado else self.__texto
        escrever(tela, texto, criar_fonte(22, True),
                 VERDE if destacado else BRANCO, centro=self.__retangulo.center)


class MenuVertical:
    """Lista de botões navegável por teclado (setas + Enter) e mouse."""
    def __init__(self, opcoes, centro_x, topo, passo=68, largura=320):
        self.__opcoes = opcoes  # lista de (texto, função sem argumentos)
        self.__botoes = [Botao(texto, (centro_x, topo + i * passo), largura)
                         for i, (texto, _) in enumerate(opcoes)]
        self.__indice = 0

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_UP, pygame.K_w):
                self.__indice = (self.__indice - 1) % len(self.__opcoes)
            elif evento.key in (pygame.K_DOWN, pygame.K_s):
                self.__indice = (self.__indice + 1) % len(self.__opcoes)
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.__opcoes[self.__indice][1]()
        elif evento.type == pygame.MOUSEMOTION:
            for i, botao in enumerate(self.__botoes):
                if botao.contem(evento.pos):
                    self.__indice = i
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for i, botao in enumerate(self.__botoes):
                if botao.contem(evento.pos):
                    self.__opcoes[i][1]()
                    break

    def desenhar(self, tela):
        for i, botao in enumerate(self.__botoes):
            botao.desenhar(tela, destacado=(i == self.__indice))


class Tela(ABC):
    """Base de todas as telas. O Jogo decide qual tela está ativa."""
    def __init__(self, jogo):
        self._jogo = jogo

    @abstractmethod
    def tratar_evento(self, evento):
        pass

    def atualizar(self, dt):
        pass

    @abstractmethod
    def desenhar(self, tela):
        pass

    @staticmethod
    def _titulo(tela, texto):
        escrever(tela, texto, criar_fonte(34, True), VERDE, centro=(LARGURA // 2, 50))
        pygame.draw.line(tela, VERDE_ESCURO, (60, 82), (LARGURA - 60, 82), 2)
