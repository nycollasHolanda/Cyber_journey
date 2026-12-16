import pygame
import interface.config as config

# Desenho do coração em pixels
CORACAO = [
    " ## ## ",
    "#######",
    "#######",
    "#######",
    " ##### ",
    "  ###  ",
    "   #   ",
]


def desenhar_coracao(tela, x, y, cor=config.VERMELHO, pixel=2):
    """Desenha um coração na posição informada da tela."""
    for j, linha in enumerate(CORACAO):
        for i, caractere in enumerate(linha):
            if caractere == "#":
                tela.fill(cor, (x + i * pixel, y + j * pixel, pixel, pixel))


def desenhar_caixa(tela, rect, cor_borda=config.BRANCO, espessura=4):
    # Caixa preta com borda branca
    """Desenha uma caixa preenchida com borda na tela."""
    rect = pygame.Rect(rect)
    tela.fill(config.PRETO, rect)
    pygame.draw.rect(tela, cor_borda, rect, espessura)


def desenhar_texto(tela, texto, fonte, cor, x, y, centro=False, direita=False):
    # Escreve o texto e devolve o retângulo ocupado.
    # centro=True: x é o centro do texto 
    # direita=True: x é a ponta direita.
    """Renderiza um texto na tela e retorna o retângulo ocupado."""
    if texto == "":
        return pygame.Rect(x, y, 0, 0)
    imagem = fonte.render(texto, False, cor)
    largura = imagem.get_width()
    if centro:
        x = x - largura // 2
    elif direita:
        x = x - largura
    tela.blit(imagem, (x, y))
    return pygame.Rect(x, y, largura, imagem.get_height())


def quebrar_texto(texto, fonte, largura):
    # Divide o texto em linhas que cabem na largura
    """Divide um texto em linhas que respeitam a largura disponível."""
    linhas = []
    for paragrafo in texto.split("\n"):
        atual = ""
        for palavra in paragrafo.split(" "):
            teste = palavra if atual == "" else atual + " " + palavra
            if atual == "" or fonte.size(teste)[0] <= largura:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)
    return linhas


def desenhar_barra(tela, rect, valor):
    # Barra de 0 a 100: fundo vermelho e preenchimento amarelo
    # A marquinha branca no meio é o ponto de partida da vida
    """Desenha a barra de progresso com o valor limitado entre zero e cem."""
    rect = pygame.Rect(rect)
    valor = max(0, min(100, valor))
    tela.fill(config.VERMELHO, rect)
    largura = int(rect.w * valor / 100)
    if largura > 0:
        tela.fill(config.AMARELO, (rect.x, rect.y, largura, rect.h))
    tela.fill(config.BRANCO, (rect.x + rect.w // 2 - 1, rect.y - 3, 2, rect.h + 6))


def desenhar_imagem(tela, recursos, chave, rect, tinta=None):
    # Desenha a imagem centralizada no retângulo
    # Se o arquivo não existir ele desenha um quadro com o nome da imagem
    """Desenha a imagem ajustada no retângulo ou uma indicação quando ela não existe."""
    rect = pygame.Rect(rect)
    imagem = recursos.imagem(chave, rect.w, rect.h, tinta)
    if imagem is not None:
        x = rect.x + (rect.w - imagem.get_width()) // 2
        y = rect.y + (rect.h - imagem.get_height()) // 2
        tela.blit(imagem, (x, y))
        return
    pygame.draw.rect(tela, config.CINZA, rect, 2)
    fonte = recursos.fonte(config.TAM_PEQUENA)
    desenhar_texto(tela, "IMAGEM", fonte, config.CINZA, rect.x + rect.w // 2, rect.y + rect.h // 2 - 16, centro=True)
    desenhar_texto(tela, chave, fonte, config.CINZA, rect.x + rect.w // 2, rect.y + rect.h // 2 + 2, centro=True)


class TextoDigitado:
    # Texto que aparece letra por letra
    def __init__(self, texto, fonte, largura, velocidade=70):
        """Inicializa o texto animado com fonte, largura e velocidade de exibição."""
        self.__fonte = fonte
        self.__linhas = quebrar_texto(texto, fonte, largura)
        self.__total = sum(len(linha) for linha in self.__linhas)
        self.__velocidade = velocidade
        self.__progresso = 0.0

    @property
    def completo(self):
        """Indica se todas as letras do texto já foram exibidas."""
        return self.__progresso >= self.__total

    @property
    def altura(self):
        """Retorna a altura total ocupada pelas linhas do texto."""
        return len(self.__linhas) * self.__fonte.get_linesize()

    def atualizar(self, dt):
        """Avança a animação de escrita conforme o tempo decorrido."""
        self.__progresso = min(self.__total, self.__progresso + self.__velocidade * dt)

    def pular(self):
        """Exibe imediatamente todo o texto que ainda falta aparecer."""
        self.__progresso = self.__total

    def desenhar(self, tela, x, y, cor=config.BRANCO):
        """Desenha as linhas do texto digitado na posição informada."""
        restante = int(self.__progresso)
        passo = self.__fonte.get_linesize()
        for i, linha in enumerate(self.__linhas):
            if restante <= 0:
                break
            desenhar_texto(tela, linha[:restante], self.__fonte, cor, x, y + i * passo)
            restante -= len(linha)
