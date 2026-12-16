"""Telas de menu: início, criação do personagem e escolha do alvo."""
import pygame

from modelo.batalha import Batalha
from interface.config import (ALTURA, BRANCO, CINZA, FASES, LARGURA, TIMES, VERDE, VERDE_ESCURO)
from interface import (Botao, MenuVertical, Tela, criar_fonte, desenhar_painel,
                       escrever, quebrar_texto, retangulos_cartoes)

class TelaMenuPrincipal(Tela):
    def __init__(self, jogo):
        super().__init__(jogo)
        self.__lista = MenuVertical([("Jogar", jogo.ir_para_personagem)],
                                    LARGURA // 2, 340)

    def tratar_evento(self, evento):
        self.__lista.tratar_evento(evento)

    def desenhar(self, tela):
        centro = LARGURA // 2
        fonte = criar_fonte(66, True)
        escrever(tela, "CYBER_JOURNEY", fonte, (0, 70, 35), centro=(centro + 4, 124))
        escrever(tela, "CYBER_JOURNEY", fonte, VERDE, centro=(centro, 120))
        escrever(tela, "Invasão em turnos: avance, faça ruído e não seja descoberto.",
                 criar_fonte(17), CINZA, centro=(centro, 185))
        escrever(tela, f"Chegue a {Batalha.VIDA_MAXIMA} na barra de invasão para hackear "
                       "o servidor. Se ela cair a 0, você é descoberto.",
                 criar_fonte(15), CINZA, centro=(centro, 212))
        self.__lista.desenhar(tela)
        escrever(tela, "Enter para jogar", criar_fonte(15), CINZA,
                 centro=(centro, ALTURA - 25))


class TelaPersonagem(Tela):
    TAMANHO_MAX_NOME = 14

    def __init__(self, jogo, nome="", indice=2):
        super().__init__(jogo)
        self.__nome = nome
        self.__indice = indice
        self.__times = [classe() for classe, _ in TIMES]
        self.__cartoes = retangulos_cartoes(215, 235)
        self.__caixa = pygame.Rect(LARGURA // 2 - 220, 125, 440, 44)
        self.__voltar = Botao("Voltar", (200, 555), 220)
        self.__continuar = Botao("Continuar", (LARGURA - 200, 555), 220)
        self.__tempo = 0.0

    def _continuar(self):
        nome = self.__nome.strip() or "Anônimo"
        self._jogo.ir_para_fases(nome, self.__indice)

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self._jogo.ir_para_menu()
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._continuar()
            elif evento.key == pygame.K_LEFT:
                self.__indice = (self.__indice - 1) % len(self.__times)
            elif evento.key == pygame.K_RIGHT:
                self.__indice = (self.__indice + 1) % len(self.__times)
            elif evento.key == pygame.K_BACKSPACE:
                self.__nome = self.__nome[:-1]
            elif (evento.unicode and evento.unicode.isprintable()
                  and len(self.__nome) < self.TAMANHO_MAX_NOME):
                self.__nome += evento.unicode
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for i, cartao in enumerate(self.__cartoes):
                if cartao.collidepoint(evento.pos):
                    self.__indice = i
            if self.__voltar.contem(evento.pos):
                self._jogo.ir_para_menu()
            elif self.__continuar.contem(evento.pos):
                self._continuar()

    def atualizar(self, dt):
        self.__tempo += dt

    def desenhar(self, tela):
        self._titulo(tela, "CRIAR PERSONAGEM")

        escrever(tela, "Nome do hacker:", criar_fonte(17), CINZA,
                 topo_esq=(self.__caixa.x, 100))
        desenhar_painel(tela, self.__caixa, VERDE)
        if self.__nome:
            cursor = "_" if int(self.__tempo * 2) % 2 == 0 else " "
            escrever(tela, self.__nome + cursor, criar_fonte(24, True), BRANCO,
                     topo_esq=(self.__caixa.x + 14, self.__caixa.y + 8))
        else:
            escrever(tela, "digite seu nome", criar_fonte(20), CINZA,
                     topo_esq=(self.__caixa.x + 14, self.__caixa.y + 11))

        escrever(tela, "Escolha seu time:", criar_fonte(17), CINZA, topo_esq=(30, 188))
        fonte_texto = criar_fonte(16)
        for i, (cartao, time) in enumerate(zip(self.__cartoes, self.__times)):
            cor = TIMES[i][1]
            escolhido = i == self.__indice
            desenhar_painel(tela, cartao, cor if escolhido else VERDE_ESCURO,
                            4 if escolhido else 2)
            escrever(tela, time.nome, criar_fonte(24, True), cor,
                     centro=(cartao.centerx, cartao.y + 32))
            y = cartao.y + 68
            for linha in quebrar_texto(time.descricao, fonte_texto, cartao.width - 30):
                escrever(tela, linha, fonte_texto, BRANCO, topo_esq=(cartao.x + 15, y))
                y += 22
            escrever(tela, f"Dano   x{time.mult_dano:.1f}", fonte_texto, cor,
                     topo_esq=(cartao.x + 15, cartao.bottom - 58))
            escrever(tela, f"Ruído  x{time.mult_ruido:.1f}", fonte_texto, cor,
                     topo_esq=(cartao.x + 15, cartao.bottom - 34))

        escrever(tela, "Esquerda/direita escolhe o time. Enter continua. Esc volta.",
                 criar_fonte(15), CINZA, centro=(LARGURA // 2, 490))
        self.__voltar.desenhar(tela)
        self.__continuar.desenhar(tela)


class TelaFases(Tela):
    def __init__(self, jogo, nome, indice_time):
        super().__init__(jogo)
        self.__nome = nome
        self.__indice_time = indice_time
        self.__servidores = [classe() for classe in FASES]
        self.__indice = 0
        self.__cartoes = retangulos_cartoes(130, 300)
        self.__voltar = Botao("Voltar", (200, 555), 220)
        self.__iniciar = Botao("Iniciar invasão", (LARGURA - 220, 555), 260)

    def _iniciar_fase(self):
        self._jogo.iniciar_fase(self.__nome, self.__indice_time, self.__indice + 1)

    def _voltar(self):
        self._jogo.ir_para_personagem(self.__nome, self.__indice_time)

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self._voltar()
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._iniciar_fase()
            elif evento.key == pygame.K_LEFT:
                self.__indice = (self.__indice - 1) % len(self.__servidores)
            elif evento.key == pygame.K_RIGHT:
                self.__indice = (self.__indice + 1) % len(self.__servidores)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for i, cartao in enumerate(self.__cartoes):
                if cartao.collidepoint(evento.pos):
                    self.__indice = i
            if self.__voltar.contem(evento.pos):
                self._voltar()
            elif self.__iniciar.contem(evento.pos):
                self._iniciar_fase()

    def desenhar(self, tela):
        self._titulo(tela, "ESCOLHA O ALVO")
        fonte_texto = criar_fonte(16)
        for i, (cartao, servidor) in enumerate(zip(self.__cartoes, self.__servidores)):
            escolhido = i == self.__indice
            desenhar_painel(tela, cartao, VERDE if escolhido else VERDE_ESCURO,
                            4 if escolhido else 2)
            escrever(tela, f"FASE {i + 1}", criar_fonte(16, True), VERDE,
                     centro=(cartao.centerx, cartao.y + 26))
            escrever(tela, servidor.nome, criar_fonte(20, True), BRANCO,
                     centro=(cartao.centerx, cartao.y + 56))
            y = cartao.y + 92
            for linha in quebrar_texto(servidor.descricao, fonte_texto, cartao.width - 30):
                escrever(tela, linha, fonte_texto, CINZA, topo_esq=(cartao.x + 15, y))
                y += 22
            y += 12
            escrever(tela, f"Perguntas: {servidor.reacoes}", fonte_texto, VERDE,
                     topo_esq=(cartao.x + 15, y))
            y += 30
            falhas = ", ".join(sorted(servidor.vulnerabilidades)).replace("_", " ")
            for linha in quebrar_texto(f"Falhas: {falhas}", fonte_texto, cartao.width - 30):
                escrever(tela, linha, fonte_texto, BRANCO, topo_esq=(cartao.x + 15, y))
                y += 22

        escrever(tela, "Esquerda/direita escolhe o alvo. Enter inicia. Esc volta.",
                 criar_fonte(15), CINZA, centro=(LARGURA // 2, 495))
        self.__voltar.desenhar(tela)
        self.__iniciar.desenhar(tela)
