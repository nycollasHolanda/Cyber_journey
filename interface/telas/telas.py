# Base das telas do jogo: controles, funções auxiliares, lista de opções e a classe Tela
import pygame

import interface.config as config
from interface.desenho import desenhar_texto
from modelo.ferramentas import FerramentasDefesa, FerramentasBruta
from modelo.personagem import RedTeam, BlueTeam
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
        return "Defesa: recupera a sua vida e faz pouco ruído."
    if isinstance(ferramenta, FerramentasBruta):
        return "Força bruta: dano alto, mas muito ruído."
    return "Ataque: causa dano e faz ruído."


def previa(ferramenta, personagem, servidor):
    # Só lê os valores para mostrar na tela
    """Calcula o efeito real da ferramenta (dano ou cura) e o ruído, sem aplicar."""
    ruido = personagem.calcular_ruido(ferramenta.danoSigilo)
    if hasattr(ferramenta, "dano"):
        bruto = personagem.calcular_dano(ferramenta.dano)
        valor = servidor.estimar_dano(bruto, ferramenta.fraqueza)
    else:
        valor = ferramenta.defesa
    return valor, ruido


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