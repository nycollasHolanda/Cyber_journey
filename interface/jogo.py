# ria a janela, guarda o loop e controla qual tela está ativa.
import pygame
from . import config
from interface.recursos import Recursos
from modelo.catalogo import criar_catalogo
from modelo.personagem import Personagem
from modelo.servidores import ServidorWeb, ServidorArquivos, ServidorBanco
from interface.telas.telas import tinta_do_time
from interface.telas.menu import TelaMenu
from interface.telas.selecaoDeTime import TelaSelecaoTime
from interface.telas.catalogo import TelaCatalogo
from interface.telas.batalha import TelaBatalha
from interface.telas.final import TelaFim

#chama as imagens
FASES = [
    (ServidorWeb, "servidor_web"),
    (ServidorArquivos, "servidor_arquivos"),
    (ServidorBanco, "servidor_banco"),
]


class Jogo:
    def __init__(self):
        """Inicializa a janela, os recursos, o catálogo e o estado inicial do jogo."""
        pygame.init()
        pygame.display.set_caption(config.TITULO_JANELA)
        self.__janela = pygame.display.set_mode(self.__tamanho_inicial(), pygame.RESIZABLE)
        self.__virtual = pygame.Surface((config.LARGURA, config.ALTURA))
        self.__relogio = pygame.time.Clock()
        self.__recursos = Recursos()
        self.__catalogo = criar_catalogo()
        self.__personagem = None
        self.__rodando = True
        self.__tela = None
        self.ir_para_menu()

    @staticmethod
    def __tamanho_inicial():
        """Define as dimensões iniciais da janela do jogo."""
        altura_da_tela = pygame.display.Info().current_h
        if altura_da_tela <= 0:
            altura_da_tela = 720
        escala = min(2.0, max(1.0, altura_da_tela * 0.8 / config.ALTURA))
        return int(config.LARGURA * escala), int(config.ALTURA * escala)

    # acesso para as telas

    @property
    def recursos(self):
        """Retorna o gerenciador de fontes e imagens do jogo."""
        return self.__recursos

    @property
    def catalogo(self):
        """Retorna o catálogo de ferramentas disponíveis."""
        return self.__catalogo

    @property
    def personagem(self):
        """Retorna o personagem selecionado para a partida."""
        return self.__personagem

    # troca de telas

    def ir_para_menu(self):
        """Abre a tela do menu principal."""
        self.__tela = TelaMenu(self)

    def ir_para_selecao(self):
        """Abre a tela de seleção de time."""
        self.__tela = TelaSelecaoTime(self)

    def ir_para_catalogo(self):
        """Abre a tela que apresenta o catálogo de ferramentas."""
        self.__tela = TelaCatalogo(self)

    def iniciar_partida(self, time):
        """Cria o personagem com o time escolhido e inicia a partida."""
        self.__personagem = Personagem("Hacker", time)
        self.ir_para_fase(0)

    def ir_para_fase(self, indice):
        # Cada fase cria uma Batalha nova, então a barra volta a 50
        """Prepara e abre a fase indicada."""
        classe_servidor, chave_imagem = FASES[indice]
        self.__tela = TelaBatalha(self, indice, classe_servidor, chave_imagem)

    def concluir_fase(self, indice, nome_servidor):
        """Registra a conclusão da fase e encaminha o jogador para a próxima etapa."""
        chave_imagem = FASES[indice][1]
        if indice + 1 < len(FASES):
            self.__tela = TelaFim(
                self, "HACKEADO!", config.VERDE,
                [f"* {nome_servidor} foi invadido!",
                 "* Na próxima fase a barra volta para o meio."],
                [("PRÓXIMA FASE", lambda: self.ir_para_fase(indice + 1))],
                chave_imagem)
        else:
            self.__tela = TelaFim(
                self, "VITÓRIA!", config.VERDE,
                ["* Você hackeou todos os servidores!"],
                [("JOGAR DE NOVO", self.ir_para_selecao), ("MENU", self.ir_para_menu)],
                "hacker", tinta_do_time(self.__personagem.time))

    def perder_fase(self, indice, motivo):
        """Registra a derrota e apresenta a tela de fim de jogo."""
        chave_imagem = FASES[indice][1]
        self.__tela = TelaFim(
            self, "FIM DE JOGO", config.VERMELHO,
            ["* " + motivo],
            [("TENTAR DE NOVO", lambda: self.ir_para_fase(indice)), ("MENU", self.ir_para_menu)],
            chave_imagem, (110, 110, 110))

    def sair(self):
        """Encerra a execução do jogo."""
        self.__rodando = False

    # janela e mouse

    def __destino(self):
        # Onde a tela interna aparece dentro da janela
        """Calcula a área de destino usada para ajustar a janela do jogo."""
        largura, altura = self.__janela.get_size()
        escala = min(largura / config.LARGURA, altura / config.ALTURA)
        w, h = int(config.LARGURA * escala), int(config.ALTURA * escala)
        return escala, pygame.Rect((largura - w) // 2, (altura - h) // 2, w, h)

    def converter_pos(self, posicao):
        # Converte a posição do mouse para a tela interna de 640x480
        """Converte as coordenadas do mouse para o espaço lógico do jogo."""
        escala, destino = self.__destino()
        return ((posicao[0] - destino.x) / escala, (posicao[1] - destino.y) / escala)

    def __apresentar(self):
        """Apresenta a tela atual e atualiza o conteúdo exibido."""
        _, destino = self.__destino()
        self.__janela.fill(config.PRETO)
        ampliada = pygame.transform.scale(self.__virtual, destino.size)  # sem suavizar
        self.__janela.blit(ampliada, destino.topleft)
        pygame.display.flip()

    # loop principal

    def executar(self):
        """Executa o laço principal do jogo, processando eventos, atualizações e desenhos."""
        while self.__rodando:
            dt = min(self.__relogio.tick(config.FPS) / 1000, 0.05)
            eventos = []
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.sair()
                elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                else:
                    eventos.append(evento)
            self.__tela.handle_events(eventos)
            self.__tela.update(dt)
            self.__virtual.fill(config.PRETO)
            self.__tela.draw(self.__virtual)
            self.__apresentar()
        pygame.quit()
