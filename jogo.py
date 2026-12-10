"""Janela, loop principal e navegação entre as telas."""
import pygame

from batalha import Batalha
from config import ALTURA, FASES, FPS, FUNDO, LARGURA, TIMES
from interface import ChuvaDigital
from menu import TelaFases, TelaMenuPrincipal, TelaPersonagem
from reacoes import reacoes_da_fase
from tela_batalha import TelaBatalha, TelaResultado
from time_personagem import Personagem


class Jogo:
    """Controla qual tela está ativa. As telas pedem a troca por aqui."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Cyber_Journey")
        self.__janela = pygame.display.set_mode((LARGURA, ALTURA))
        self.__relogio = pygame.time.Clock()
        self.__fundo = ChuvaDigital(LARGURA, ALTURA)
        self.__rodando = True
        self.__tela_atual = TelaMenuPrincipal(self)

    # navegação

    def ir_para(self, tela):
        self.__tela_atual = tela

    def ir_para_menu(self):
        self.ir_para(TelaMenuPrincipal(self))

    def ir_para_personagem(self, nome="", indice_time=2):
        self.ir_para(TelaPersonagem(self, nome, indice_time))

    def ir_para_fases(self, nome, indice_time):
        self.ir_para(TelaFases(self, nome, indice_time))

    def iniciar_fase(self, nome, indice_time, numero_fase):
        classe_time = TIMES[indice_time][0]
        personagem = Personagem(nome, classe_time())
        servidor = FASES[numero_fase - 1]()
        batalha = Batalha(personagem, servidor, reacoes_da_fase(numero_fase))
        self.ir_para(TelaBatalha(self, batalha, nome, indice_time, numero_fase))

    def mostrar_resultado(self, batalha, nome, indice_time, numero_fase):
        self.ir_para(TelaResultado(self, batalha, nome, indice_time, numero_fase))

    def sair(self):
        self.__rodando = False

    # loop

    def executar(self):
        while self.__rodando:
            dt = self.__relogio.tick(FPS) / 1000
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.sair()
                else:
                    self.__tela_atual.tratar_evento(evento)
            self.__fundo.atualizar(dt)
            self.__tela_atual.atualizar(dt)

            self.__janela.fill(FUNDO)
            self.__fundo.desenhar(self.__janela)
            self.__tela_atual.desenhar(self.__janela)
            pygame.display.flip()
        pygame.quit()
