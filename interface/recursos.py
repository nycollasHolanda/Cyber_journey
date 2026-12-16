# Carrega e guarda fontes e imagens para não recarregar a cada quadro
import os
import pygame
import interface.config as config

PASTA_DO_JOGO = os.path.dirname(os.path.abspath(__file__))

class Recursos:
    def __init__(self):
        """Inicializa os caches de fontes e imagens utilizados pelo jogo."""
        self.__fontes = {}
        self.__originais = {}
        self.__cache = {}

    # fontes:

    def fonte(self, tamanho):
        """Obtém uma fonte com o tamanho solicitado, reutilizando o cache quando possível."""
        if tamanho not in self.__fontes:
            self.__fontes[tamanho] = self.__criar_fonte(tamanho)
        return self.__fontes[tamanho]

    def __criar_fonte(self, tamanho):
        """Cria uma fonte do sistema ou do arquivo de fonte configurado."""
        if config.FONTE_ARQUIVO:
            caminho = self.__caminho_absoluto(config.FONTE_ARQUIVO)
            if os.path.exists(caminho):
                return pygame.font.Font(caminho, tamanho)
        for nome in ("couriernew", "courier", "dejavusansmono", "consolas",
                     "liberationmono", "monospace"):
            caminho = pygame.font.match_font(nome)
            if caminho:
                return pygame.font.Font(caminho, tamanho)
        return pygame.font.Font(None, tamanho + 6)

    # imagens:

    def imagem(self, chave, largura_max, altura_max, tinta=None):
        # Devolve a imagem ajustada ao espaço ou none se não existir
        """Obtém a imagem solicitada ajustada às dimensões e à tonalidade informadas."""
        id_cache = (chave, largura_max, altura_max, tinta)
        if id_cache not in self.__cache:
            self.__cache[id_cache] = self.__preparar(chave, largura_max, altura_max, tinta)
        return self.__cache[id_cache]

    def __preparar(self, chave, largura_max, altura_max, tinta):
        """Prepara a imagem para exibição, incluindo escala e tonalidade."""
        original = self.__carregar(chave)
        if original is None:
            return None
        largura, altura = original.get_size()
        escala = min(largura_max / largura, altura_max / altura)
        tamanho = (max(1, int(largura * escala)), max(1, int(altura * escala)))
        imagem = pygame.transform.scale(original, tamanho)  # sem suavizar para ficar pixelado
        if tinta is not None:
            imagem.fill(tinta, special_flags=pygame.BLEND_RGB_MULT)
        return imagem

    def __carregar(self, chave):
        """Carrega a imagem correspondente à chave informada."""
        if chave not in self.__originais:
            imagem = None
            nome_do_arquivo = config.IMAGENS.get(chave)
            if nome_do_arquivo:
                caminho = self.__caminho_absoluto(nome_do_arquivo)
                if os.path.exists(caminho):
                    try:
                        imagem = pygame.image.load(caminho).convert_alpha()
                    except pygame.error as erro:
                        print(f"[aviso] não consegui abrir '{caminho}': {erro}")
                else:
                    print(f"[aviso] imagem '{chave}' não encontrada em '{caminho}'. "
                          f"Vou desenhar um quadro no lugar.")
            self.__originais[chave] = imagem
        return self.__originais[chave]

    @staticmethod
    def __caminho_absoluto(caminho):
        """Converte o caminho informado em um caminho absoluto do projeto."""
        if os.path.isabs(caminho):
            return caminho
        return os.path.join(PASTA_DO_JOGO, caminho)
